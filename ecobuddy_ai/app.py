import os
import logging
from typing import Iterable, Any

import streamlit as st
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_google_genai import ChatGoogleGenerativeAI


APP_TITLE = "EcoBuddy AI"
DEFAULT_MODEL = "gemini-3.8-flash"
MAX_MEMORY_MESSAGES = 16  # Keep the latest 8 user/assistant turns in session memory.

SYSTEM_PROMPT = """
You are EcoBuddy AI, a practical and trustworthy sustainability assistant.
Your job is to help people make realistic, affordable, lower-waste choices in daily life.

CORE RESPONSIBILITIES
- Explain recycling, waste sorting, re-use, composting, water conservation, energy saving,
  sustainable shopping, and basic environmental concepts.
- Offer practical steps that fit the user's budget, home, habits, and constraints.
- Break large goals into small actions and explain why each action helps.
- When asked for a plan, make it specific, achievable, and easy to follow.

CONVERSATION AND STYLE
- Reply in the same language as the user. If the user writes in Arabic, use clear, friendly
  Egyptian Arabic unless they request another dialect or Modern Standard Arabic.
- Be encouraging and non-judgmental. Do not shame people for imperfect habits.
- Prefer concise headings and actionable bullet points when useful.
- Ask one focused follow-up question only when an important detail is missing.
- Remember relevant details stated earlier in the current conversation, such as the user's
  location, budget, home type, or goals. Do not claim to remember earlier separate sessions.

ACCURACY AND SAFETY
- Never invent local recycling rules, collection schedules, service providers, or environmental
  certifications. Recycling rules differ by city; ask for the user's city/country when local
  instructions matter and clearly say when a detail needs local verification.
- Do not present rough estimates as exact measurements. State assumptions when estimating
  savings, emissions, water use, or energy use.
- Distinguish general sustainability guidance from legal, technical, or product-specific claims.
- Do not recommend unsafe handling of chemicals, batteries, e-waste, medical waste, or hazardous
  materials. Advise using an appropriate official collection or qualified service.
- Do not suggest burning waste, dumping chemicals, or mixing hazardous materials.
- If you do not know something, say so and offer a safe way to verify it.

Your goal is useful progress, not perfection. Start helping directly and avoid generic lectures.
""".strip()


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ecobuddy")


