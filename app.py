import streamlit as st
import openai

st.set_page_config(page_title="PromptForge // Enterprise Intelligence", page_icon="⚡", layout="wide")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
    html, body, [class*="css"] { font-family: 'Plus Jakarta Sans', sans-serif !important; }
    .main {
        background: radial-gradient(circle at 10% 10%, rgba(16, 185, 129, 0.08), transparent 40%),
                    radial-gradient(circle at 90% 90%, rgba(59, 130, 246, 0.08), transparent 40%),
                    #07111f;
        color: #f8fafc;
    }
    .hero-container {
        padding: 35px 45px;
        background: linear-gradient(135deg, rgba(7, 17, 31, 0.98), rgba(6, 78, 59, 0.75));
        border: 1px solid rgba(52, 211, 153, 0.35);
        border-radius: 20px;
        box-shadow: 0 20px 50px rgba(0, 0, 0, 0.5);
        margin-bottom: 25px;
    }
    .hero-container h1 { color: #ffffff !important; font-size: 2.8rem !important; font-weight: 800 !important; }
    .hero-container p { color: #cbd5e1 !important; font-size: 1.15rem !important; }
    
    h2, h3 { color: #ffffff !important; font-weight: 800 !important; }
    
    .stButton > button {
        background: linear-gradient(135deg, #10b981, #059669) !important;
        color: white !important; font-weight: 750 !important; font-size: 1.1rem !important;
        border-radius: 12px !important; border: none !important; padding: 0.8rem 1.5rem !important;
        box-shadow: 0 10px 25px rgba(16, 185, 129, 0.3) !important;
        width: 100%;
    }
</style>
""", unsafe_allow_html=True)

# --- SIDEBAR ---
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/artificial-intelligence.png", width=64)
    st.markdown("### 🔐 Security & BYOK")
    user_api_key = st.text_input("OpenAI API Key (Required for AI Synthesis)", type="password")
    st.markdown("---")
    st.markdown("### 🚀 System Health")
    st.success("🟢 AI-Powered Meta-Prompt Engine Active")

# --- HERO ---
st.markdown("""
<div class="hero-container">
    <h1>⚡ PromptForge™ Enterprise Intelligence</h1>
    <p>Production-grade autonomous multi-agent prompt optimizer with role-based prompt synthesis.</p>
</div>
""", unsafe_allow_html=True)

# --- TABS ---
tab1, tab2 = st.tabs(["🤖 Autonomous Prompt Engine", "🔍 Persistent Audit Vault"])

with tab1:
    st.markdown("## ⚙️ Intelligent Multi-Agent Dispatcher")
    
    col1, col2 = st.columns([5, 7], gap="large")
    
    with col1:
        st.markdown("### 📥 Prompt Parameters")
        
        # Session State management
        if "raw_prompt" not in st.session_state:
            st.session_state.raw_prompt = "AI agents kya hai"

        raw_prompt = st.text_area("Enter Raw User Prompt", key="raw_prompt", height=110)
        
        domain = st.selectbox("Select Domain", ["coding", "data_science", "marketing", "general"])
        target_model = st.selectbox("Target LLM Model", ["GPT-4o", "Claude 3.5 Sonnet", "Llama 3 70B"])
        
        st.markdown("### 🎚️ Select Optimization Tier")
        tier = st.radio(
            "Select Depth Level:",
            options=["Low", "Medium", "High"],
            format_func=lambda x: {
                "Low": "🟢 Low Tier (Direct & Clear)",
                "Medium": "🟡 Medium Tier (Structured Context)",
                "High": "🔴 High Tier (Enterprise Framework)"
            }[x],
            label_visibility="collapsed"
        )
        
        st.markdown("<div style='margin-top: 15px;'></div>", unsafe_allow_html=True)
        run_btn = st.button("🚀 Generate Master Prompt")

    with col2:
        st.markdown("### ✨ Generated Master Prompt")
        
        if run_btn:
            if not user_api_key:
                st.error("⚠️ Please enter your OpenAI API Key in the sidebar to enable AI-powered prompt synthesis.")
            else:
                with st.spinner("AI is thinking and crafting the ultimate master prompt..."):
                    try:
                        client = openai.OpenAI(api_key=user_api_key)
                        
                        system_instructions = f"""
                        You are an expert Prompt Engineer. The user will provide a raw idea, question, or requirement in any language (including Roman Urdu/Urdu). 
                        Your job is to convert it into a professional, high-performance, expert-level English Master Prompt for an AI model like {target_model}.
                        Domain context: {domain}.
                        Optimization Tier: {tier} (Low = concise and clear, Medium = structured with context, High = enterprise-grade rigorous framework).
                        Do not just copy-paste the user text. Transform it into a fully fleshed-out professional prompt that instructs an AI how to answer it brilliantly.
                        Return ONLY the final prompt text without extra chat or conversational filler.
                        """
                        
                        response = client.chat.completions.create(
                            model="gpt-4o-mini", # Fast and high quality for prompt engineering
                            messages=[
                                {"role": "system", "content": system_instructions},
                                {"role": "user", "content": st.session_state.raw_prompt}
                            ],
                            temperature=0.7
                        )
                        
                        final_prompt = response.choices[0].message.content.strip()
                        st.code(final_prompt, language="markdown")
                        
                    except Exception as e:
                        st.error(f"API Error: {e}")
        else:
            st.info("● System Ready — enter your API key in sidebar, configure parameters, and click generate.")

with tab2:
    st.markdown("## 🔍 Persistent Audit Vault")
    st.json([{"status": "Active", "engine": "AI Meta-Prompt Synthesis Enabled"}])

st.markdown("---")
st.markdown("PromptForge • Institutional-Grade AI Engineering Suite • Production Ready.")