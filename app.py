import streamlit as st
import streamlit_execute as se
from google import genai

# ---------- Page Config ----------
st.set_page_config(page_title="Python 2-Day Crash", layout="wide")

# ---------- Topic Data (AI/ML Survival Oriented) ----------
TOPICS = {
    "1. Variables & Data Types": {
        "video": "https://www.youtube.com/watch?v=khKv-8q7YmY",
        "starter": "# Try: create variables of int, float, str, bool\nage = 21\nname = \"AI Student\"\nprint(age, name)\n",
        "key_point": "AI code mainly uses int, float, str, list, dict. Decorators and classes can wait."
    },
    "2. Lists & Dicts (Most Important)": {
        "video": "https://www.youtube.com/watch?v=W8KRzm-HUcc",
        "starter": "# List = ordered data, Dict = key-value pairs\nscores = [85, 92, 78]\nstudent = {\"name\": \"Tejas\", \"score\": 92}\nprint(scores[1])  # 92\nprint(student[\"name\"])\n",
        "key_point": "Data preprocessing and model input/output in ML all rely on these two."
    },
    "3. Control Flow (if / for)": {
        "video": "https://www.youtube.com/watch?v=ZbS8j7Xo-2E",
        "starter": "# for loop + if\nfor score in [85, 92, 78]:\n    if score >= 90:\n        print(score, \"Excellent\")\n    else:\n        print(score, \"Good\")\n",
        "key_point": "Reading model training loops, data traversal: all rely on for + if."
    },
    "4. Functions (def)": {
        "video": "https://www.youtube.com/watch?v=9Os0o3wzS_I",
        "starter": "def accuracy(correct, total):\n    return correct / total\n\nprint(accuracy(85, 100))  # 0.85\n",
        "key_point": "Any ML code is a pile of functions. Know how to read parameters and return."
    },
    "5. Import & Library Basics": {
        "video": "https://www.youtube.com/watch?v=CqvZ3vGoGs0",
        "starter": "# Know what these imports mean\nimport numpy as np\nimport pandas as pd\n\narr = np.array([1, 2, 3])\ndf = pd.DataFrame({\"a\": [1, 2], \"b\": [3, 4]})\nprint(arr, df)\n",
        "key_point": "You don't need to master numpy/pandas now. First know: import xxx as yy means giving the library an alias."
    }
}

# ---------- Sidebar: Topic Selection ----------
st.sidebar.title("🐍 Python 2-Day Crash")
st.sidebar.caption("For AI/ML students, syntax only")
selected = st.sidebar.radio("Select Topic", list(TOPICS.keys()))

lesson_column, chat_column = st.columns([2, 1], gap="large")

with lesson_column:
    # ---------- Main Area ----------
    topic = TOPICS[selected]
    st.header(selected)
    st.info(f"💡 **Key Point**: {topic['key_point']}")

    with st.expander("📺 Related Video (watch at 1.5x speed)", expanded=False):
        st.video(topic["video"])

    st.divider()
    st.subheader("⌨️ Practice Terminal")

    if "editor_content" not in st.session_state:
        st.session_state.editor_content = topic["starter"]

    if st.session_state.get("last_topic") != selected:
        st.session_state.editor_content = topic["starter"]
        st.session_state.last_topic = selected

    if "execution_id" not in st.session_state:
        st.session_state.execution_id = 0
    if "pending_execution" not in st.session_state:
        st.session_state.pending_execution = None
    if "execution_result" not in st.session_state:
        st.session_state.execution_result = None

    with st.form("practice_form"):
        st.text_area(
            "Python code",
            key="editor_content",
            height=280,
            help="Write your Python code here, then click Run."
        )
        run_code = st.form_submit_button("Run", type="primary")

    if run_code:
        st.session_state.execution_id += 1
        st.session_state.pending_execution = st.session_state.editor_content
        st.session_state.execution_result = None

    se.init()
    se.connect()

    if st.session_state.pending_execution is not None:
        result = se.run(
            st.session_state.pending_execution,
            key=f"practice-run-{st.session_state.execution_id}"
        )
        if result.get("status") in {"success", "error"}:
            st.session_state.execution_result = result
            st.session_state.pending_execution = None

    st.subheader("Output")
    with st.container(height=180, border=True):
        if st.session_state.pending_execution is not None:
            st.info("Running code in the browser...")
        elif st.session_state.execution_result is None:
            st.caption("Run your code to see output here.")
        else:
            result = st.session_state.execution_result
            stdout = result.get("stdout", "")
            value = result.get("value")
            if stdout:
                st.code(stdout, language="text")
            if result.get("status") == "error":
                st.error("Your code raised an error.")
                st.code(str(value), language="text")
            elif value is not None and value != "":
                st.markdown("**Returned value**")
                st.code(str(value), language="text")
            elif not stdout:
                st.caption("No output. Use print(...) to display a result.")

    st.divider()

# ---------- Chatbot ----------
if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = [
        {"role": "assistant", "content": "Hi! Ask me a Python question."}
    ]

with chat_column:
    st.subheader("💬 Doubt Clearing")

    with st.container(height=400, border=True):
        for message in st.session_state.chat_messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

    user_text = st.chat_input("Ask a question")
    if user_text:
        st.session_state.chat_messages.append({"role": "user", "content": user_text})

        try:
            api_key = st.secrets.get("GEMINI_API_KEY", "")
            if not api_key:
                reply = "API key not configured. Add GEMINI_API_KEY to Streamlit secrets."
            else:
                client = genai.Client(api_key=api_key)
                history = "\n".join(
                    f"{message['role']}: {message['content']}"
                    for message in st.session_state.chat_messages[-6:]
                )
                prompt = (
                    "You are a Python teaching assistant. Answer in concise English, "
                    "max 3 sentences, direct solution. Conversation history:\n"
                    f"{history}\n\nStudent question: {user_text}"
                )
                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt
                )
                reply = response.text or "I couldn't generate a response. Please try again."
        except Exception as error:
            reply = f"Request failed: {str(error)[:100]}"

        st.session_state.chat_messages.append({"role": "assistant", "content": reply})
        st.rerun()