import html
import random

import streamlit as st
import streamlit.components.v1 as components

from engine import (
    MAX_EXPRESSIONS,
    MAX_INPUT_NUMBER,
    PRESETS,
    answers_match,
    correct_answer,
    evaluate_text,
    format_result,
    make_quiz_question,
    working_steps,
)

st.set_page_config(page_title="Arithmetic Prism", page_icon="🔷", layout="centered")

# ---------- Fonts ----------
# Load Google Fonts into the page head directly. A <style>@import</style> inside
# st.markdown is often ignored by Streamlit.
components.html(
    """
    <script>
    (function () {
      var doc = window.parent.document;
      if (doc.getElementById("arith-fonts")) return;
      var link = doc.createElement("link");
      link.id = "arith-fonts";
      link.rel = "stylesheet";
      link.href = "https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap";
      doc.head.appendChild(link);
    })();
    </script>
    """,
    height=0,
)

# ---------- Look and feel ----------
# Soft lilac-to-peach background, frosted white glass cards, deep ink text.
INK = "#201c3f"
INK_SOFT = "#4d4875"

STYLE = f"""
<style>
.stApp {{
    background:
        radial-gradient(900px 560px at 0% 0%, #c9bdff 0%, transparent 60%),
        radial-gradient(860px 560px at 100% 15%, #ffd3e6 0%, transparent 55%),
        linear-gradient(165deg, #e9e4ff 0%, #f6e9f3 55%, #fde8dc 100%);
    background-attachment: fixed;
}}

.stApp p, .stApp label, .stApp h2, .stApp h3,
[data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] p,
[data-testid="stMarkdownContainer"] p {{
    font-family: 'Inter', system-ui, -apple-system, sans-serif;
    color: {INK} !important;
}}
[data-testid="stCaptionContainer"] {{ color: {INK_SOFT} !important; }}

.stApp h1.hero {{
    font-family: 'Fraunces', Georgia, 'Times New Roman', serif !important;
    font-weight: 600 !important;
    font-size: 3.1rem !important;
    line-height: 1.05 !important;
    letter-spacing: -0.02em !important;
    color: {INK} !important;
    margin: 0.75rem 0 0.35rem 0 !important;
}}
.lede {{
    font-family: 'Inter', system-ui, sans-serif;
    font-size: 1.02rem;
    color: {INK_SOFT} !important;
    margin: 0 0 1.75rem 0;
}}

[data-testid="stVerticalBlockBorderWrapper"] {{
    background: rgba(255, 255, 255, 0.42);
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    border: 1px solid rgba(255, 255, 255, 0.8) !important;
    border-radius: 24px !important;
    box-shadow: 0 18px 50px rgba(74, 56, 140, 0.14);
    padding: 0.6rem 0.9rem;
    margin-bottom: 1.1rem;
}}

[data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="textarea"],
[data-baseweb="select"] > div, [data-baseweb="select"] [role="combobox"] {{
    background-color: #ffffff !important;
    border-radius: 14px !important;
    color: {INK} !important;
}}
input, textarea, [data-baseweb="select"] input, [data-baseweb="select"] div {{
    background: transparent !important;
    color: {INK} !important;
    -webkit-text-fill-color: {INK} !important;
    font-family: 'Inter', system-ui, sans-serif !important;
}}
input::placeholder, textarea::placeholder {{
    color: {INK_SOFT} !important;
    -webkit-text-fill-color: {INK_SOFT} !important;
    opacity: 1 !important;
}}
[data-testid="stNumberInputContainer"] button {{
    color: {INK} !important;
    background: rgba(255, 255, 255, 0.9) !important;
}}
[data-testid="stNumberInputContainer"] button svg {{
    fill: {INK} !important;
}}

[data-testid="stPills"] button {{
    background: rgba(255, 255, 255, 0.9) !important;
    border: 1px solid rgba(74, 56, 140, 0.25) !important;
    border-radius: 999px !important;
    padding: 0.35rem 1rem !important;
}}
[data-testid="stPills"] button p,
[data-testid="stPills"] button span,
[data-testid="stPills"] button div {{
    color: {INK} !important;
    font-family: 'Inter', system-ui, sans-serif !important;
    font-weight: 500 !important;
}}
[data-testid="stPills"] button[aria-checked="true"] {{
    background: {INK} !important;
    border-color: {INK} !important;
}}
[data-testid="stPills"] button[aria-checked="true"] p,
[data-testid="stPills"] button[aria-checked="true"] span,
[data-testid="stPills"] button[aria-checked="true"] div {{
    color: #ffffff !important;
}}

[data-baseweb="tag"] {{
    background-color: {INK} !important;
    border-radius: 999px !important;
}}
[data-baseweb="tag"] span {{
    color: #ffffff !important;
}}

[data-testid="stExpander"] details {{
    background: rgba(255, 255, 255, 0.55) !important;
    border: 1px solid rgba(255, 255, 255, 0.85) !important;
    border-radius: 16px !important;
}}
[data-testid="stExpander"] summary {{
    background: transparent !important;
}}
[data-testid="stExpander"] summary p {{
    color: {INK} !important;
    font-weight: 500;
}}

.table-head, .row {{
    display: grid;
    grid-template-columns: 3fr 2fr;
    gap: 16px;
    align-items: center;
    padding: 14px 6px;
}}
.table-head {{
    font-family: 'Inter', system-ui, sans-serif;
    color: {INK_SOFT};
    font-size: 0.85rem;
    font-weight: 500;
    border-bottom: 1px solid rgba(74, 56, 140, 0.18);
}}
.row {{
    border-bottom: 1px solid rgba(74, 56, 140, 0.1);
}}
.row:last-child {{ border-bottom: none; }}
.expr {{
    font-family: 'JetBrains Mono', ui-monospace, monospace;
    font-size: 0.95rem;
    color: {INK};
    overflow-wrap: anywhere;
}}
.res {{
    font-family: 'Fraunces', Georgia, serif;
    font-size: 1.6rem;
    font-weight: 600;
    font-variant-numeric: lining-nums tabular-nums;
    text-align: right;
    color: {INK};
    overflow-wrap: anywhere;
}}
.res.err {{
    font-family: 'Inter', system-ui, sans-serif;
    font-size: 0.92rem;
    font-weight: 500;
    text-align: right;
    color: #9b2c4a;
}}
.empty {{
    font-family: 'Inter', system-ui, sans-serif;
    color: {INK_SOFT};
    padding: 1rem 0.5rem;
}}

.steps {{
    grid-column: 1 / -1;
    margin: 0.4rem 0 0 0;
    padding-left: 1.2rem;
    font-family: 'JetBrains Mono', ui-monospace, monospace;
    font-size: 0.88rem;
    color: {INK_SOFT};
}}
.steps li {{ margin: 0.15rem 0; }}
.quiz-q {{
    font-family: 'JetBrains Mono', ui-monospace, monospace;
    font-size: 1.5rem;
    font-weight: 500;
    color: {INK};
    margin: 0.25rem 0 0.5rem 0;
}}
</style>
"""
st.markdown(STYLE, unsafe_allow_html=True)

