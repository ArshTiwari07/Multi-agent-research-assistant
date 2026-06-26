import streamlit as st
from pipeline import run_research_pipeline
import re

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Research Agent",
    page_icon="🔬",
    layout="wide",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Main background */
    .stApp { background-color: #0f1117; }

    /* Card-style containers */
    .step-card {
        background: #1a1d27;
        border: 1px solid #2e3248;
        border-radius: 12px;
        padding: 1.2rem 1.5rem;
        margin-bottom: 1rem;
    }
    .step-card h4 { margin: 0 0 0.5rem 0; color: #a78bfa; font-size: 0.85rem; text-transform: uppercase; letter-spacing: 0.08em; }
    .step-card p  { margin: 0; color: #c9d1d9; font-size: 0.92rem; line-height: 1.6; }

    /* Report box */
    .report-box {
        background: #161b22;
        border: 1px solid #30363d;
        border-radius: 12px;
        padding: 1.5rem 2rem;
        color: #e6edf3;
        font-size: 0.95rem;
        line-height: 1.75;
        white-space: pre-wrap;
    }

    /* Critic score badge */
    .score-badge {
        display: inline-block;
        background: linear-gradient(135deg, #7c3aed, #4f46e5);
        color: white;
        font-size: 1.6rem;
        font-weight: 700;
        padding: 0.4rem 1.2rem;
        border-radius: 999px;
        margin-bottom: 1rem;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] { background: #13151f; }

    /* Step status row */
    .step-status {
        display: flex;
        align-items: center;
        gap: 0.6rem;
        padding: 0.5rem 0;
        font-size: 0.9rem;
        color: #8b949e;
    }
    .step-status.active  { color: #a78bfa; }
    .step-status.done    { color: #3fb950; }

    /* Headings */
    h1, h2, h3 { color: #e6edf3 !important; }

    /* Input */
    .stTextInput > div > div > input {
        background: #1a1d27;
        border: 1px solid #2e3248;
        color: #e6edf3;
        border-radius: 8px;
    }

    /* Button */
    .stButton > button {
        background: linear-gradient(135deg, #7c3aed, #4f46e5);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.6rem 2rem;
        font-weight: 600;
        font-size: 1rem;
        width: 100%;
        transition: opacity 0.2s;
    }
    .stButton > button:hover { opacity: 0.85; }

    /* Divider */
    hr { border-color: #2e3248; }
</style>
""", unsafe_allow_html=True)


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🔬 Research Agent")
    st.markdown("---")
    st.markdown("""
**Pipeline Steps**

🔍 &nbsp; Search Agent  
📖 &nbsp; Reader / Scraper  
✍️ &nbsp; Writer Chain  
🧐 &nbsp; Critic Review  
    """)
    st.markdown("---")
    st.markdown("""
**Powered by**  
`Groq` · `LangChain` · `Tavily`  
`llama-3.3-70b-versatile`
    """)
    st.markdown("---")
    st.caption("Enter a topic and click **Run** to start the full research pipeline.")


# ── Main UI ───────────────────────────────────────────────────────────────────
st.markdown("# 🔬 AI Research Agent")
st.markdown("Automated research powered by **Groq LLaMA 3.3** — searches, scrapes, writes, and critiques a full report in seconds.")
st.markdown("---")

topic = st.text_input(
    "Research Topic",
    placeholder="e.g. Impact of AI on healthcare in 2025",
    label_visibility="visible",
)

run_btn = st.button("🚀 Run Research Pipeline", disabled=not bool(topic.strip()))

# ── Pipeline execution ────────────────────────────────────────────────────────
if run_btn and topic.strip():

    # Live status placeholders
    st.markdown("### ⏳ Pipeline Running…")
    col1, col2 = st.columns(2)

    with col1:
        s1 = st.empty()
        s2 = st.empty()
    with col2:
        s3 = st.empty()
        s4 = st.empty()

    def status(placeholder, icon, label, state="active"):
        color = "#a78bfa" if state == "active" else "#3fb950" if state == "done" else "#8b949e"
        placeholder.markdown(
            f'<div class="step-status" style="color:{color}">{icon} &nbsp; {label}</div>',
            unsafe_allow_html=True,
        )

    status(s1, "🔍", "Search Agent — searching…")
    status(s2, "📖", "Reader Agent — waiting…", "idle")
    status(s3, "✍️", "Writer — waiting…", "idle")
    status(s4, "🧐", "Critic — waiting…", "idle")

    try:
        # ── Step 1: Search ────────────────────────────────────────────────
        from agents import build_search_agent, build_reader_agent, writer_chain, critic_chain

        search_agent = build_search_agent()
        search_result = search_agent.invoke({
            "messages": [("user", f"Find recent, reliable and detailed information about: {topic}")]
        })
        search_results = search_result['messages'][-1].content
        status(s1, "🔍", "Search Agent — done ✓", "done")

        # ── Step 2: Reader ────────────────────────────────────────────────
        status(s2, "📖", "Reader Agent — scraping…", "active")
        reader_agent = build_reader_agent()
        reader_result = reader_agent.invoke({
            "messages": [("user",
                f"Based on the following search results about '{topic}', "
                f"pick the most relevant URL and scrape it for deeper content.\n\n"
                f"Search Results:\n{search_results[:800]}"
            )]
        })
        scraped_content = reader_result['messages'][-1].content
        status(s2, "📖", "Reader Agent — done ✓", "done")

        # ── Step 3: Writer ────────────────────────────────────────────────
        status(s3, "✍️", "Writer — drafting report…", "active")
        research_combined = (
            f"SEARCH RESULTS:\n{search_results}\n\n"
            f"DETAILED SCRAPED CONTENT:\n{scraped_content}"
        )
        report = writer_chain.invoke({"topic": topic, "research": research_combined})
        status(s3, "✍️", "Writer — done ✓", "done")

        # ── Step 4: Critic ────────────────────────────────────────────────
        status(s4, "🧐", "Critic — reviewing…", "active")
        feedback = critic_chain.invoke({"report": report})
        status(s4, "🧐", "Critic — done ✓", "done")

        st.success("✅ Pipeline complete!")
        st.markdown("---")

        # ── Results ───────────────────────────────────────────────────────
        tab1, tab2, tab3 = st.tabs(["📄 Full Report", "🧐 Critic Review", "🔎 Raw Research"])

        with tab1:
            st.markdown("### 📄 Research Report")
            st.markdown(f'<div class="report-box">{report}</div>', unsafe_allow_html=True)
            st.download_button(
                "⬇️ Download Report",
                data=report,
                file_name=f"{topic[:40].replace(' ','_')}_report.txt",
                mime="text/plain",
            )

        with tab2:
            st.markdown("### 🧐 Critic Feedback")

            # Extract score for badge
            score_match = re.search(r"Score:\s*(\d+(?:\.\d+)?/10)", feedback)
            if score_match:
                st.markdown(
                    f'<div class="score-badge">⭐ {score_match.group(1)}</div>',
                    unsafe_allow_html=True,
                )

            # Strengths
            strengths_match = re.search(r"Strengths:(.*?)Areas to Improve:", feedback, re.DOTALL)
            if strengths_match:
                st.markdown("#### ✅ Strengths")
                for line in strengths_match.group(1).strip().splitlines():
                    line = line.strip().lstrip("-").strip()
                    if line:
                        st.markdown(f'<div class="step-card"><p>✔ {line}</p></div>', unsafe_allow_html=True)

            # Areas to improve
            improve_match = re.search(r"Areas to Improve:(.*?)One line verdict:", feedback, re.DOTALL)
            if improve_match:
                st.markdown("#### 🔧 Areas to Improve")
                for line in improve_match.group(1).strip().splitlines():
                    line = line.strip().lstrip("-").strip()
                    if line:
                        st.markdown(f'<div class="step-card"><p>⚠ {line}</p></div>', unsafe_allow_html=True)

            # Verdict
            verdict_match = re.search(r"One line verdict:(.*)", feedback, re.DOTALL)
            if verdict_match:
                verdict = verdict_match.group(1).strip()
                st.markdown("#### 💬 Verdict")
                st.info(verdict)

        with tab3:
            st.markdown("### 🔍 Search Results")
            st.markdown(f'<div class="step-card"><p>{search_results}</p></div>', unsafe_allow_html=True)
            st.markdown("### 🌐 Scraped Content")
            st.markdown(f'<div class="step-card"><p>{scraped_content[:2000]}…</p></div>', unsafe_allow_html=True)

    except Exception as e:
        st.error(f"❌ Pipeline error: {e}")
        st.exception(e)