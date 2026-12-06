"""Unit tests for the intent classification (scope guardrail) node in chat_agent.py."""
from unittest.mock import MagicMock, patch

import pytest

from app.agents.chat_agent import AgentState, ChatAgent


@pytest.fixture()
def agent() -> ChatAgent:
    with patch("app.agents.chat_agent.build_llm"):
        return ChatAgent(rag_service=MagicMock())


def classify(agent: ChatAgent, query: str, llm_result=None, llm_error=None) -> AgentState:
    state = AgentState(
        messages=[{"role": "user", "content": query}],
        query=query,
        intent="",
        retrieved_docs=[],
        response="",
    )
    with patch.object(agent, "_llm_json", return_value=llm_result, side_effect=llm_error):
        return agent._classify_node(state)


class TestClassifyNode:
    def test_rag_intent_leaves_response_empty(self, agent):
        result = classify(agent, "What are your skills?", {"intent": "rag"})
        assert result["intent"] == "rag"
        assert result["response"] == ""

    def test_calendar_intent(self, agent):
        result = classify(agent, "Book a meeting tomorrow", {"intent": "calendar"})
        assert result["intent"] == "calendar"
        assert result["response"] == ""

    def test_out_of_scope_sets_decline(self, agent):
        result = classify(agent, "How do I make pasta?", {"intent": "out_of_scope"})
        assert result["intent"] == "out_of_scope"
        assert "scope" in result["response"].lower()

    def test_llm_error_falls_back_to_out_of_scope(self, agent):
        result = classify(agent, "hello", llm_error=ValueError("bad json"))
        assert result["intent"] == "out_of_scope"

    def test_query_preserved(self, agent):
        query = "Tell me about your work experience"
        assert classify(agent, query, {"intent": "rag"})["query"] == query


class TestRouting:
    @pytest.mark.parametrize(
        "intent,node",
        [("rag", "retrieval_node"), ("calendar", "calendar_agent_node")],
    )
    def test_routes_to_node(self, agent, intent, node):
        assert agent._route_after_classify({"intent": intent}) == node

    def test_out_of_scope_routes_to_end(self, agent):
        from langgraph.graph import END
        assert agent._route_after_classify({"intent": "out_of_scope"}) == END