# ---------- Page ----------
st.markdown('<h1 class="hero">Arithmetic Prism</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="lede">Learn the order Python works in, one step at a time.</p>',
    unsafe_allow_html=True,
)

with st.expander("New here? Start here", expanded=not st.session_state.get("seen_intro", False)):
    st.markdown(
        "1. **Pick a mode.** Practice shows answers. Quiz asks you to work them out.\n"
        "2. **Pick equations.** Choose a topic, then tick the ones you want.\n"
        "3. **Turn on the steps.** See each calculation in the order Python does it."
    )
st.session_state["seen_intro"] = True

mode = st.pills("Mode", ["Practice", "Quiz"], default="Practice") or "Practice"


def result_row(expr, text, is_error=False, steps=None):
    cls = "res err" if is_error else "res"
    steps_html = ""
    if steps:
        items = "".join(f"<li>{html.escape(s)}</li>" for s in steps)
        steps_html = f'<ol class="steps">{items}</ol>'
    return (
        f'<div class="row">'
        f'<div class="expr">{html.escape(expr)}</div>'
        f'<div class="{cls}">{html.escape(text)}</div>'
        f"{steps_html}"
        f"</div>"
    )


if mode == "Practice":
    with st.container(border=True):
        col_x, col_y, col_z = st.columns(3)
        with col_x:
            x = st.number_input("X", value=5, min_value=-MAX_INPUT_NUMBER, max_value=MAX_INPUT_NUMBER)
        with col_y:
            y = st.number_input("Y", value=7, min_value=-MAX_INPUT_NUMBER, max_value=MAX_INPUT_NUMBER)
        with col_z:
            z = st.number_input("Z", value=3, min_value=-MAX_INPUT_NUMBER, max_value=MAX_INPUT_NUMBER)

    with st.container(border=True):
        topic = st.pills("Topic", list(PRESETS.keys()), default="Basics") or "Basics"
        options = PRESETS[topic]
        chosen = st.multiselect(
            "Equations",
            options,
            default=options[:3],
            key=f"picked_{topic}",
        )
        show_steps = st.toggle("Show the steps", value=False)
        with st.expander("Write your own equation"):
            custom_text = st.text_area(
                "One equation per line",
                placeholder="e.g. X > Y and Z != 0",
                height=100,
                max_chars=4000,
                label_visibility="collapsed",
            )

    custom = [line.strip() for line in custom_text.splitlines() if line.strip()]
    expressions = chosen + custom
    if len(expressions) > MAX_EXPRESSIONS:
        st.warning(f"Only the first {MAX_EXPRESSIONS} equations are shown.")
        expressions = expressions[:MAX_EXPRESSIONS]

    values = {"X": x, "Y": y, "Z": z}

    rows_html = []
    for expr in expressions:
        ok, text = evaluate_text(expr, values)
        steps = None
        if show_steps and ok:
            steps = working_steps(expr, values) or [
                "No arithmetic steps here: this one compares or picks between values."
            ]
        rows_html.append(result_row(expr, text, is_error=not ok, steps=steps))

    with st.container(border=True):
        if not rows_html:
            st.markdown(
                '<div class="empty">Pick an equation above to see its answer.</div>',
                unsafe_allow_html=True,
            )
        else:
            table = (
                '<div class="table-head"><div>Equation</div><div style="text-align:right">Answer</div></div>'
                + "".join(rows_html)
            )
            st.markdown(table, unsafe_allow_html=True)

