# Code Review Agent — NLP Assignment 2

> **GitHub Repository:** https://github.com/jjayytm/code-review-agent  
> **Option B: Code Review Agent**  
> Cambrian College · Graduate Certificate in Artificial Intelligence · Natural Language Processing

---

## Project Description

This project implements an AI-powered **Code Review Agent** built with **LangGraph** and an **MCP (Model Context Protocol) server**. The user supplies a Python file path; the agent then automatically:

1. Reads the file through the MCP server
2. Runs the **Ruff** linter to collect warnings and errors
3. Analyses code complexity using Python's built-in **ast** module
4. Sends all findings to an **LLM** (Anthropic Claude or OpenAI GPT) for a structured review
5. Saves the complete report as a **Markdown file** through the MCP server

---

## Architecture

```mermaid
flowchart TD
    INPUT([User Input\nfile path])

    subgraph AGENT[LangGraph Agent — agent.py]
        direction LR
        N1[lint_node] --> N2[analyze_node] --> N3[review_node] --> N4[report_node]
    end

    INPUT --> N1

    N1 -->|MCP read_file| MCP1[MCP Server\nread_file]
    N2 -->|stdlib ast| AST[ast.parse\nComplexityVisitor]
    N3 -->|LLM API| LLM[OpenAI\ngpt-4o-mini]
    N4 -->|MCP write_report| MCP2[MCP Server\nwrite_report]

    MCP1 --> FILE[(Python file\non disk)]
    MCP2 --> REPORT[(reports/\n.md files)]
```

### LangGraph State Object

```python
class AgentState(TypedDict):
    file_path         : str           # User-supplied path to the .py file
    source_code       : str           # Raw source text (from MCP read_file)
    lint_results      : List[dict]    # Ruff issues (code, message, location)
    complexity_metrics: dict          # AST metrics (functions, classes, etc.)
    review            : str           # Markdown review from the LLM
    report_path       : str           # Absolute path of saved .md report
    error             : Optional[str] # Non-None if a node encountered an error
```

### MCP Server Tools

| Tool | Input | Output | Description |
|---|---|---|---|
| `read_file` | `file_path: str` | `str` | Read and validate a `.py` file; returns its text content |
| `write_report` | `filename: str`, `content: str` | `str` (path) | Save a markdown report to `/reports/`; returns the absolute path |
| `list_reports` | _(none)_ | JSON string | Return all saved reports sorted newest-first with filenames and timestamps |

---

## MCP Server

The MCP server (`mcp_server.py`) is a **stdio-based FastMCP server** that acts as a standardized I/O layer between the agent and the file system. The agent **never touches the file system directly** — all reads and writes go through the MCP server.

### Why MCP?
Decoupling the agent from the file system means that if you later want to store reports in a database or cloud storage, only `mcp_server.py` changes — `agent.py` stays untouched. That is the key benefit of the Model Context Protocol.

### Tools Exposed

#### `read_file(file_path: str) → str`
Reads a `.py` file from disk and returns its full text content. Validates that the file exists and has a `.py` extension before reading. Raises a `ValueError` with a meaningful message if either check fails.

#### `write_report(filename: str, content: str) → str`
Saves a markdown-formatted code review report to the `/reports/` directory. Sanitises the filename to prevent path traversal. Returns the absolute path of the saved file.

#### `list_reports() → str`
Returns a JSON-encoded list of all previously saved reports, sorted newest-first. Each entry contains the `filename` and `modified_at` (ISO-8601 timestamp).

---

## Setup Instructions

### 1. Clone the Repository

```bash
git clone https://github.com/jjayytm/code-review-agent.git
cd NLP_Assignment2
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API Keys

```bash
cp .env.example .env
```

Open `.env` and fill in your API key:

```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-...your-key-here...
LLM_MODEL=gpt-4o-mini
```

> **Get an OpenAI key** at <https://platform.openai.com/api-keys>  
> **Get an Anthropic key** at <https://console.anthropic.com/settings/keys> (if using `LLM_PROVIDER=anthropic`)

### 5. Run the Agent

```bash
python agent.py sample_code.py
```

---

## Usage

### Basic Command

```bash
python agent.py <path_to_python_file>
```

### Example with Sample File

```bash
python agent.py sample_code.py
```

**Expected console output:**

```
============================================================
  Code Review Agent
  Reviewing: sample_code.py
============================================================

[LINT]     3 issue(s) found
[ANALYSIS] 3 function(s), 1 class(es), 42 lines
[REVIEW]   LLM review generated successfully
[REPORT]   Saved to: C:\...\reports\sample_code_review_20250413_153022.md

============================================================
  Review Preview (first 800 characters)
============================================================
### Issues Found
- **High** (Line 16): Missing function docstring (`calculate_average`)
...
```

The full report is saved as a Markdown file in the `reports/` directory.

### Review a Custom File

```bash
python agent.py path/to/your_script.py
```

### List All Saved Reports (via MCP directly)

```python
import asyncio
from agent import call_mcp_tool

reports = asyncio.run(call_mcp_tool("list_reports", {}))
print(reports)
```

---

## Project Structure

```
NLP_Assignment2/
├── agent.py          ← LangGraph workflow (4 nodes + MCP client)
├── mcp_server.py     ← MCP server (read_file, write_report, list_reports)
├── config.py         ← Environment variable loading & path constants
├── sample_code.py    ← Demo Python file with intentional issues
├── .env.example      ← API key template (copy to .env)
├── .gitignore        ← Excludes .env, .venv, __pycache__, etc.
├── requirements.txt  ← Pinned Python dependencies
├── README.md         ← This file
└── reports/          ← Auto-created; stores generated .md review reports
```

---

## Team Contributions

| Member | Contribution |
|---|---|
| Juthamard Jirapanyalerd | Full project implementation — LangGraph pipeline (`agent.py`), MCP server (`mcp_server.py`), configuration (`config.py`), sample code, README, and testing |

---