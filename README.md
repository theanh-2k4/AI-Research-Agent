# AI Research & Report Agent

An AI-powered research assistant that automates web research, information synthesis, citation validation, and report generation using Large Language Models (LLMs) and LangGraph.

## Project Information

- **Project Name:** AI Research & Report Agent
- **Developer:** Ha The Anh
- **Programming Language:** Python 3.11
- **Project Type:** AI Agent / Automated Research System
- **Current Interface:** Command-Line Interface (CLI) and Streamlit Web UI
- **LLM Provider:** Groq
- **Workflow Orchestration:** LangGraph

## Project Overview

AI Research & Report Agent is designed to automate the process of researching a given topic and generating structured research reports.

Instead of relying on a single LLM call, the system uses a multi-step agent workflow to break down research questions, conduct web searches, collect relevant sources, and synthesize findings into a comprehensive report.

The system also includes validation components to check citation structures and identify quantitative claims that may require supporting references.

The project currently follows a modular, graph-based workflow, with future plans to evolve into a more adaptive multi-agent research system.

## Project Objectives

The main objectives are:

- **Automate Research Planning:** Convert a broad research question into smaller, focused research tasks.
- **Automate Web Research:** Retrieve relevant information from external sources using web search APIs.
- **Parallel Research Execution:** Execute multiple research tasks through a LangGraph workflow.
- **Evidence-Based Synthesis:** Generate structured reports using collected research sources.
- **Citation Validation:** Check citation references and identify structural inconsistencies.
- **Quantitative Claim Detection:** Detect numerical claims that may require citations.
- **Report Generation:** Export research results into Markdown and PDF formats.
- **Interactive Interface:** Provide a web-based interface for submitting research topics and reviewing generated reports.

## System Workflow

The current workflow consists of the following steps:

1. **User Input:** Receive a research topic from the user.
2. **Research Planning:** The Planner Agent decomposes the topic into 3–5 research tasks.
3. **Parallel Research:** LangGraph distributes research tasks to parallel research nodes.
4. **Web Search:** Each research task retrieves relevant information through Tavily.
5. **Source Collection:** Collect and prepare research results for synthesis.
6. **Research Synthesis:** The Synthesis Agent generates a structured report based on the collected sources.
7. **Validation:** Run citation validation and quantitative claim detection.
8. **Report Generation:** Generate Markdown and PDF reports.
9. **Output:** Display research results and provide report downloads through the CLI or Streamlit interface.

## Technology Stack

| Category | Technology | Purpose |
|---|---|---|
| Programming Language | Python 3.11 | Main development language |
| LLM Provider | Groq | LLM inference |
| LLM Model | `openai/gpt-oss-120b` | Research planning and synthesis |
| LLM SDK | OpenAI Python SDK | OpenAI-compatible API communication |
| Agent Framework | LangGraph | Workflow orchestration |
| Web Search | Tavily Search API | Retrieve online research sources |
| Data Validation | Pydantic | Data validation and structured schemas |
| Environment Configuration | python-dotenv | Load environment variables |
| Web Interface | Streamlit | Interactive research dashboard |
| PDF Generation | ReportLab | Export research reports to PDF |
| Report Format | Markdown | Generate structured research documents |

### External APIs

**1. Groq API**

- Provider: Groq
- Model: `openai/gpt-oss-120b`
- Purpose: Power research planning and report synthesis.
- API endpoint: `https://api.groq.com/openai/v1`
- Documentation: https://console.groq.com/docs

**2. Tavily Search API**

- Provider: Tavily
- Purpose: Retrieve relevant web search results for research tasks.
- Documentation: https://docs.tavily.com/

## Project Structure

```text
AI-Research-Agent/
│
├── .streamlit/
│   └── config.toml
│
├── src/
│   ├── agents/
│   │   ├── graph.py
│   │   ├── planner.py
│   │   └── llm_client.py
│   │
│   ├── nodes/
│   │   ├── research.py
│   │   └── synthesis.py
│   │
│   ├── reporting/
│   │   ├── citation_validator.py
│   │   ├── claim_validator.py
│   │   ├── report_generator.py
│   │   └── pdf_generator.py
│   │
│   ├── tools/
│   │   └── web_search.py
│   │
│   └── config.py
│
├── tests/
│   ├── test_citation_validator.py
│   ├── test_claim_validator.py
│   ├── test_pdf_generator.py
│   ├── test_report_generator.py
│   ├── test_search.py
│   └── ...
│
├── reports/
│
├── .env.example
├── .gitignore
├── app.py
├── main.py
└── README.md
```

### Main Components

| Component | Responsibility |
|---|---|
| `app.py` | Streamlit web application |
| `main.py` | CLI entry point and end-to-end execution |
| `config.py` | Environment and API configuration |
| `graph.py` | Define and execute the LangGraph workflow |
| `planner.py` | Generate research tasks from the user's question |
| `llm_client.py` | Configure and communicate with the LLM |
| `research.py` | Execute research tasks and collect web results |
| `web_search.py` | Integrate with the Tavily Search API |
| `synthesis.py` | Synthesize collected information into a report |
| `citation_validator.py` | Validate citation and reference structures |
| `claim_validator.py` | Detect quantitative claims requiring citations |
| `report_generator.py` | Generate and save Markdown reports |
| `pdf_generator.py` | Convert Markdown reports into PDF documents |

