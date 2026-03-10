import streamlit as st
import requests
import json
from datetime import datetime

# ── Config ────────────────────────────────────────────────────────────────────
API_URL       = "http://localhost:8000"
RESTAURANT_ID = "rest_123"

# ── Page setup ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="FoodieBot 🍽️",
    page_icon="🍽️",
    layout="wide",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Chat bubbles */
    .user-bubble {
        background: #0A5F7D;
        color: white;
        padding: 10px 16px;
        border-radius: 18px 18px 4px 18px;
        margin: 4px 0;
        max-width: 75%;
        margin-left: auto;
        word-wrap: break-word;
    }
    .bot-bubble {
        background: #f0f2f6;
        color: #1a1a1a;
        padding: 10px 16px;
        border-radius: 18px 18px 18px 4px;
        margin: 4px 0;
        max-width: 75%;
        word-wrap: break-word;
    }
    .bubble-row-user {
        display: flex;
        justify-content: flex-end;
        margin: 6px 0;
    }
    .bubble-row-bot {
        display: flex;
        justify-content: flex-start;
        margin: 6px 0;
    }
    /* Item cards */
    .item-card {
        background: white;
        border: 1px solid #e0e0e0;
        border-radius: 10px;
        padding: 10px 14px;
        margin: 4px 0;
        border-left: 4px solid #0A5F7D;
    }
    .item-name  { font-weight: 700; color: #0A5F7D; font-size: 15px; }
    .item-price { color: #2ecc71; font-weight: 600; }
    .item-meta  { color: #888; font-size: 12px; margin-top: 2px; }
    /* Debug badge */
    .badge {
        display: inline-block;
        background: #eef2ff;
        color: #4472C4;
        border-radius: 12px;
        padding: 2px 10px;
        font-size: 11px;
        margin: 2px;
    }
    /* Divider */
    .chat-divider { border: none; border-top: 1px solid #eee; margin: 8px 0; }
</style>
""", unsafe_allow_html=True)

# ── Session state init ────────────────────────────────────────────────────────
if "messages"   not in st.session_state:
    st.session_state.messages    = []   # [{role, content, meta}]
if "session_id" not in st.session_state:
    st.session_state.session_id  = None
if "api_ok"     not in st.session_state:
    st.session_state.api_ok      = False

# ── Helper: call FastAPI ──────────────────────────────────────────────────────
def call_api(message: str) -> dict | None:
    try:
        resp = requests.post(
            f"{API_URL}/chat",
            json={
                "message":       message,
                "restaurant_id": RESTAURANT_ID,
                "session_id":    st.session_state.session_id,
            },
            timeout=60,
        )
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.ConnectionError:
        st.error("❌ Cannot connect to API. Is FastAPI running? (`python main.py`)")
        return None
    except Exception as e:
        st.error(f"❌ API error: {e}")
        return None

def check_api_health() -> bool:
    try:
        r = requests.get(f"{API_URL}/health", timeout=3)
        return r.status_code == 200
    except:
        return False

# ── Layout ────────────────────────────────────────────────────────────────────
col_chat, col_info = st.columns([3, 1])

# ════════════════════════════════════════════════════════════════════════════════
# LEFT — CHAT PANEL
# ════════════════════════════════════════════════════════════════════════════════
with col_chat:
    st.title("🍽️ FoodieBot")
    st.caption("Your AI-powered restaurant assistant")

    # API status bar
    api_status = check_api_health()
    if api_status:
        st.success("🟢 API connected", icon="✅")
    else:
        st.error("🔴 API offline — start FastAPI first: `python main.py`")

    st.divider()

    # ── Chat history ─────────────────────────────────────────────────────────
    chat_container = st.container(height=480)
    with chat_container:
        if not st.session_state.messages:
            st.markdown("""
            <div class='bubble-row-bot'>
                <div class='bot-bubble'>
                    👋 Hi! I'm FoodieBot. Tell me what you're craving and
                    I'll find the perfect dish for you!<br><br>
                    Try: <i>"I want something spicy"</i> or
                    <i>"Show me vegan options"</i>
                </div>
            </div>
            """, unsafe_allow_html=True)

        for msg in st.session_state.messages:
            if msg["role"] == "user":
                st.markdown(f"""
                <div class='bubble-row-user'>
                    <div class='user-bubble'>{msg['content']}</div>
                </div>""", unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class='bubble-row-bot'>
                    <div class='bot-bubble'>{msg['content']}</div>
                </div>""", unsafe_allow_html=True)

                # Show recommended item cards inline
                if msg.get("items"):
                    for item in msg["items"]:
                        st.markdown(f"""
                        <div class='item-card'>
                            <div class='item-name'>{item['name']}</div>
                            <div class='item-price'>₹{item['price']}</div>
                        </div>""", unsafe_allow_html=True)

    # ── Input bar ─────────────────────────────────────────────────────────────
    st.divider()
    with st.form(key="chat_form", clear_on_submit=True):
        col_input, col_btn = st.columns([5, 1])
        with col_input:
            user_input = st.text_input(
                label="message",
                placeholder="Type your order or question...",
                label_visibility="collapsed",
            )
        with col_btn:
            submitted = st.form_submit_button("Send 🚀", use_container_width=True)

    # ── Quick suggestion buttons ──────────────────────────────────────────────
    st.markdown("**Quick suggestions:**")
    suggestions = [
        "🌶️ Spicy options",
        "🥗 Vegan dishes",
        "🍚 Biryani",
        "💰 Under ₹100",
        "🌿 Jain food",
        "🍮 Desserts",
    ]
    cols = st.columns(len(suggestions))
    for col, sug in zip(cols, suggestions):
        with col:
            if st.button(sug, use_container_width=True):
                user_input = sug.split(" ", 1)[1]   # strip emoji
                submitted  = True

    # ── Process submission ────────────────────────────────────────────────────
    if submitted and user_input and user_input.strip():
        # Add user message
        st.session_state.messages.append({
            "role":    "user",
            "content": user_input.strip(),
        })

        # Call API
        with st.spinner("🤔 Thinking..."):
            result = call_api(user_input.strip())

        if result:
            # Save session_id for multi-turn
            st.session_state.session_id = result["session_id"]

            # Add bot message with metadata
            st.session_state.messages.append({
                "role":    "assistant",
                "content": result["response_text"],
                "items":   result.get("recommended_items", []),
                "meta":    {
                    "intent":     result["intent"],
                    "entities":   result["entities"],
                    "confidence": result["confidence"],
                },
            })

        st.rerun()

# ════════════════════════════════════════════════════════════════════════════════
# RIGHT — INFO PANEL
# ════════════════════════════════════════════════════════════════════════════════
with col_info:
    st.markdown("### 📊 Session Info")

    # Session ID
    if st.session_state.session_id:
        st.markdown(f"**Session:**")
        st.code(st.session_state.session_id[:18] + "...", language=None)
    else:
        st.info("No active session yet")

    # Turn count
    turns = len([m for m in st.session_state.messages if m["role"] == "user"])
    st.metric("Turns", turns)

    st.divider()

    # Last turn debug info
    st.markdown("### 🔍 Last Turn Debug")
    bot_msgs = [m for m in st.session_state.messages if m["role"] == "assistant"]
    if bot_msgs:
        last = bot_msgs[-1]
        meta = last.get("meta", {})

        st.markdown("**Intent:**")
        st.markdown(f"<span class='badge'>{meta.get('intent','—')}</span> "
                    f"<span class='badge'>{meta.get('confidence', 0):.0%}</span>",
                    unsafe_allow_html=True)

        st.markdown("**Entities:**")
        entities = meta.get("entities", [])
        if entities:
            for e in entities:
                st.markdown(
                    f"<span class='badge'>{e['label']}: {e['text']}</span>",
                    unsafe_allow_html=True
                )
        else:
            st.caption("none detected")

        st.markdown("**Recommended:**")
        items = last.get("items", [])
        if items:
            for item in items:
                st.markdown(f"• {item['name']} ₹{item['price']}")
        else:
            st.caption("none")
    else:
        st.caption("Send a message to see debug info")

    st.divider()

    # Clear chat button
    st.markdown("### ⚙️ Controls")
    if st.button("🗑️ Clear Chat", use_container_width=True):
        if st.session_state.session_id:
            try:
                requests.delete(
                    f"{API_URL}/session/{st.session_state.session_id}",
                    timeout=3
                )
            except:
                pass
        st.session_state.messages   = []
        st.session_state.session_id = None
        st.rerun()

    if st.button("🔄 New Session", use_container_width=True):
        st.session_state.session_id = None
        st.rerun()