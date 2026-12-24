
import os
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from src.config import validate_config
from src.agents.graph import run_agent

from src.reporting.citation_validator import validate_citations
from src.reporting.claim_validator import detect_quantitative_claims

from src.reporting.report_generator import (
    generate_markdown_report,
    save_report,
)

from src.reporting.pdf_generator import generate_pdf_report


# ============================================================
# CONFIGURATION
# ============================================================

load_dotenv()

st.set_page_config(
    page_title="AI Research & Report Agent",
    layout="wide",
    initial_sidebar_state="expanded",
)

APP_TITLE = "AI Research & Report Agent"
REPORT_DIR = Path("reports")


# ============================================================
# CUSTOM CSS
# ============================================================

def load_custom_css():
    st.markdown(
        """
        <style>
        .stApp {
            background-color: #0E1110;
            color: #E8F1EA;
        }

        [data-testid="stSidebar"] {
            background-color: #151D18;
            border-right: 1px solid #263A2C;
        }

        [data-testid="stHeader"] {
            background-color: rgba(14, 17, 16, 0.9);
        }

        h1, h2, h3 {
            color: #E8F1EA;
        }

        .main-title {
            font-size: 2.2rem;
            font-weight: 750;
            color: #75D69A;
            margin-bottom: 0.2rem;
        }

        .subtitle {
            color: #9BAFA1;
            font-size: 1rem;
            margin-bottom: 1.5rem;
        }

        .section-label {
            color: #75D69A;
            font-size: 0.8rem;
            font-weight: 700;
            letter-spacing: 0.12em;
            text-transform: uppercase;
        }

        .status-card {
            background-color: #17231B;
            border: 1px solid #2B4432;
            border-radius: 12px;
            padding: 16px;
            margin-bottom: 10px;
        }

        .status-pass {
            color: #75D69A;
            font-weight: 700;
        }

        .status-warning {
            color: #E7C66B;
            font-weight: 700;
        }

        .muted-text {
            color: #9BAFA1;
            font-size: 0.9rem;
        }

        div[data-testid="stMetric"] {
            background-color: #17231B;
            border: 1px solid #2B4432;
            padding: 16px;
            border-radius: 12px;
        }

        div[data-testid="stMetricLabel"] {
            color: #A8B9AC;
        }

        div[data-testid="stMetricValue"] {
            color: #75D69A;
        }

        .stButton > button {
            background-color: #286B43;
            color: white;
            border: 1px solid #3B8C5B;
            border-radius: 8px;
            font-weight: 650;
            min-height: 42px;
        }

        .stButton > button:hover {
            background-color: #347F52;
            color: white;
            border-color: #75D69A;
        }

        .stDownloadButton > button {
            background-color: #1D3023;
            color: #75D69A;
            border: 1px solid #3B6748;
            border-radius: 8px;
            width: 100%;
        }

        .stDownloadButton > button:hover {
            background-color: #294A34;
            color: white;
            border-color: #75D69A;
        }

        div[data-baseweb="input"] > div,
        div[data-baseweb="textarea"] > div {
            background-color: #17211B;
            border-color: #35513D;
        }

        div[data-baseweb="select"] > div {
            background-color: #17211B;
            border-color: #35513D;
        }

        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
            border-bottom: 1px solid #2B4432;
        }

        .stTabs [data-baseweb="tab"] {
            color: #A8B9AC;
        }

        .stTabs [aria-selected="true"] {
            color: #75D69A !important;
        }

        hr {
            border-color: #263A2C;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# SESSION STATE
# ============================================================

def initialize_session_state():
    defaults = {
        "research_result": None,
        "citation_report": None,
        "claim_report": None,
        "markdown_content": None,
        "markdown_path": None,
        "pdf_path": None,
        "pdf_error": None,
        "pdf_ready": False,
        "research_query": "",
        "generated_at": None,
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def clear_previous_results():
    st.session_state.research_result = None
    st.session_state.citation_report = None
    st.session_state.claim_report = None
    st.session_state.markdown_content = None
    st.session_state.markdown_path = None
    st.session_state.pdf_path = None
    st.session_state.pdf_error = None
    st.session_state.pdf_ready = False
    st.session_state.research_query = ""
    st.session_state.generated_at = None


# ============================================================
# RESEARCH PIPELINE
# ============================================================

def execute_research(query: str, status_container):
    """
    Run the research pipeline and report only observable stage boundaries.
    The current run_agent() call does not expose internal LangGraph node events.
    """

    status_container.write("Validating API configuration...")
    validate_config()

    if not os.getenv("TAVILY_API_KEY"):
        raise ValueError(
            "TAVILY_API_KEY is missing. Check your .env file."
        )

    status_container.write(
        "Running the LangGraph research workflow. "
        "Planning, web search, and synthesis run inside this operation."
    )
    result = run_agent(query)

    answer = result.get("answer", "")
    research_tasks = result.get("research_tasks", [])
    sources = result.get("sources", [])

    if not answer:
        raise RuntimeError(
            "The research agent returned an empty answer."
        )

    status_container.write("Validating citations and quantitative claims...")
    citation_report = validate_citations(
        answer,
        sources,
    )

    claim_report = detect_quantitative_claims(
        answer
    )

    # Generate unique report filenames.
    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    markdown_filename = (
        f"research_report_{timestamp}.md"
    )

    pdf_filename = (
        f"research_report_{timestamp}.pdf"
    )

    status_container.write("Generating the Markdown report...")
    markdown_content = generate_markdown_report(
        query=query,
        research_tasks=research_tasks,
        answer=answer,
        sources=sources,
        citation_report=citation_report,
        claim_report=claim_report,
    )

    markdown_path = save_report(
        markdown_content,
        filename=markdown_filename,
    )

    # PDF generation is deferred until the user requests PDF export.
    pdf_path = None
    pdf_error = None

    return {
        "result": result,
        "citation_report": citation_report,
        "claim_report": claim_report,
        "markdown_content": markdown_content,
        "markdown_path": markdown_path,
        "pdf_path": pdf_path,
        "pdf_error": pdf_error,
        "query": query,
        "generated_at": datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        ),
    }


# ============================================================
# RESEARCH INPUT
# ============================================================

def render_research_input():
    st.markdown(
        '<div class="section-label">Research Workspace</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="main-title">AI Research Agent</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="subtitle">
        Research, analyze, validate, and generate evidence-based reports.
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.form("research_form"):
        query = st.text_area(
            "Research Topic",
            placeholder=(
                "Example: Analyze the entry-level AI Engineer "
                "job market in Vietnam. Focus on technical skills, "
                "frameworks, salary ranges, and hiring industries."
            ),
            height=140,
            help="Enter a clear research question or topic.",
        )

        submitted = st.form_submit_button(
            "Start Research",
            use_container_width=True,
        )

    if submitted:
        query = query.strip()

        if not query:
            st.warning(
                "Please enter a research topic before starting."
            )
            return

        clear_previous_results()

        try:
            with st.status(
                "Research agent is working...",
                expanded=True,
            ) as status:
                output = execute_research(query, status)
                status.write("Research and Markdown report generation completed.")
                status.update(
                    label="Research completed.",
                    state="complete",
                    expanded=False,
                )

            st.session_state.research_result = output["result"]
            st.session_state.citation_report = output[
                "citation_report"
            ]
            st.session_state.claim_report = output[
                "claim_report"
            ]
            st.session_state.markdown_content = output[
                "markdown_content"
            ]
            st.session_state.markdown_path = output[
                "markdown_path"
            ]
            st.session_state.pdf_path = output[
                "pdf_path"
            ]
            st.session_state.pdf_error = output[
                "pdf_error"
            ]
            st.session_state.pdf_ready = False
            st.session_state.research_query = output["query"]
            st.session_state.generated_at = output[
                "generated_at"
            ]

            st.success("Research report generated successfully.")
            st.rerun()

        except Exception as error:
            st.error(
                f"Research failed: {error}"
            )


# ============================================================
# OVERVIEW METRICS
# ============================================================

def render_overview():
    result = st.session_state.research_result

    if not result:
        return

    citation_report = st.session_state.citation_report
    claim_report = st.session_state.claim_report

    sources = result.get("sources", [])
    tasks = result.get("research_tasks", [])

    citation_status = (
        "PASS"
        if citation_report.get("is_valid", False)
        else "WARNING"
    )

    claim_status = (
        "PASS"
        if claim_report.get("is_valid", False)
        else "WARNING"
    )

    st.divider()

    st.markdown("### Research Overview")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Research Tasks",
            len(tasks),
        )

    with col2:
        st.metric(
            "Selected Sources",
            len(sources),
        )

    with col3:
        st.metric(
            "Citation Validation",
            citation_status,
        )

    with col4:
        st.metric(
            "Claim Validation",
            claim_status,
        )

    st.caption(
        f"Generated at: {st.session_state.generated_at}"
    )


# ============================================================
# RESEARCH PLAN
# ============================================================

def render_research_plan():
    result = st.session_state.research_result

    if not result:
        return

    st.markdown("### Research Plan")

    tasks = result.get("research_tasks", [])

    if not tasks:
        st.info("No research tasks available.")
        return

    for index, task in enumerate(tasks, start=1):
        st.markdown(
            f"**{index}.** {task}"
        )


# ============================================================
# RESEARCH FINDINGS
# ============================================================

def render_research_findings():
    result = st.session_state.research_result

    if not result:
        return

    st.markdown("### Research Findings")

    answer = result.get("answer", "")

    if answer:
        st.markdown(answer)
    else:
        st.warning("No research findings were generated.")


# ============================================================
# SOURCE EXPLORER
# ============================================================

def render_sources():
    result = st.session_state.research_result

    if not result:
        return

    st.markdown("### Source Explorer")

    sources = result.get("sources", [])

    if not sources:
        st.info("No sources were collected.")
        return

    source_rows = []

    for index, source in enumerate(sources, start=1):
        source_rows.append({
            "Reference": f"[{index}]",
            "Title": source.get("title", "Untitled"),
            "Research Task": source.get("task", "Not specified"),
            "URL": source.get("url", ""),
            "Score": source.get("score", 0.0),
        })

    dataframe = pd.DataFrame(source_rows)

    st.dataframe(
        dataframe,
        use_container_width=True,
        hide_index=True,
        column_config={
            "URL": st.column_config.LinkColumn(
                "Source URL",
                display_text="Open source",
            ),
            "Score": st.column_config.NumberColumn(
                "Relevance Score",
                format="%.3f",
            ),
        },
    )


# ============================================================
# VALIDATION DASHBOARD
# ============================================================

def render_validation():
    citation_report = st.session_state.citation_report
    claim_report = st.session_state.claim_report

    if not citation_report or not claim_report:
        return

    st.markdown("### Validation Dashboard")

    citation_status = citation_report.get(
        "is_valid",
        False,
    )

    claim_status = claim_report.get(
        "is_valid",
        False,
    )

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### Citation Validation")

        if citation_status:
            st.success("PASS")
        else:
            st.warning("WARNING")

        st.metric(
            "Total Sources",
            citation_report.get("total_sources", 0),
        )

        st.metric(
            "Citation Count",
            citation_report.get("citation_count", 0),
        )

        st.write(
            "**Citations Found**",
            citation_report.get("citations_found", []),
        )

        st.write(
            "**Missing References**",
            citation_report.get("missing_references", []),
        )

        st.write(
            "**Unused References**",
            citation_report.get("unused_references", []),
        )

        st.write(
            "**Invalid References**",
            citation_report.get("invalid_references", []),
        )

        st.write(
            "**Duplicate URLs**",
            citation_report.get("duplicate_urls", []),
        )

    with col2:
        st.markdown("#### Quantitative Claim Validation")

        if claim_status:
            st.success("PASS")
        else:
            st.warning("WARNING")

        st.metric(
            "Uncited Claims",
            claim_report.get("total_claims", 0),
        )

        st.write(
            claim_report.get(
                "message",
                "No validation message available.",
            )
        )

        findings = claim_report.get("findings", [])

        if findings:
            for index, finding in enumerate(findings, start=1):
                with st.expander(
                    f"Uncited claim {index} – Line {finding.get('line', '?')}"
                ):
                    st.write(finding.get("sentence", ""))
                    st.write(
                        "**Detected numbers:**",
                        finding.get("detected_numbers", []),
                    )
                    st.write(
                        "**Issue:**",
                        finding.get("issue", ""),
                    )
        else:
            st.info("No uncited quantitative claims detected.")

    # Source classifications.
    classifications = citation_report.get(
        "source_classifications",
        [],
    )

    st.markdown("#### Source Classifications")

    if classifications:
        st.dataframe(
            pd.DataFrame(classifications),
            use_container_width=True,
            hide_index=True,
        )

    # Validator warnings.
    warnings = citation_report.get("warnings", [])

    if warnings:
        st.markdown("#### Citation Warnings")

        for warning in warnings:
            st.warning(warning)

    st.info(
        "Validation is structural and heuristic-based. "
        "PASS does not guarantee factual accuracy or semantic "
        "citation support. Always verify important claims "
        "against their original sources."
    )


# ============================================================
# REPORT EXPORT
# ============================================================

def render_report_export():
    markdown_content = st.session_state.markdown_content

    if not markdown_content:
        return

    st.markdown("### Export Reports")

    col1, col2 = st.columns(2)

    with col1:
        markdown_path = st.session_state.markdown_path

        if markdown_path and Path(markdown_path).exists():
            with open(markdown_path, "rb") as file:
                st.download_button(
                    label="Download Markdown",
                    data=file.read(),
                    file_name=Path(markdown_path).name,
                    mime="text/markdown",
                    use_container_width=True,
                    on_click="ignore",
                )
        else:
            st.warning("Markdown report is unavailable.")

    with col2:
        pdf_path = st.session_state.pdf_path

        if not st.session_state.get("pdf_ready", False):
            if st.button(
                "Prepare PDF",
                use_container_width=True,
                key="prepare_pdf_button",
            ):
                try:
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    pdf_path = generate_pdf_report(
                        markdown_content=markdown_content,
                        filename=f"research_report_{timestamp}.pdf",
                    )
                    st.session_state.pdf_path = pdf_path
                    st.session_state.pdf_error = None
                    st.session_state.pdf_ready = True
                    st.rerun()
                except Exception as error:
                    st.session_state.pdf_error = str(error)
                    st.session_state.pdf_ready = False

        pdf_path = st.session_state.pdf_path
        if (
            st.session_state.get("pdf_ready", False)
            and pdf_path
            and Path(pdf_path).exists()
        ):
            with open(pdf_path, "rb") as file:
                st.download_button(
                    label="Download PDF",
                    data=file.read(),
                    file_name=Path(pdf_path).name,
                    mime="application/pdf",
                    use_container_width=True,
                    on_click="ignore",
                )
        elif not st.session_state.get("pdf_ready", False):
            st.caption("Prepare the PDF when you are ready to download it.")

    if st.session_state.pdf_error:
        st.warning(
            "Markdown was generated, but PDF export failed: "
            f"{st.session_state.pdf_error}"
        )

    with st.expander("Preview Markdown Report", expanded=True):
        st.markdown(markdown_content)


# ============================================================
# SIDEBAR
# ============================================================

def render_sidebar():
    with st.sidebar:
        st.markdown(
            """
            <div style="padding: 10px 0 20px 0;">
                <div style="font-size: 1.5rem; font-weight: 750; color: #75D69A;">
                    Research Agent
                </div>
                <div style="color: #9BAFA1; font-size: 0.8rem;">
                    AI Research Workspace
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.divider()

        st.markdown("#### Project Information")

        st.caption("LangGraph Research Workflow")
        st.caption("Groq LLM Integration")
        st.caption("Tavily Web Search")
        st.caption("Automated Report Validation")
        st.caption("Markdown & PDF Export")

        st.divider()

        st.markdown("#### Current Session")

        if st.session_state.research_result:
            st.success("Research completed")
            st.caption(
                st.session_state.research_query
            )
        else:
            st.info("No research session yet.")

        if st.button(
            "Clear Current Results",
            use_container_width=True,
        ):
            clear_previous_results()
            st.rerun()

        st.divider()

        st.caption("AI Research & Report Agent")
        st.caption("Stage 8 – Streamlit Interface")


# ============================================================
# MAIN APPLICATION
# ============================================================

def main():
    load_custom_css()
    initialize_session_state()
    render_sidebar()

    render_research_input()

    if st.session_state.research_result:
        render_overview()

        tab_findings, tab_sources, tab_validation, tab_export = (
            st.tabs([
                "Research Findings",
                "Sources",
                "Validation",
                "Export Reports",
            ])
        )

        with tab_findings:
            render_research_plan()
            st.divider()
            render_research_findings()

        with tab_sources:
            render_sources()

        with tab_validation:
            render_validation()

        with tab_export:
            render_report_export()


if __name__ == "__main__":
    main()
