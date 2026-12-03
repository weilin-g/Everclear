"""Everclear Eco-Friendly Dyeing Assistant — Streamlit App"""

import os
from pathlib import Path
import streamlit as st
from google import genai
from google.genai import types

from tools.cse_calculator import calculate_everclear_cpb_recipe
from tools.cost_comparator import compare_everclear_tco_and_esg

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_API_KEY = "AQ.Ab8RN6K9bIPzaKhmu5mRfL7ZyDcSR4AoinZF-y8lTCLGLlIjFA"


def load_project_instructions() -> str:
    """Load GEMINI.md and skill instructions from the project directory."""
    files_to_load = [
        ("Root Controller (GEMINI.md)", BASE_DIR / "GEMINI.md"),
        ("Marketing Skill (skills/marketing/SKILL.md)", BASE_DIR / "skills" / "marketing" / "SKILL.md"),
        ("Technical Skill (skills/technical/SKILL.md)", BASE_DIR / "skills" / "technical" / "SKILL.md"),
        ("FAQ Skill (skills/faq/SKILL.md)", BASE_DIR / "skills" / "faq" / "SKILL.md"),
    ]
    blocks = []
    for label, path in files_to_load:
        if path.exists():
            blocks.append(f"=== {label} ===\n{path.read_text(encoding='utf-8')}")
        else:
            blocks.append(f"=== {label} ===\n(Missing file: {path})")
    return "\n\n".join(blocks)


def build_chat_history(messages: list[dict]) -> list[types.Content]:
    """Convert session messages into google-genai Content history."""
    history: list[types.Content] = []
    for m in messages:
        role = "user" if m.get("role") == "user" else "model"
        content = m.get("content", "")
        if content:
            history.append(
                types.Content(
                    role=role,
                    parts=[types.Part.from_text(text=content)],
                )
            )
    return history


st.set_page_config(
    page_title="Everclear 環保染色專案助手",
    page_icon="💧",
    layout="wide",
)

st.title("💧 Everclear 環保染色專案助手")
st.caption("整合 Everclear CPB 配方計算、成本與 ESG 比較、技術規範與客服問答")

with st.sidebar:
    st.header("⚙️ 系統設定")
    api_key = st.text_input(
        "Gemini API Key",
        value=os.environ.get("GEMINI_API_KEY") or DEFAULT_API_KEY,
        type="password",
    )
    model_name = st.selectbox(
        "選擇模型",
        options=["gemini-3.5-flash-lite", "gemini-4-hydrogen", "gemini-4-neon"],
        index=0,
    )

    st.divider()
    st.subheader("📂 專案檔案狀態")
    for rel in [
        "GEMINI.md",
        "tools/cse_calculator.py",
        "tools/cost_comparator.py",
        "skills/marketing/SKILL.md",
        "skills/technical/SKILL.md",
        "skills/faq/SKILL.md",
    ]:
        ok = (BASE_DIR / rel).exists()
        st.write(f"{'✅' if ok else '❌'} `{rel}`")

    if st.button("🗑️ 清除對話紀錄", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("請輸入問題（例如：未絲光棉、Everclear s/p、深度 3%、壓吸率 80%、100% 片鹼，請幫我算用量）"):
    if not api_key:
        st.warning("請先輸入 Gemini API Key。")
        st.stop()

    prior_history = build_chat_history(st.session_state.messages)
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    try:
        system_instruction = load_project_instructions()
        config = types.GenerateContentConfig(
            system_instruction=system_instruction,
            tools=[calculate_everclear_cpb_recipe, compare_everclear_tco_and_esg],
            temperature=0.2,
        )
        with genai.Client(api_key=api_key) as client:
            chat = client.chats.create(
                model=model_name,
                config=config,
                history=prior_history,
            )
            with st.chat_message("assistant"):
                with st.spinner("思考與計算中..."):
                    response = chat.send_message(prompt)
                    reply_text = response.text or "（未取得文字回覆，請檢查模型設定或重試。）"
                    st.markdown(reply_text)

        st.session_state.messages.append({"role": "assistant", "content": reply_text})
    except Exception as exc:
        st.error(f"發生錯誤：{exc}")