else:
    # ----- Quiz mode -----
    def new_quiz():
        expression, quiz_values = make_quiz_question(random.Random())
        st.session_state.quiz_expr = expression
        st.session_state.quiz_values = quiz_values
        st.session_state.answered = False
        st.session_state.feedback = None
        st.session_state.quiz_answer = ""

    if "quiz_expr" not in st.session_state:
        new_quiz()
    st.session_state.setdefault("score", 0)
    st.session_state.setdefault("total", 0)

    expression = st.session_state.quiz_expr
    quiz_values = st.session_state.quiz_values
    answered = st.session_state.answered

    with st.container(border=True):
        score_slot = st.empty()
        st.subheader("Work out the answer")
        st.markdown(f'<div class="quiz-q">{html.escape(expression)}</div>', unsafe_allow_html=True)
        st.caption(f"X = {quiz_values['X']}   Y = {quiz_values['Y']}   Z = {quiz_values['Z']}")

        with st.form("quiz_form"):
            guess_text = st.text_input(
                "Your answer",
                placeholder="Type a number, for example 12 or 0.71",
                key="quiz_answer",
            )
            submitted = st.form_submit_button("Check answer", disabled=answered)

        if submitted and not answered:
            try:
                guess = float(guess_text)
            except ValueError:
                st.warning("Type a number, for example 12 or 0.71.")
            else:
                correct = correct_answer(expression, quiz_values)
                right = answers_match(guess, correct)
                st.session_state.total += 1
                if right:
                    st.session_state.score += 1
                st.session_state.answered = True
                st.session_state.feedback = (right, correct)
                answered = True

        score_slot.markdown(
            f'<p class="lede">Score: {st.session_state.score} out of {st.session_state.total}</p>',
            unsafe_allow_html=True,
        )

        if answered and st.session_state.feedback:
            right, correct = st.session_state.feedback
            if right:
                st.success(f"Correct. The answer is {format_result(correct)}.")
            else:
                st.error(f"Not quite. The answer is {format_result(correct)}.")
            st.markdown("**Steps:**")
            for step in working_steps(expression, quiz_values) or ["No arithmetic steps here."]:
                st.markdown(f"- `{step}`")

        st.button("Next equation", on_click=new_quiz)
