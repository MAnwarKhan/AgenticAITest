import ast
import operator
import re
from datetime import datetime

import streamlit as st


st.set_page_config(
    page_title="Simple Agentic AI Assistant",
    page_icon="🤖",
    layout="centered",
)


# -----------------------------
# Safe calculator tool
# -----------------------------
ALLOWED_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def safe_calculate(expression: str) -> float:
    """Evaluate a basic arithmetic expression without using eval()."""

    def evaluate(node):
        if isinstance(node, ast.Expression):
            return evaluate(node.body)

        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value

        if isinstance(node, ast.BinOp) and type(node.op) in ALLOWED_OPERATORS:
            return ALLOWED_OPERATORS[type(node.op)](
                evaluate(node.left),
                evaluate(node.right),
            )

        if isinstance(node, ast.UnaryOp) and type(node.op) in ALLOWED_OPERATORS:
            return ALLOWED_OPERATORS[type(node.op)](evaluate(node.operand))

        raise ValueError("Only basic arithmetic is supported.")

    parsed = ast.parse(expression, mode="eval")
    return evaluate(parsed)


# -----------------------------
# Agent tools
# -----------------------------
def calculator_tool(user_request: str) -> str:
    expression = user_request.lower()
    for word in [
        "calculate",
        "compute",
        "what is",
        "please",
        "answer",
        "?",
    ]:
        expression = expression.replace(word, "")

    expression = expression.strip()

    if not re.fullmatch(r"[0-9+\-*/().%\s]+", expression):
        return (
            "I found a calculation request, but this demonstration only supports "
            "numbers and the operators +, -, *, /, %, and parentheses."
        )

    try:
        result = safe_calculate(expression)
        return f"The calculated result is **{result:g}**."
    except (SyntaxError, ValueError, ZeroDivisionError) as error:
        return f"I could not complete the calculation: {error}"


def planning_tool(user_request: str) -> str:
    cleaned = re.sub(
        r"(?i)\b(create|make|prepare|give me|develop|a|an|the)\b",
        "",
        user_request,
    )
    topic = " ".join(cleaned.split()).strip(" .?!") or "your goal"

    return f"""
### Action plan for: {topic}

1. **Define the outcome** — Write one clear sentence describing the desired result.
2. **Identify requirements** — List the people, information, tools, and approvals needed.
3. **Create the first version** — Build the smallest useful version within one day.
4. **Test it** — Ask at least two people to use it and record their feedback.
5. **Improve it** — Fix the most important issue first.
6. **Share the result** — Publish or present the improved version.
"""


def summary_tool(user_request: str) -> str:
    text = re.sub(
        r"(?i)^\s*(summarize|summary of|shorten|condense)\s*:?\s*",
        "",
        user_request,
    ).strip()

    if len(text.split()) < 8:
        return (
            "Please paste a longer paragraph after the word **Summarize:** "
            "so I have enough text to work with."
        )

    sentences = re.split(r"(?<=[.!?])\s+", text)
    summary = " ".join(sentences[:2])

    if len(summary) > 450:
        summary = summary[:447].rsplit(" ", 1)[0] + "..."

    return f"### Short summary\n\n{summary}"


def time_tool() -> str:
    now = datetime.now().strftime("%A, %B %d, %Y at %I:%M %p")
    return f"The application server time is **{now}**."


def help_tool() -> str:
    return """
### What this demonstration agent can do

Try one of these:

- `Calculate 1250 * 18`
- `Create a plan to organize an AI webinar`
- `Summarize: [paste a paragraph here]`
- `What time is it?`

The agent examines your request, selects an appropriate tool, runs that tool,
and reports what it did.
"""


# -----------------------------
# Agent decision logic
# -----------------------------
def select_tool(user_request: str) -> tuple[str, str]:
    """Select the best tool and explain why it was selected."""
    request = user_request.lower().strip()

    if any(word in request for word in ["calculate", "compute"]) or re.fullmatch(
        r"[0-9+\-*/().%\s]+", request
    ):
        return "Calculator", "The request contains arithmetic or asks for a calculation."

    if request.startswith(("summarize", "summary of", "shorten", "condense")):
        return "Summarizer", "The request asks to shorten or summarize text."

    if any(
        phrase in request
        for phrase in [
            "create a plan",
            "make a plan",
            "action plan",
            "prepare a plan",
            "steps to",
            "how should i",
        ]
    ):
        return "Planner", "The request asks for a plan or a sequence of actions."

    if "time" in request or "date" in request:
        return "Clock", "The request asks for the current date or time."

    return "Help", "No specialized tool clearly matched the request."


def run_agent(user_request: str) -> dict:
    tool_name, reason = select_tool(user_request)

    if tool_name == "Calculator":
        answer = calculator_tool(user_request)
    elif tool_name == "Summarizer":
        answer = summary_tool(user_request)
    elif tool_name == "Planner":
        answer = planning_tool(user_request)
    elif tool_name == "Clock":
        answer = time_tool()
    else:
        answer = help_tool()

    return {
        "request": user_request,
        "tool": tool_name,
        "reason": reason,
        "answer": answer,
    }


# -----------------------------
# Streamlit interface
# -----------------------------
st.title("🤖 Simple Agentic AI Assistant")
st.caption(
    "A free, no-API demonstration of an agent selecting and using tools."
)

with st.expander("How this is agentic"):
    st.write(
        """
        The application follows a basic agent loop:

        **Receive a goal → decide which tool to use → run the tool → return the result**

        It demonstrates agent behavior without requiring a paid LLM API.
        The decision rules can later be replaced by an LLM.
        """
    )

if "history" not in st.session_state:
    st.session_state.history = []

example = st.selectbox(
    "Choose an example or type your own request below",
    [
        "",
        "Calculate 1250 * 18",
        "Create a plan to organize an AI webinar",
        (
            "Summarize: Agentic AI systems can examine a goal, decide what action "
            "to take, select an appropriate tool, evaluate the result, and continue "
            "until the task is completed. This differs from a basic chatbot that "
            "only produces a response."
        ),
        "What time is it?",
    ],
)

user_request = st.text_area(
    "Your request",
    value=example,
    height=130,
    placeholder="Example: Create a plan to launch a student AI hackathon",
)

col1, col2 = st.columns(2)

with col1:
    run_clicked = st.button(
        "Run Agent",
        type="primary",
        use_container_width=True,
    )

with col2:
    clear_clicked = st.button(
        "Clear History",
        use_container_width=True,
    )

if clear_clicked:
    st.session_state.history = []
    st.rerun()

if run_clicked:
    if not user_request.strip():
        st.warning("Please enter a request.")
    else:
        result = run_agent(user_request)
        st.session_state.history.insert(0, result)

        st.success(f"Selected tool: {result['tool']}")
        st.info(f"Reason: {result['reason']}")
        st.markdown(result["answer"])

if st.session_state.history:
    st.divider()
    st.subheader("Agent activity history")

    for index, item in enumerate(st.session_state.history, start=1):
        with st.expander(f"{index}. {item['tool']} — {item['request'][:60]}"):
            st.write(f"**Request:** {item['request']}")
            st.write(f"**Tool selected:** {item['tool']}")
            st.write(f"**Reason:** {item['reason']}")
            st.markdown(item["answer"])

st.divider()
st.caption(
    "Educational prototype: no API key, paid service, local installation, "
    "or powerful computer is required after deployment."
)
