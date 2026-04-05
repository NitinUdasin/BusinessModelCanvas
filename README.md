# Business Model Canvas Generator

Automatically generates a Business Model Canvas (BMC) PowerPoint slide from a company name using **LangGraph**, **Tavily**, and **Claude**.

## How It Works

```
User (Streamlit) → graph.stream()
    → research        (Tavily: 3 searches, 9 snippets max)
    → extract_bmc     (Claude claude-sonnet-4-6: returns JSON with 9 BMC keys)
    → generate_ppt    (python-pptx: single-slide widescreen 13.33"×7.5")
```

## Prerequisites

- Python 3.11+
- [uv](https://github.com/astral-sh/uv) package manager
- Anthropic API key
- Tavily API key

## Setup

1. **Clone the repo**
   ```bash
   git clone https://github.com/NitinUdasin/BusinessModelCanvas.git
   cd BusinessModelCanvas
   ```

2. **Install dependencies**
   ```bash
   uv sync
   ```

3. **Configure environment**
   ```bash
   cp .env.example .env
   ```
   Fill in your keys in `.env`:
   ```
   ANTHROPIC_API_KEY=...
   TAVILY_API_KEY=...
   ```

## Usage

```bash
uv run streamlit run app.py
```

Open the Streamlit UI, enter a company name, and download the generated `.pptx`.

## Project Structure

| File | Role |
|---|---|
| `app.py` | Streamlit UI — streams graph events, offers `.pptx` download |
| `graph.py` | `BMCState` TypedDict, three node functions, `create_bmc_graph()` factory |
| `ppt_generator.py` | `create_bmc_ppt()` — builds the slide with all 9 BMC cells |

## BMC Slide Layout

```
| Key Partners | Key Activities   | Value      | Cust. Rels. | Customer  |
|              |------------------| Proposition|-------------|  Segments |
|              | Key Resources    |            | Channels    |           |
|--------------+------------------+------------+-------------+-----------|
|        Cost Structure           |       Revenue Streams                |
```
