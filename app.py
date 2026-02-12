import streamlit as st
import requests
import uuid

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="MedAI",
    page_icon="🩺",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# --- INITIALIZE SESSION STATE FIRST ---
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- DETERMINE UI STATE ---
# If we have messages, we are in "Chat Mode", otherwise "Hero Mode"
chat_active = len(st.session_state.messages) > 0

# --- GLOBAL CONSTANT CSS (Always Active) ---
st.markdown("""
<style>
    /* 1. RESET & HIDE STANDARD ELEMENTS */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* 2. BACKGROUND IMAGE */
    .stApp {
        background-image: url("https://images.unsplash.com/photo-1532938911079-1b06ac7ceec7?q=80&w=2832&auto=format&fit=crop");
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
        background-attachment: fixed;
    }
    .stApp::before {
        content: "";
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: rgba(15, 30, 45, 0.4); 
        backdrop-filter: blur(4px);
        z-index: -1;
    }

    /* 3. TITLE BUBBLE */
    .title-card {
        background-color: rgba(255, 255, 255, 0.95);
        padding: 30px;
        border-radius: 20px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        text-align: center;
        margin: 20px auto;
        max-width: 400px;
        border: 1px solid #e0f2f1;
    }
    .main-title {
        color: #00695c;
        font-family: 'Helvetica Neue', sans-serif;
        font-weight: 800;
        margin: 0;
        font-size: 2.5rem;
    }
    .slogan {
        color: #546e7a;
        font-style: italic;
        margin-top: 5px;
        font-size: 1rem;
    }

    /* 4. FOOTER PANEL */
    .footer-panel {
        position: fixed;
        bottom: 0;
        left: 0;
        width: 100%;
        background-color: rgba(255, 255, 255, 0.95);
        padding: 15px 0;
        text-align: center;
        box-shadow: 0 -5px 20px rgba(0,0,0,0.1);
        z-index: 998; /* Below the chat input */
        border-top: 1px solid #e0f2f1;
    }
    .footer-text {
        color: #455a64;
        font-size: 1rem;
        font-weight: 500;
        margin: 0;
    }
    
    /* 5. INPUT BOX STYLING (The pill shape itself) */
    .stChatInputContainer > div {
        background-color: white !important;
        border-radius: 50px !important;
        box-shadow: 0 15px 40px rgba(0,0,0,0.3) !important;
        border: 2px solid #b2ebf2 !important;
        padding: 5px 10px;
    }

    /* 6. MESSAGE BUBBLES */
    [data-testid="stChatMessage"] {
        background-color: rgba(255,255,255,0.95);
        border-radius: 15px;
        box-shadow: 0 2px 5px rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)


# --- DYNAMIC CSS (Based on State) ---

if not chat_active:
    # === HERO MODE CSS (Centered Input) ===
    st.markdown("""
    <style>
        /* Center the input dead-center */
        .stChatInput {
            position: fixed !important;
            top: 50% !important;
            left: 50% !important;
            transform: translate(-50%, -50%) !important;
            width: 100% !important;
            max-width: 600px !important;
            z-index: 999;
        }
        
        /* Add huge padding to bottom of page so title doesn't overlap centered input */
        .block-container {
            padding-top: 2rem;
            padding-bottom: 50vh; 
            max-width: 700px;
        }
    </style>
    """, unsafe_allow_html=True)

else:
    # === CHAT MODE CSS (Bottom Input) ===
    st.markdown("""
    <style>
        /* Dock input to bottom, sitting just above the footer */
        .stChatInput {
            position: fixed !important;
            bottom: 70px !important; /* Clears the footer height */
            left: 50% !important;
            transform: translateX(-50%) !important; /* Keep horizontal center */
            width: 100% !important;
            max-width: 700px !important;
            z-index: 999;
        }
        
        /* Normal padding for scrolling chat */
        .block-container {
            padding-top: 2rem;
            padding-bottom: 150px; /* Space for input + footer */
            max-width: 700px;
        }
    </style>
    """, unsafe_allow_html=True)


# --- BACKEND CONNECTION ---
BASE_URL = "https://aws-us-east-2.langflow.datastax.com/lf/6faffe06-1e14-4db8-beb6-61b602899679/api/v1/run/b6d8782c-ddf5-496b-9c6b-72b013d7d3a6"
try:
    APPLICATION_TOKEN = st.secrets["LANGFLOW_TOKEN"]
except FileNotFoundError:
    # Fallback if running locally without secrets file manually set up
    APPLICATION_TOKEN = "Enter_Token_Here_If_Not_Using_Secrets"
ORG_ID = "a6878140-69a4-45c4-addc-34e71b5534bf"

def run_flow(message):
    headers = {
        "Authorization": f"Bearer {APPLICATION_TOKEN}",
        "Content-Type": "application/json",
        "X-DataStax-Current-Org": ORG_ID
    }
    payload = {
        "input_value": message,
        "output_type": "chat",
        "input_type": "chat",
        "session_id": str(uuid.uuid4())
    }
    try:
        response = requests.post(BASE_URL, json=payload, headers=headers)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return {"error": str(e)}


# --- UI LAYOUT ---

# 1. Title Bubble
st.markdown("""
<div class="title-card">
    <h1 class="main-title">MedAI</h1>
    <p class="slogan">Your Personal Health Assistant</p>
</div>
""", unsafe_allow_html=True)

# 2. Chat History (Scrollable)
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 3. Chat Input
# Note: Streamlit re-runs the whole script when you hit enter.
# This updates 'chat_active' to True, which switches the CSS automatically.
if prompt := st.chat_input("Describe your symptoms..."):
    
    # Add User Message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Add Bot Response
    with st.chat_message("assistant"):
        with st.spinner("Analyzing..."):
            response_data = run_flow(prompt)
            try:
                bot_text = response_data["outputs"][0]["outputs"][0]["results"]["message"]["text"]
            except (KeyError, TypeError):
                bot_text = "Connection error. Please try again."
            st.markdown(bot_text)
            
    st.session_state.messages.append({"role": "assistant", "content": bot_text})
    
    # Rerun to apply the new "Chat Mode" CSS immediately
    st.rerun()

# 4. Footer Panel
st.markdown("""
<div class="footer-panel">
    <p class="footer-text">Chronic Disease Predicting Assistant</p>
</div>
""", unsafe_allow_html=True)
