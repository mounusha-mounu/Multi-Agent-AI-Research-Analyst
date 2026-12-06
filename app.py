import os
import streamlit as st
from dotenv import load_dotenv

from research_graph import run_research
from utils.report import save_report

load_dotenv()

st.set_page_config(
    page_title="Multi-Agent AI Research Analyst",
    page_icon="🔎",
    layout="wide",
)

st.title("🔎 Multi-Agent AI Research Analyst")
st.caption("An agent team that researches, analyzes, checks claims, and writes an evidence-grounded report.")

with st.sidebar:
    st.header("Project configuration")
    st.write("**Orchestration:** LangGraph")
    st.write("**LLM provider:** Groq")
    st.write("**Web search:** Tavily")
    st.divider()
    st.info("Add GROQ_API_KEY and TAVILY_API_KEY to your local .env file. Never share API keys.")

topic = st.text_area(
    "What would you like the agents to research?",
    placeholder="Example: How is generative AI changing healthcare in 2026?",
    height=110,
)

run = st.button("🚀 Start research", type="primary", use_container_width=True)

if run:
    if not topic.strip():
        st.warning("Please enter a research topic.")
    elif not os.getenv("GROQ_API_KEY"):
        st.error("GROQ_API_KEY is missing. Create a .env file using .env.example.")
    else:
        try:
            with st.spinner("The agents are collaborating. This may take a minute..."):
                result = run_research(topic.strip())

            st.success("Research workflow completed.")
            st.subheader("Agent execution")
            for item in result.get("progress", []):
                st.write("✅ " + item)

            st.subheader("Research report")
            st.markdown(result.get("report", "No report was generated."))

            st.subheader("Sources retrieved")
            for i, source in enumerate(result.get("sources", []), start=1):
                st.markdown(f"{i}. [{source['title']}]({source['url']})")
                if source.get("score") is not None:
                    st.caption(f"Search relevance score: {source['score']:.3f}")

            report = result.get("report", "")
            if report:
                st.download_button(
                    "⬇️ Download research report",
                    data=report,
                    file_name="research_report.md",
                    mime="text/markdown",
                    use_container_width=True,
                )
                saved_path = save_report(topic.strip(), report)
                st.caption(f"Local copy saved to: {saved_path}")
        except Exception as exc:
            st.error(f"Research failed: {exc}")
            st.info("Check that your API keys are valid, your model ID is available in Groq, and your internet connection is working.")

st.divider()
st.caption("Research assistant prototype. Always independently verify important claims and source material.")
