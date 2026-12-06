import os
from typing import TypedDict, Any

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.graph import StateGraph, START, END

from agents.prompts import (
    RESEARCHER_PROMPT, ANALYST_PROMPT,
    FACT_CHECKER_PROMPT, WRITER_PROMPT
)
from tools.web_search import search_web

load_dotenv()

class ResearchState(TypedDict, total=False):
    topic: str
    sources: list[dict[str, Any]]
    research_notes: str
    analysis: str
    fact_check: str
    report: str
    progress: list[str]

def get_llm():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY is missing. Add it to your .env file.")
    model = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
    return ChatGroq(
        model=model,
        temperature=0.2,
        max_tokens=1200,
        api_key=api_key,
    )

def ask_agent(system_prompt: str, user_content: str) -> str:
    response = get_llm().invoke([
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_content),
    ])
    return str(response.content)

def researcher_node(state: ResearchState):
    topic = state["topic"].strip()
    if not topic:
        raise ValueError("Research topic cannot be empty.")
    max_results = int(os.getenv("MAX_SEARCH_RESULTS", "6"))
    sources = search_web(topic, max_results=max_results)
    if not sources:
        raise RuntimeError("No web search results were returned. Check Tavily access or try another topic.")
    source_text = "\n\n".join(
        f"Source {i+1}\nTitle: {s['title']}\nURL: {s['url']}\n"
        f"Content: {s['content'][:1200]}"
        for i, s in enumerate(sources)
    )
    notes = ask_agent(
        RESEARCHER_PROMPT,
        f"Research topic: {topic}\n\nSearch results:\n{source_text}"
    )
    return {
        "sources": sources,
        "research_notes": notes,
        "progress": state.get("progress", []) + ["Researcher Agent completed web research."]
    }

def analyst_node(state: ResearchState):
    analysis = ask_agent(
        ANALYST_PROMPT,
        f"Topic: {state['topic']}\n\nResearch notes:\n{state['research_notes']}"
    )
    return {
        "analysis": analysis,
        "progress": state.get("progress", []) + ["Analyst Agent analyzed the evidence."]
    }

def fact_checker_node(state: ResearchState):
    sources_text = "\n\n".join(
        f"{i+1}. {s['title']} — {s['url']}\n{s['content'][:1000]}"
        for i, s in enumerate(state.get("sources", []))
    )
    result = ask_agent(
        FACT_CHECKER_PROMPT,
        f"Topic: {state['topic']}\n\nAnalysis to check:\n{state['analysis']}\n\n"
        f"Source material:\n{sources_text}"
    )
    return {
        "fact_check": result,
        "progress": state.get("progress", []) + ["Fact Checker Agent reviewed claims against retrieved sources."]
    }

def writer_node(state: ResearchState):
    refs = "\n".join(
        f"{i+1}. [{s['title']}]({s['url']})"
        for i, s in enumerate(state.get("sources", []))
    )
    report = ask_agent(
        WRITER_PROMPT,
        f"Topic: {state['topic']}\n\nResearch notes:\n{state['research_notes']}\n\n"
        f"Analysis:\n{state['analysis']}\n\nFact-check review:\n{state['fact_check']}\n\n"
        f"Retrieved references (use only these):\n{refs}"
    )
    return {
        "report": report,
        "progress": state.get("progress", []) + ["Report Writer Agent generated the final report."]
    }

def build_research_graph():
    graph = StateGraph(ResearchState)
    graph.add_node("researcher", researcher_node)
    graph.add_node("analyst", analyst_node)
    graph.add_node("fact_checker", fact_checker_node)
    graph.add_node("writer", writer_node)

    graph.add_edge(START, "researcher")
    graph.add_edge("researcher", "analyst")
    graph.add_edge("analyst", "fact_checker")
    graph.add_edge("fact_checker", "writer")
    graph.add_edge("writer", END)
    return graph.compile()

def run_research(topic: str) -> dict:
    workflow = build_research_graph()
    return workflow.invoke({
        "topic": topic,
        "progress": [],
    })
