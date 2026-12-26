import html
import time

import streamlit as st

from src.agents.agents import (
    build_search_agent,
    build_reader_agent,
    writer_chain,
    critic_chain,
)

st.set_page_config(page_title="Research Agent", page_icon="🔎", layout="centered")

st.markdown(
    """
<style>
.block-container {max-width: 920px; padding-top: 3.5rem;}
.hero {text-align: center; margin-bottom: 1.8rem;}
.hero h1 {
    font-size: 2.6rem; font-weight: 800; letter-spacing: -0.03em; padding: 0;
    background: linear-gradient(90deg, #6366f1, #a855f7, #ec4899);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
}
.hero p {opacity: .65; margin-top: .5rem;}
.pipeline {display: grid; grid-template-columns: repeat(4, 1fr); gap: .75rem; margin: 1.2rem 0;}
.agent {
    border: 1px solid rgba(128,128,128,.25); border-radius: 14px;
    padding: .9rem; background: rgba(128,128,128,.05);
}
.agent b {display: block; font-size: .95rem;}
.agent small {opacity: .6;}
.agent.running {border-color: #8b5cf6; box-shadow: 0 0 0 3px rgba(139,92,246,.2);}
.agent.running small {color: #8b5cf6; opacity: 1; animation: pulse 1.2s infinite;}
.agent.done {border-color: rgba(34,197,94,.6);}
.agent.done small {color: #22c55e; opacity: 1;}
.agent.failed {border-color: #ef4444;}
.agent.failed small {color: #ef4444; opacity: 1;}
@keyframes pulse {50% {opacity: .4;}}
@media (max-width: 640px) {.pipeline {grid-template-columns: repeat(2, 1fr);}}
[data-testid="stForm"] {border-radius: 16px; padding: 1.2rem;}
[data-testid="stElementContainer"]:has([data-testid="stFormSubmitButton"]),
[data-testid="stFormSubmitButton"] {width: 100% !important;}
[data-testid="stFormSubmitButton"] button {
    width: 100%; border: 0; border-radius: 10px; color: white; font-weight: 600;
    background: linear-gradient(90deg, #6366f1, #a855f7);
}
[data-testid="stFormSubmitButton"] button:hover {filter: brightness(1.1); color: white;}
[role="tab"][aria-selected="true"] p {color: #8b5cf6;}
.react-aria-SelectionIndicator, [data-baseweb="tab-highlight"] {background-color: #8b5cf6 !important;}
</style>
""",
    unsafe_allow_html=True,
)


def to_text(output) -> str:
    """Turn a string, a LangChain message or a list of content blocks into text."""
    content = getattr(output, "content", output)
    if isinstance(content, list):
        return "\n".join(
            block if isinstance(block, str) else block.get("text", "")
            for block in content
        )
    return str(content)


def search_step(topic, state):
    result = build_search_agent().invoke({
        "messages": [(
            "user",
            f"Find recent, reliable and detailed information about: {topic}",
        )]
    })
    return to_text(result["messages"][-1])


def reader_step(topic, state):
    result = build_reader_agent().invoke({
        "messages": [(
            "user",
            f"Based on the following search results about '{topic}', "
            f"pick the most relevant URL and scrape it for deeper content.\n\n"
            f"Search Results:\n{state['search_results'][:800]}",
        )]
    })
    return to_text(result["messages"][-1])


def writer_step(topic, state):
    research = (
        f"SEARCH RESULTS : \n {state['search_results']} \n\n"
        f"DETAILED SCRAPPED CONTENT : \n {state['scrapped_content']}"
    )
    return to_text(writer_chain.invoke({"topic": topic, "research": research}))


def critic_step(topic, state):
    return to_text(critic_chain.invoke({"report": state["report"]}))


STEPS = [
    ("search_results", "🔍 Search", "Searches the web", search_step),
    ("scrapped_content", "📄 Read", "Scrapes a top source", reader_step),
    ("report", "✍️ Write", "Drafts the report", writer_step),
    ("feedback", "🧐 Critique", "Reviews the draft", critic_step),
]

STATUS_TEXT = {"running": "● Working...", "done": "✓ Complete", "failed": "✕ Failed"}


def draw_pipeline(slot, statuses) -> None:
    cards = "".join(
        f'<div class="agent {status}"><b>{name}</b>'
        f"<small>{STATUS_TEXT.get(status, description)}</small></div>"
        for (_, name, description, _), status in zip(STEPS, statuses)
    )
    slot.markdown(f'<div class="pipeline">{cards}</div>', unsafe_allow_html=True)


def run_pipeline(topic: str, slot) -> None:
    # Results go into session_state as they arrive, so a failure keeps earlier steps.
    state = st.session_state.results = {"topic": topic}
    statuses = st.session_state.statuses = [""] * len(STEPS)
    started = time.time()

    for index, (key, name, _, step) in enumerate(STEPS):
        statuses[index] = "running"
        draw_pipeline(slot, statuses)
        try:
            state[key] = step(topic, state)
        except Exception as error:
            statuses[index] = "failed"
            draw_pipeline(slot, statuses)
            st.error(f"The {name} step failed.")
            st.exception(error)
            break
        statuses[index] = "done"
        draw_pipeline(slot, statuses)

    state["seconds"] = time.time() - started


st.markdown(
    '<div class="hero"><h1>Research Studio</h1>'
    "<p>Four AI agents search, read, write and critique a report on any topic.</p></div>",
    unsafe_allow_html=True,
)

with st.form("research_form"):
    topic = st.text_input(
        "Research topic",
        placeholder="What do you want to research?",
        label_visibility="collapsed",
    )
    submitted = st.form_submit_button("Start research  →")

pipeline_slot = st.empty()
draw_pipeline(pipeline_slot, st.session_state.get("statuses", [""] * len(STEPS)))

if submitted:
    if topic.strip():
        run_pipeline(topic.strip(), pipeline_slot)
    else:
        st.warning("Please enter a topic first.")

results = st.session_state.get("results", {})

if "search_results" in results:
    st.divider()
    st.markdown(f"### {html.escape(results['topic'])}")

    time_col, words_col, steps_col = st.columns(3)
    time_col.metric("Time taken", f"{results.get('seconds', 0):.0f}s", border=True)
    words_col.metric("Report words", len(results.get("report", "").split()), border=True)
    done = sum(key in results for key, *_ in STEPS)
    steps_col.metric("Steps completed", f"{done}/{len(STEPS)}", border=True)

    report_tab, critic_tab, search_tab, scraped_tab = st.tabs(
        ["📝 Report", "🧐 Critic feedback", "🔍 Search results", "📄 Scraped content"]
    )

    with report_tab, st.container(border=True):
        if "report" in results:
            st.download_button(
                "⬇ Download report",
                data=results["report"],
                file_name="research_report.md",
                mime="text/markdown",
            )
            st.markdown(results["report"])
        else:
            st.info("No report was generated.")

    with critic_tab, st.container(border=True):
        st.markdown(results.get("feedback", "No feedback was generated."))

    with search_tab, st.container(border=True):
        st.markdown(results["search_results"])

    with scraped_tab, st.container(border=True):
        st.markdown(results.get("scrapped_content", "Nothing was scraped."))