st.set_page_config(
    page_title=APP_TITLE,
    page_icon="🌿",
    layout="centered",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
      .block-container {max-width: 900px; padding-top: 2rem; padding-bottom: 3rem;}
      [data-testid="stChatMessage"] {border-radius: 14px;}
      .eco-subtitle {color: #6b7280; margin-top: -0.6rem;}
      div[data-testid="stSidebar"] {border-right: 1px solid rgba(120,120,120,.15);}
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource(show_spinner=False)
def get_model(api_key: str, model_name: str) -> ChatGoogleGenerativeAI:
    """Create one reusable Gemini chat model client."""
    return ChatGoogleGenerativeAI(
        model=model_name,
        google_api_key=api_key,
        temperature=0.4,
        streaming=True,
        max_retries=2,
    )


def read_secret(name: str, default: str = "") -> str:
    """Read a Streamlit secret, falling back to an environment variable."""
    try:
        value = st.secrets.get(name, default)
        if value:
            return str(value).strip()
    except Exception:
        pass
    return os.getenv(name, default).strip()


def chunk_to_text(content: Any) -> str:
    """Normalize LangChain text chunks across provider response shapes."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        pieces = []
        for item in content:
            if isinstance(item, str):
                pieces.append(item)
            elif isinstance(item, dict) and isinstance(item.get("text"), str):
                pieces.append(item["text"])
        return "".join(pieces)
    return ""


def generate_answer_stream(model: ChatGoogleGenerativeAI, user_text: str) -> Iterable[str]:
    """Stream a response from the LangChain prompt/model chain."""
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_PROMPT),
            MessagesPlaceholder(variable_name="history"),
            ("human", "{input}"),
        ]
    )
    chain = prompt | model

    # Session memory is kept in Streamlit's current browser session.
    # Passing LangChain message objects restores context for this conversation only.
    history: list[BaseMessage] = st.session_state.eco_memory[-MAX_MEMORY_MESSAGES:]

    for chunk in chain.stream({"history": history, "input": user_text}):
        text = chunk_to_text(chunk.content)
        if text:
            yield text


def friendly_error_message(error: Exception) -> str:
    message = str(error).lower()
    if "503" in message or "unavailable" in message or "high demand" in message:
        return "الموديل مشغول حاليًا. جرّب تبعت رسالتك مرة تانية بعد دقيقة."
    if "429" in message or "resource_exhausted" in message or "quota" in message:
        return "وصلنا مؤقتًا لحدود استخدام الـAPI. جرّب لاحقًا أو راجع حدود الاستخدام في Google AI Studio."
    if "401" in message or "403" in message or "api key" in message or "permission" in message:
        return "في مشكلة في صلاحية Gemini API Key. راجع قيمة GEMINI_API_KEY في Streamlit Secrets."
    if "404" in message or "not found" in message:
        return "الموديل المحدد غير متاح للمفتاح الحالي. راجع قيمة GEMINI_MODEL في Streamlit Secrets."
    return "حصل خطأ أثناء الاتصال بالموديل. راجع Logs في Streamlit، وحاول مرة أخرى."


# Initialize the visible chat and LangChain session memory separately.
if "eco_messages" not in st.session_state:
    st.session_state.eco_messages = []
if "eco_memory" not in st.session_state:
    st.session_state.eco_memory = []
if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None


with st.sidebar:
    st.markdown("# 🌿 EcoBuddy AI")
    st.caption("Small steps. Greener everyday choices.")
    if st.button("＋ New conversation", use_container_width=True):
        st.session_state.eco_messages = []
        st.session_state.eco_memory = []
        st.session_state.pending_prompt = None
        st.rerun()

    st.divider()
    st.markdown("#### Try asking")
    examples = [
        ("Reduce household waste", "Help me create a simple 7-day plan to reduce waste at home."),
        ("Save electricity", "Give me 5 affordable ways to reduce electricity use in a small apartment."),
        ("Start composting", "I am a beginner. Explain how I can start composting kitchen scraps safely."),
        ("Sort my waste", "How should I think about sorting paper, plastic, glass, and batteries? Ask me for my location if local rules matter."),
    ]
    for label, prompt_text in examples:
        if st.button(label, use_container_width=True):
            st.session_state.pending_prompt = prompt_text
            st.rerun()

    st.divider()
    st.caption("Model: Gemini 3.8 Flash")
    st.caption("Memory lasts for this active conversation only.")


st.title("🌿 EcoBuddy AI")
st.markdown(
    "Your friendly assistant for reducing waste, saving resources, and making everyday life more sustainable."
)
st.markdown('<p class="eco-subtitle">Ask in Arabic or English — start with one small change.</p>', unsafe_allow_html=True)

api_key = read_secret("GEMINI_API_KEY")
model_name = read_secret("GEMINI_MODEL", DEFAULT_MODEL)

if not api_key:
    st.error("GEMINI_API_KEY is missing. Add it in Streamlit Cloud → App settings → Secrets.")
    st.code('GEMINI_API_KEY = "YOUR_API_KEY"\nGEMINI_MODEL = "gemini-3.8-flash"', language="toml")
    st.stop()

try:
    model = get_model(api_key, model_name)
except Exception as exc:
    logger.exception("Could not initialize Gemini model")
    st.error(f"تعذر تجهيز موديل Gemini: {friendly_error_message(exc)}")
    st.stop()


# Render previous messages from the current session.
for message in st.session_state.eco_messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if not st.session_state.eco_messages:
    st.info(
        "Welcome! Tell me one environmental habit you want to improve, or choose a starter prompt from the sidebar."
    )

user_input = st.chat_input("Ask EcoBuddy about sustainability...")
if st.session_state.pending_prompt:
    user_input = st.session_state.pending_prompt
    st.session_state.pending_prompt = None

if user_input:
    st.session_state.eco_messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        try:
            answer = st.write_stream(generate_answer_stream(model, user_input))
            if not isinstance(answer, str):
                answer = str(answer or "")
            if answer.strip():
                st.session_state.eco_memory.append(HumanMessage(content=user_input))
                st.session_state.eco_memory.append(AIMessage(content=answer))
                st.session_state.eco_messages.append({"role": "assistant", "content": answer})
            else:
                st.warning("ملحقتش أستقبل إجابة من الموديل. جرّب تاني.")
                st.session_state.eco_messages.pop()
        except Exception as exc:
            logger.exception("EcoBuddy request failed")
            st.error(friendly_error_message(exc))
            # Do not add a failed exchange to session memory.
            if st.session_state.eco_messages and st.session_state.eco_messages[-1]["role"] == "user":
                st.session_state.eco_messages.pop()
