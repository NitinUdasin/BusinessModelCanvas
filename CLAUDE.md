# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Install dependencies
uv sync

# Run the app
uv run streamlit run app.py

# Add a new dependency
uv add <package>
```

## Environment

Copy `.env.example` to `.env` and fill in both keys before running:

```
ANTHROPIC_API_KEY=...
TAVILY_API_KEY=...
```

## Architecture

The app is a three-node **LangGraph** pipeline triggered from a **Streamlit** UI:

```
User (Streamlit) → graph.stream()
    → research        (Tavily: 3 searches, 9 snippets max)
    → extract_bmc     (Claude claude-sonnet-4-6: returns JSON with 9 BMC keys)
    → generate_ppt    (python-pptx: single-slide widescreen 13.33"×7.5")
```

| File | Role |
|---|---|
| `app.py` | Streamlit UI — streams graph events to show per-step progress, offers `.pptx` download |
| `graph.py` | `BMCState` TypedDict, three node functions, `create_bmc_graph()` factory |
| `ppt_generator.py` | `create_bmc_ppt()` — builds the slide; `add_bmc_block()` draws each of the 9 BMC cells |

### BMC slide layout

Widescreen slide (13.33" × 7.5"), one blank layout, no placeholders.

```
| Key Partners | Key Activities   | Value      | Cust. Rels. | Customer  |
|              |------------------| Proposition|-------------|  Segments |
|              | Key Resources    |            | Channels    |           |
|--------------+------------------+------------+-------------+-----------|
|        Cost Structure           |       Revenue Streams                |
```

Each block is two stacked `add_shape(1, …)` rectangles (body + header) plus a `add_textbox` for bullets. Coordinates are computed from five constants: `BX`, `BY`, `CW`, `UH`, `LH`.

### LLM JSON contract

`extract_bmc` asks Claude to return a plain JSON object (no fences) with exactly these keys:
`key_partners`, `key_activities`, `key_resources`, `value_propositions`,
`customer_relationships`, `channels`, `customer_segments`, `cost_structure`, `revenue_streams`.

Each value is a list of 3–5 short phrases. If Claude wraps the output in markdown fences, the node strips them before `json.loads`.
