<p align="center">
  <h1 align="center">🧠 AmigoMind AI v2.0</h1>
  <p align="center">
    <strong>Autonomous Multi-Agent AI Operating Platform</strong>
  </p>
  <p align="center">
    13 Agents · Intelligent Routing · Hybrid RAG · Reflection Engine · PDF/DOCX/MD Export
  </p>
</p>

---

## Overview

AmigoMind AI v2.0 is a **fully autonomous AI operating platform** that can plan, research, reason, verify, self-improve, and generate professional reports — all from a single natural language request.

The system orchestrates **13 specialized AI agents** through a LangGraph workflow, with cost-aware multi-provider LLM routing, hybrid RAG, a reflection engine for quality assurance, and a 5-tier memory system.

## Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                    STREAMLIT DASHBOARD (v2.0)                    │
│  ┌──────────┐  ┌──────────────┐  ┌─────────┐  ┌─────────────┐  │
│  │💬 Chat   │  │🤖 Workflow   │  │📄 Reports│  │⚙️ Settings  │  │
│  │   Tab    │  │    Tab       │  │   Tab    │  │             │  │
│  └──────────┘  └──────────────┘  └─────────┘  └─────────────┘  │
└──────────────────────────────────────────────────────────────────┘
        │                │                │
┌───────▼────────────────▼────────────────▼───────────────────────┐
│                 INTELLIGENT ROUTER                              │
│  Cost-Aware · Performance-Aware · Auto-Fallback · Retry Logic   │
│  ┌──────────┐  ┌──────────┐  ┌──────────────────┐              │
│  │Gemini 2.5│  │   Groq   │  │   OpenRouter     │              │
│  └──────────┘  └──────────┘  └──────────────────┘              │
└─────────────────────────────────────────────────────────────────┘
        │
┌───────▼─────────────────────────────────────────────────────────┐
│            LANGGRAPH AUTONOMOUS WORKFLOW                        │
│                                                                 │
│  📋 Planner → 🔍 Search → 🕷️ Scrape → 📚 RAG                  │
│       ↓                                                         │
│  🔬 Research → 💻 Coding → 📊 Data Analysis                     │
│       ↓                                                         │
│  ✍️ Writer → 📝 Reviewer → ✅ Verifier → 🪞 Reflection          │
│       ↑                                        │                │
│       └──── (NEEDS_IMPROVEMENT) ───────────────┘                │
│                                        │                        │
│                                   📄 Report Gen → END           │
└─────────────────────────────────────────────────────────────────┘
        │
┌───────▼─────────────────────────────────────────────────────────┐
│                    DATA LAYER                                   │
│  ┌──────────┐  ┌──────────────┐  ┌───────────────────────────┐  │
│  │ ChromaDB │  │ 5-Tier Memory│  │   Report Exporter         │  │
│  │(Hybrid   │  │ Conversation │  │   ┌────┐ ┌────┐ ┌───┐    │  │
│  │ Search)  │  │ Session      │  │   │ MD │ │DOCX│ │PDF│    │  │
│  │          │  │ Long-Term    │  │   └────┘ └────┘ └───┘    │  │
│  │          │  │ Preferences  │  │                           │  │
│  │          │  │ Context      │  │                           │  │
│  └──────────┘  └──────────────┘  └───────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

## What's New in v2.0

| Feature | v1.0 | v2.0 |
|---------|------|------|
| **Agents** | 4 | **13** specialized agents |
| **Router** | Task-matching + fallback | **Cost/Performance/Quality-aware** + retry |
| **RAG** | Semantic search | **Hybrid** (semantic + keyword) + query rewriting |
| **Memory** | Sliding window | **5-tier** (Conv + Session + Long-Term + Prefs + Context) |
| **Reflection** | None | **Quality scoring** (5 dimensions) + self-improvement loop |
| **Export** | MD + DOCX | **MD + DOCX + PDF** |
| **Files** | PDF, DOCX, TXT, MD, CSV | + **XLSX** |
| **UI** | Sidebar + chat | **Tabbed dashboard** + agent timeline + usage stats |

## 13 Agents

| # | Agent | Responsibility |
|---|-------|---------------|
| 1 | 📋 **Planner** | Intent analysis, subtask decomposition, execution plan |
| 2 | 🔍 **Search** | Web search via Tavily API |
| 3 | 🕷️ **Scraping** | URL content extraction via Apify |
| 4 | 📚 **RAG** | Knowledge base hybrid search with query rewriting |
| 5 | 🔬 **Research** | Synthesize search + scrape + RAG data |
| 6 | 💻 **Coding** | Code generation, review, and debugging |
| 7 | 📊 **Data Analysis** | Statistics, patterns, and data insights |
| 8 | ✍️ **Writer** | Polished, publication-ready content |
| 9 | 📝 **Reviewer** | Edit for clarity, grammar, structure |
| 10 | ✅ **Verification** | Fact-check against source data |
| 11 | 🪞 **Reflection** | Quality scoring + improvement routing |
| 12 | 🧠 **Memory** | Extract key facts for long-term storage |
| 13 | 📄 **Report Generator** | Professional formatting + export |

## Quick Start

```bash
cd amigomind-ai
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
# Edit .env with your API keys
streamlit run app.py
```

### API Keys

| Key | Required | Source |
|-----|----------|--------|
| `GEMINI_API_KEY` | ✅ | [Google AI Studio](https://aistudio.google.com/apikey) |
| `GROQ_API_KEY` | Optional | [Groq Console](https://console.groq.com/keys) |
| `OPENROUTER_API_KEY` | Optional | [OpenRouter](https://openrouter.ai/keys) |
| `TAVILY_API_KEY` | Optional | [Tavily](https://app.tavily.com/) |
| `APIFY_API_TOKEN` | Optional | [Apify](https://console.apify.com/account/integrations) |

## Usage

### Chat Mode
Use the **💬 Chat** tab for streaming AI conversations with RAG-augmented responses.

### Agent Workflow
Use the **🤖 Agent Workflow** tab to describe a complex task. The 13-agent pipeline will:
1. Analyze intent and create a research plan
2. Search the web, scrape URLs, and query your documents
3. Synthesize research, generate code/analysis if needed
4. Write, review, verify, and self-improve the output
5. Export as MD, DOCX, and PDF

### Reports
The **📄 Reports** tab is your download center for all generated documents.

## Tech Stack

| Category | Technology |
|----------|-----------|
| Frontend | Streamlit (tabbed dashboard) |
| LLM Orchestration | LangChain, LangGraph, LiteLLM |
| LLM Providers | Gemini 2.5, Groq, OpenRouter |
| Search | Tavily API |
| Scraping | Apify API |
| Vector DB | ChromaDB (hybrid search) |
| Embeddings | sentence-transformers |
| Documents | pypdf, python-docx, openpyxl, pandas |
| PDF Generation | fpdf2 |
| Token Counting | tiktoken |
| Retry Logic | tenacity |
| Validation | Pydantic |

## License

MIT License

---

<p align="center">Built with ❤️ by the AmigoMind team</p>
