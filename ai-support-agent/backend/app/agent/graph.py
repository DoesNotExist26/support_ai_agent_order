"""LangGraph StateGraph for the Tidewell support agent."""
from __future__ import annotations
from typing import Literal

from langgraph.graph import StateGraph, END, START
from langgraph.checkpoint.memory import MemorySaver

from app.agent.state import AgentState
from app.agent.nodes import (
    safety_node,
    router_node,
    order_node,
    booking_node,
    refund_node,
    knowledge_node,
    response_node,
    escalate_node,
)


def _route_after_safety(state: AgentState) -> Literal["router", "escalate", "end"]:
    if state.get("escalated") or state.get("needs_handoff"):
        return "escalate"
    if state.get("intent") == "emergency" and state.get("reply"):
        return "end"
    return "router"


def _route_after_router(state: AgentState) -> Literal["order", "booking_action", "refund_action", "knowledge", "escalate"]:
    intent = state.get("intent") or "general"
    if intent == "escalate":
        return "escalate"
    if intent == "order":
        return "order"
    if intent == "booking":
        return "booking_action"
    if intent == "refund":
        return "refund_action"
    return "knowledge"


def _route_after_domain(state: AgentState) -> Literal["escalate", "end"]:
    if state.get("escalated") or state.get("needs_handoff"):
        return "escalate"
    return "end"


def build_graph(checkpointer=None):
    """Build and compile the Tidewell LangGraph agent."""
    graph = StateGraph(AgentState)

    # Nodes
    graph.add_node("safety", safety_node)
    graph.add_node("router", router_node)
    graph.add_node("order", order_node)
    graph.add_node("booking_action", booking_node)
    graph.add_node("refund_action", refund_node)
    graph.add_node("knowledge", knowledge_node)
    graph.add_node("respond", response_node)
    graph.add_node("escalate", escalate_node)

    # Edges
    graph.add_edge(START, "safety")
    graph.add_conditional_edges("safety", _route_after_safety, {
        "router": "router",
        "escalate": "escalate",
        "end": END,
    })
    graph.add_conditional_edges("router", _route_after_router, {
        "order": "order",
        "booking_action": "booking_action",
        "refund_action": "refund_action",
        "knowledge": "knowledge",
        "escalate": "escalate",
    })
    graph.add_conditional_edges("order", _route_after_domain, {
        "escalate": "escalate",
        "end": END,
    })
    graph.add_conditional_edges("booking_action", _route_after_domain, {
        "escalate": "escalate",
        "end": END,
    })
    graph.add_conditional_edges("refund_action", _route_after_domain, {
        "escalate": "escalate",
        "end": END,
    })
    graph.add_edge("knowledge", "respond")
    graph.add_conditional_edges("respond", _route_after_domain, {
        "escalate": "escalate",
        "end": END,
    })
    graph.add_edge("escalate", END)

    if checkpointer is not None:
        return graph.compile(checkpointer=checkpointer)
    # Stateless graph: conversation history is reconstructed from JSON store per request
    return graph.compile()


# Singleton for simple local use
_agent = None


def get_agent():
    global _agent
    if _agent is None:
        _agent = build_graph()
    return _agent