*Note: The structure above represents the intended project organization. Update the test filenames or directory entries if the actual repository differs.*

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/theanh-2k4/AI-Research-Agent.git
cd AI-Research-Agent
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it:

**Windows PowerShell**

```powershell
.\.venv\Scripts\Activate.ps1
```

**Linux / macOS**

```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install langgraph openai tavily-python pydantic python-dotenv streamlit reportlab
```

### 4. Configure Environment Variables

Create a local `.env` file from the provided template.

**Windows PowerShell**

```powershell
Copy-Item .env.example .env
```

**Linux / macOS**

```bash
cp .env.example .env
```

Open `.env` and provide your API credentials:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
GROQ_BASE_URL=https://api.groq.com/openai/v1

TAVILY_API_KEY=your_tavily_api_key
```

API keys can be obtained from:

- Groq: https://console.groq.com/keys
- Tavily: https://app.tavily.com/

**Important:** Never commit your `.env` file or expose API credentials in a public repository.

## Usage

### Command-Line Interface

Run the research agent:

```bash
python main.py
```

Follow the CLI instructions to submit a research topic and generate a report.

### Streamlit Web Interface

Start the web application:

```bash
python -m streamlit run app.py
```

Open the local URL displayed in the terminal, usually:

```text
http://localhost:8501
```

The web interface provides:

- Research topic submission
- Research plan and findings overview
- Collected source inspection
- Citation and quantitative claim validation results
- Markdown report preview
- Markdown and PDF report downloads

## Validation and Testing

The project includes unit and integration tests for its core components.

Testing is implemented using Python's built-in `unittest` framework.

Run the test suite:

```bash
python -m unittest discover -s tests -v
```

### Current Test Coverage

The existing test suite has reached **47 passing tests** in the previous verified run.

Test areas include:

- Citation validation
- Quantitative claim detection
- Report generation
- PDF generation
- Web search integration
- Research planning
- LangGraph workflow
- Environment configuration
- Regression and integration testing

*The 47-test result refers to the previously verified test run. New changes should be tested again before release.*

## Development Roadmap

The project is developed incrementally through the following stages.

| Stage | Description | Status |
|---|---|---|
| 1 | Python environment and API configuration | Completed |
| 2 | LLM client and basic LangGraph workflow | Completed |
| 3 | Tavily web search integration | Completed |
| 4 | Research planning, parallel execution, and synthesis | Completed |
| 5 | Markdown report generation | Completed |
| 6.1 | Citation Validator | Completed |
| 6.2 | Source Classification | Completed |
| 6.3 | Quantitative Claim Detection | Completed |
| 6.4 | Integration Testing | Completed |
| 7 | PDF Report Export | Implemented |
| 8 | Streamlit Web Interface | Implemented; testing and refinement ongoing |
| 9 | Project documentation, dependency management, and final cleanup | Pending |
| 10 | Research quality and token optimization | In progress |

### Future Improvements

The next development phase will focus on improving research quality, adaptability, and reliability.

**1. Adaptive Research Planning**

- Dynamically determine the number of research tasks based on topic complexity.
- Adjust search depth and source requirements according to research needs.
- Expand research when important questions remain unanswered.
- Improve source diversity and information coverage.

**2. Multi-Agent Architecture**

Explore a more specialized agent architecture, potentially including:

- Planning Agent
- Research Agents
- Evidence Verification Agent
- Citation Verification Agent
- Synthesis Agent
- Report Generation Agent

**3. Evidence and Citation Verification**

- Verify whether citations actually support the associated claims.
- Detect unsupported or contradictory statements.
- Improve quantitative claim validation.
- Identify suspicious numerical ranges, inconsistent units, and possible data errors.

**4. Research Quality Optimization**

- Improve source relevance and reliability assessment.
- Reduce redundant search results.
- Improve synthesis accuracy.
- Optimize token usage and LLM calls.

**5. User Interface Improvements**

- Improve Markdown rendering and report preview.
- Improve research progress feedback.
- Refine session state management.
- Improve report download behavior.

These improvements are planned development directions and are not yet implemented features.

## Current Limitations

The current implementation has several limitations:

- Research planning currently generates a predefined range of 3–5 tasks.
- Source collection and synthesis use configured source limits rather than fully adaptive research depth.
- Citation validation primarily checks structural consistency; it does not guarantee that a source semantically supports every cited claim.
- Quantitative claim detection is heuristic-based and does not independently establish whether a numerical value is factually correct.
- Research quality depends on the relevance, reliability, and availability of external search results.
- The Streamlit interface still requires further testing and refinement.

## License

This project is developed for educational and portfolio purposes.

