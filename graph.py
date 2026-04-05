import json
import os
from typing import TypedDict

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage
from langgraph.graph import END, START, StateGraph
from tavily import TavilyClient

from ppt_generator import create_bmc_ppt


class BMCState(TypedDict, total=False):
    company_name: str
    research_data: str
    bmc_data: dict
    ppt_bytes: bytes


# ── nodes ──────────────────────────────────────────────────────────────────

def research_company(state: BMCState) -> dict:
    client = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])
    company = state["company_name"]

    queries = [
        f"{company} business model revenue streams customers",
        f"{company} key partners key resources value proposition",
        f"{company} distribution channels cost structure products services",
    ]

    snippets = []
    for query in queries:
        results = client.search(query, max_results=3)
        for r in results.get("results", []):
            content = r.get("content", "").strip()
            if content:
                snippets.append(content)

    return {"research_data": "\n\n---\n\n".join(snippets[:9])}


def extract_bmc(state: BMCState) -> dict:
    llm = ChatAnthropic(model="claude-sonnet-4-6", temperature=0)

    prompt = f"""You are a business analyst. Using the research below about {state['company_name']},
create a Business Model Canvas. Return ONLY a valid JSON object with these exact keys:
  key_partners, key_activities, key_resources, value_propositions,
  customer_relationships, channels, customer_segments, cost_structure, revenue_streams

Each value must be a JSON array of 3–5 short phrases (max 8 words each).
Use your own knowledge of {state['company_name']} if the research is insufficient.

Research:
{state.get('research_data', '')[:3000]}

Return only the JSON — no markdown fences, no explanation."""

    response = llm.invoke([HumanMessage(content=prompt)])
    raw = response.content.strip()

    # Strip optional markdown code fences
    if raw.startswith("```"):
        parts = raw.split("```")
        raw = parts[1].lstrip("json").strip() if len(parts) > 1 else raw

    bmc_data = json.loads(raw)
    return {"bmc_data": bmc_data}


def generate_ppt_node(state: BMCState) -> dict:
    ppt_bytes = create_bmc_ppt(state["company_name"], state["bmc_data"])
    return {"ppt_bytes": ppt_bytes}


# ── graph factory ───────────────────────────────────────────────────────────

def create_bmc_graph():
    workflow = StateGraph(BMCState)

    workflow.add_node("research", research_company)
    workflow.add_node("extract_bmc", extract_bmc)
    workflow.add_node("generate_ppt", generate_ppt_node)

    workflow.add_edge(START, "research")
    workflow.add_edge("research", "extract_bmc")
    workflow.add_edge("extract_bmc", "generate_ppt")
    workflow.add_edge("generate_ppt", END)

    return workflow.compile()
