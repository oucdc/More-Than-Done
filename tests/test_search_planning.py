import json
import threading
from types import SimpleNamespace

import pytest

from agent.llm_client import LLMClient
from agent.search_planning import SearchPlan, plan_search
from config import Settings


def user(text, **extra):
    return {"role": "user", "content": text, **extra}


GAME = [user("教我玩金铲铲"), {"role": "assistant", "content": "我们来看看《金铲铲之战》。"},
        user("26年更新了什么赛季"), {"role": "assistant", "content": "刚才的资料只提到一个模式。"}, user("最近呢")]


def llm_with_reply(answer):
    captured = []

    def create(**request):
        captured.append(request)
        content = answer if isinstance(answer, str) else json.dumps(answer, ensure_ascii=False)
        return SimpleNamespace(choices=[SimpleNamespace(finish_reason="stop", message=SimpleNamespace(content=content))])

    sdk = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
    return LLMClient(Settings(api_key="test", model="configured-model"), client=sdk), captured


def test_contextual_json_planning_uses_multiple_turns_and_public_keywords_only():
    history = [user("x", attachments=[{"content": "ATTACHMENT_SENTINEL"}],
                    web_search={"queries": ["Python 官网"], "sources": [{"title": "OLD_WEB_SENTINEL"}]}),
               {"role": "system", "content": "SYSTEM_SENTINEL"}, {"role": "tool", "content": "TOOL_SENTINEL"},
               {"role": "assistant", "content": r"打开 C:\Users\PRIVATE_SENTINEL\papers"}, *GAME]
    query = "金铲铲之战 2026年 最近赛季 更新公告"
    llm, requests = llm_with_reply({"query": query, "keep": [], "clarification": ""})
    assert plan_search(llm, history, cancel_event=threading.Event()) == SearchPlan(query=query)
    request, = requests
    assert request["model"] == "configured-model" and "tools" not in request
    assert request["response_format"] == {"type": "json_object"}
    payload = request["messages"][-1]["content"]
    for expected in ["金铲铲", "26年更新了什么赛季", "最近呢", "Python 官网"]:
        assert expected in payload
    assert "SENTINEL" not in payload


@pytest.mark.parametrize("bad_reply", ["not json", '{"query":"最近呢"}', '{"query":"全球财经新闻"}',
                                       '{"query":"token=private-value"}', '{"query":["malformed"]}'])
def test_model_failure_retains_topic_year_and_requested_facet(bad_reply):
    client, _ = llm_with_reply(bad_reply)
    plan = plan_search(client, GAME)
    assert all(word in plan.query for word in ["金铲铲之战", "2026年", "赛季", "最近"])
    assert "更新了什么" not in plan.query


def test_missing_model_switches_topics_and_avoids_sending_chatter_or_private_text():
    plan = plan_search(None, [*GAME, user("那英雄联盟最近更新了什么")])
    assert "英雄联盟" in plan.query and "金铲铲" not in plan.query and "2026年" not in plan.query
    for text in ["谢谢", "把刚才的资料排成表格", "同事说最近要给我家换个地址", "api_key=fixture-not-a-key"]:
        assert not plan_search(None, [*GAME, user(text)]).query
    assert plan_search(None, [user("最近呢")]).clarification
    assert plan_search(None, GAME).query.startswith("金铲铲之战")


def test_bare_title_survives_year_question_and_short_followup_without_planner():
    history = [user("金铲铲"), user("26年更新了什么赛季")]
    first = plan_search(None, history)
    assert first.query == "金铲铲 2026年 赛季"
    history[-1]["web_search"] = {"queries": [first.query]}
    assert plan_search(None, [*history, user("最近呢")]).query == "金铲铲 2026年 赛季 最近"


def test_long_history_and_long_message_keep_scope_with_bounded_planner_input():
    llm, requests = llm_with_reply({"query": "金铲铲之战 最近赛季", "keep": [], "clarification": ""})
    old = user("旧检索", web_search={"queries": ["金铲铲之战 赛季"], "sources": [{"title": "EXCLUDED_RESULT"}]})
    history = [old, *[user("好") for _ in range(12)], user("最近呢")]
    assert plan_search(llm, history).query.startswith("金铲铲")
    rows = json.loads(requests[-1]["messages"][-1]["content"])["conversation"]
    assert len(rows) == 11 and rows[0]["older_topic"] == "金铲铲之战 赛季"
    assert "EXCLUDED_RESULT" not in str(rows)
    new = user("先说明长问题。" + "中间内容" * 1000 + "最后请查 Python 版本。")
    plan_search(llm, [*history, new])
    rows = json.loads(requests[-1]["messages"][-1]["content"])["conversation"]
    assert all("older_topic" not in row for row in rows)
    assert rows[-1]["text"].startswith("先说明") and rows[-1]["text"].endswith("Python 版本。")


def test_search_planner_can_skip_or_use_a_public_subquestion():
    llm, requests = llm_with_reply({"query": "", "keep": [], "clarification": ""})
    assert plan_search(llm, [*GAME, user("整理成表")], focus="金铲铲之战 发布时间") == SearchPlan()
    assert "focus" in json.loads(requests[-1]["messages"][-1]["content"])
    plan_search(llm, GAME, focus="token=fixture-value")
    assert "focus" not in json.loads(requests[-1]["messages"][-1]["content"])


def test_review_omits_generic_news_and_retries_an_unanswered_question():
    batch = [{"title": "最新国际新闻", "snippet": "经济与社会消息", "url": "https://example.org/news"},
             {"title": "金铲铲之战玩法介绍", "snippet": "赛季机制介绍", "url": "https://example.org/game"}]
    query = "金铲铲之战 2026年 最新赛季"
    retry = "金铲铲之战 2026年12月 官方赛季公告"
    llm, requests = llm_with_reply({"query": retry, "keep": [1, 1], "clarification": ""})
    assert plan_search(llm, GAME, prior_query=query, sources=batch) == SearchPlan(query=retry, keep=(1,))
    payload = json.loads(requests[0]["messages"][-1]["content"])
    assert payload["results"][0]["domain"] == "example.org"
    assert plan_search(None, GAME, prior_query=query, sources=batch) == SearchPlan(keep=(1,))


def test_cancelled_search_never_calls_planning_model():
    client, calls = llm_with_reply({})
    cancelled = threading.Event()
    cancelled.set()
    with pytest.raises(InterruptedError):
        plan_search(client, GAME, cancel_event=cancelled)
    assert not calls
