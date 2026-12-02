import streamlit as st
from code_editor import code_editor
import streamlit_execute as se
from streamlit_bubble_chat import bubble_chat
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
        "starter": "# List = ordered data, Dict = key-value pairs\nscores = [85, 92, 78]\nstudent = {\"name\": \"Ali\", \"score\": 92}\nprint(scores[1])  # 92\nprint(student[\"name\"])\n",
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

# ---------- Main Area ----------
topic = TOPICS[selected]
st.header(selected)
st.info(f"💡 **Key Point**: {topic['key_point']}")

# Video Area
with st.expander("📺 Related Video (watch at 1.5x speed)", expanded=False):
    st.video(topic["video"])

st.divider()

# ---------- Code Editor + Execution ----------
st.subheader("⌨️ Practice Terminal")

# Initialize editor session state
if "editor_content" not in st.session_state:
    st.session_state.editor_content = topic["starter"]

# If topic switched, reset starter code
if st.session_state.get("last_topic") != selected:
    st.session_state.editor_content = topic["starter"]
    st.session_state.last_topic = selected

# Code editor component
response = code_editor(
    st.session_state.editor_content,
    lang="python",
    height=[12, 20],
    allow_reset=True,
    response_mode="debounce",
    buttons=[{
        "name": "Run",
        "feather": "Play",
        "primary": True,
        "hasText": True,
        "showWithIcon": True,
        "commands": ["submit"],
        "style": {"bottom": "0.44rem", "right": "0.4rem"}
    }],
    key="editor"
)

# Update session state when user edits
if response["text"]:
    st.session_state.editor_content = response["text"]

# Execute when Run button is clicked
if response["type"] == "submit":
    st.subheader("Output")
    with st.spinner("Executing..."):
        try:
            result = se.init(st.session_state.editor_content)
            st.code(result, language="text")
        except Exception as e:
            st.error(f"Execution error: {e}")

st.divider()

# ---------- Floating Chatbot (Gemini) ----------
# Initialize chat history
if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = [
        {"role": "assistant", "content": "Hi. Ask me Python questions. Keep it brief. No long essays."}
    ]

def handle_chat():
    user_text = st.session_state.doubt_chat.new_message
    if not user_text:
        return

    st.session_state.chat_messages.append({"role": "user", "content": user_text})

    # Call Gemini
    try:
        api_key = st.secrets.get("GEMINI_API_KEY", "")
        if not api_key:
            reply = "API Key not configured. Add GEMINI_API_KEY in secrets."
        else:
            client = genai.Client(api_key=api_key)
            # Build conversation history
            history = "\n".join([
                f"{m['role']}: {m['content']}"
                for m in st.session_state.chat_messages[-6:]  # Only last 3 rounds
            ])
            prompt = f"You are a Python teaching assistant. Answer in concise English, max 3 sentences, direct solution. Conversation history:\n{history}\n\nStudent question: {user_text}"
            resp = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt
            )
            reply = resp.text
    except Exception as e:
        reply = f"Request failed: {str(e)[:100]}"

    st.session_state.chat_messages.append({"role": "assistant", "content": reply})

# Mount floating chat
bubble_chat(
    messages=st.session_state.chat_messages,
    key="doubt_chat",
    window_title="Doubt Clarification",
    on_message=handle_chat,
)