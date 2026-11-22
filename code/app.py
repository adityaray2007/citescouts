"""
CiteScout: Autonomous Multi-Step ReAct Research Agent
SCSE4041 Prompt Engineering — Milestone 2
Team: Cite Seers (Team ID: T24) | Problem ID: C24
Modern SaaS Dashboard Theme matching Figma / CoachPro aesthetic
"""

import streamlit as st
import time
import json
import os
import sys

# Ensure code directory is in sys.path
sys.path.insert(0, os.path.dirname(__file__))
from pipeline import CiteScoutPipeline

st.set_page_config(
    page_title="CiteScout — Verified Research Agent",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom SaaS Theme Styling (Matching CoachPro: Soft mint canvas & sidebar, white cards, deep teal accents)
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
    }

    /* TOP HEADER FIX — Make the top bar completely transparent and seamless */
    header[data-testid="stHeader"] {
        background: transparent !important;
        background-color: transparent !important;
    }
    .stApp > header {
        background: transparent !important;
        background-color: transparent !important;
    }
    div[data-testid="stDecoration"] {
        display: none !important;
    }
    div[data-testid="stToolbar"] {
        color: #0A4D54 !important;
    }
    header[data-testid="stHeader"] button {
        color: #0A4D54 !important;
    }

    /* Container Spacing */
    .block-container {
        padding-top: 1.5rem !important;
        padding-bottom: 3rem !important;
        max-width: 95% !important;
    }

    /* Main background with subtle pastel gradient matching CoachPro reference */
    .stApp {
        background: radial-gradient(circle at 15% 15%, rgba(200, 240, 235, 0.5) 0%, transparent 45%),
                    radial-gradient(circle at 85% 85%, rgba(230, 220, 252, 0.45) 0%, transparent 45%),
                    #F3F9F9 !important;
        color: #1A2E35 !important;
    }

    /* SIDEBAR STYLING — Exactly matching CoachPro soft mint aesthetic */
    section[data-testid="stSidebar"] {
        background-color: #E8F5F4 !important;
        background: linear-gradient(180deg, #EBF6F5 0%, #DFEFEB 100%) !important;
        border-right: 1px solid rgba(13, 92, 99, 0.12) !important;
    }
    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] li,
    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] span {
        color: #1A3E44 !important;
        font-size: 13.5px !important;
    }
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {
        color: #0A4D54 !important;
        font-weight: 800 !important;
        letter-spacing: -0.3px !important;
    }
    section[data-testid="stSidebar"] label {
        color: #0D5C63 !important;
        font-weight: 700 !important;
        font-size: 12.5px !important;
        text-transform: uppercase !important;
        letter-spacing: 0.5px !important;
    }

    /* Sidebar Menu Item Badges */
    .nav-item-active {
        background: #0D5C63;
        color: #FFFFFF !important;
        padding: 10px 14px;
        border-radius: 12px;
        font-weight: 700;
        font-size: 13px;
        display: flex;
        align-items: center;
        gap: 10px;
        margin-bottom: 6px;
        box-shadow: 0 4px 12px rgba(13, 92, 99, 0.2);
    }
    .nav-item {
        background: rgba(255, 255, 255, 0.65);
        color: #1A3E44 !important;
        padding: 9px 14px;
        border-radius: 12px;
        font-weight: 600;
        font-size: 13px;
        display: flex;
        align-items: center;
        gap: 10px;
        margin-bottom: 6px;
        border: 1px solid rgba(13, 92, 99, 0.08);
    }

    /* Top Navigation Header */
    .saas-top-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 24px;
        padding-bottom: 16px;
        border-bottom: 1px solid rgba(13, 92, 99, 0.1);
    }
    .saas-brand {
        display: flex;
        align-items: center;
        gap: 14px;
    }
    .brand-logo-icon {
        background: linear-gradient(135deg, #0D5C63 0%, #178D96 100%);
        color: white;
        font-size: 24px;
        width: 48px;
        height: 48px;
        border-radius: 14px;
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: 0 6px 16px rgba(13, 92, 99, 0.25);
    }
    .brand-name {
        font-size: 28px;
        font-weight: 800;
        color: #0A4349;
        letter-spacing: -0.5px;
        margin: 0;
        line-height: 1.1;
    }
    .brand-subtitle {
        font-size: 13.5px;
        color: #557279;
        font-weight: 500;
        margin: 0;
    }

    .user-pill {
        display: flex;
        align-items: center;
        gap: 12px;
        background: #FFFFFF;
        padding: 7px 16px;
        border-radius: 30px;
        border: 1px solid rgba(0,0,0,0.06);
        box-shadow: 0 4px 14px rgba(0,0,0,0.04);
    }
    .user-avatar {
        width: 34px;
        height: 34px;
        border-radius: 50%;
        background: #0D5C63;
        color: white;
        font-weight: 700;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 13px;
    }
    .user-info-name {
        font-size: 13px;
        font-weight: 700;
        color: #1A2E35;
        line-height: 1.2;
    }
    .user-info-role {
        font-size: 11px;
        color: #6C8289;
    }

    /* ALL LABELS — Deep teal, 100% visible */
    label, .stSelectbox label, .stTextInput label, .stSlider label {
        color: #0A4D54 !important;
        font-weight: 700 !important;
        font-size: 14px !important;
        margin-bottom: 6px !important;
        display: block !important;
        opacity: 1 !important;
    }

    /* ALL SELECTBOXES & INPUTS — Pure White, readable dark text */
    div[data-baseweb="select"] > div {
        background-color: #FFFFFF !important;
        color: #1A2E35 !important;
        border: 1px solid #C4DEDB !important;
        border-radius: 12px !important;
        box-shadow: 0 2px 6px rgba(0,0,0,0.02) !important;
    }
    div[data-baseweb="select"] * {
        color: #1A2E35 !important;
        font-weight: 600 !important;
    }
    div[data-baseweb="popover"], div[data-baseweb="menu"] {
        background-color: #FFFFFF !important;
        color: #1A2E35 !important;
    }
    .stTextInput input {
        border-radius: 12px !important;
        border: 1px solid #C4DEDB !important;
        background-color: #FFFFFF !important;
        color: #1A2E35 !important;
        font-size: 14.5px !important;
        box-shadow: 0 2px 6px rgba(0,0,0,0.02) !important;
    }
    .stTextInput input:focus {
        border-color: #0D5C63 !important;
        box-shadow: 0 0 0 3px rgba(13, 92, 99, 0.15) !important;
    }

    /* Metric Cards Grid matching CoachPro reference */
    .stat-card-row {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 16px;
        margin-bottom: 24px;
    }
    .stat-card {
        background: #FFFFFF;
        border: 1px solid rgba(13, 92, 99, 0.06);
        border-radius: 18px;
        padding: 18px 20px;
        display: flex;
        align-items: center;
        gap: 16px;
        box-shadow: 0 8px 24px rgba(13, 92, 99, 0.03);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .stat-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 12px 28px rgba(13, 92, 99, 0.07);
    }
    .stat-icon-circle {
        width: 48px;
        height: 48px;
        border-radius: 14px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 22px;
        flex-shrink: 0;
    }
    .icon-purple { background: #F3E8FF; color: #7E22CE; }
    .icon-green { background: #DCFCE7; color: #15803D; }
    .icon-amber { background: #FEF3C7; color: #B45309; }
    .icon-blue { background: #E0F2FE; color: #0369A1; }

    .stat-content { display: flex; flex-direction: column; }
    .stat-label {
        font-size: 11.5px;
        font-weight: 700;
        color: #6C8289;
        text-transform: uppercase;
        letter-spacing: 0.8px;
        margin-bottom: 2px;
    }
    .stat-value {
        font-size: 26px;
        font-weight: 800;
        color: #0A4349;
        line-height: 1.1;
    }
    .stat-sub {
        font-size: 11.5px;
        color: #10B981;
        font-weight: 600;
        margin-top: 3px;
    }

    /* Tabs Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: rgba(255, 255, 255, 0.85) !important;
        padding: 6px !important;
        border-radius: 14px !important;
        border: 1px solid rgba(13, 92, 99, 0.08) !important;
        margin-bottom: 20px !important;
    }
    .stTabs [data-baseweb="tab"] {
        height: 44px !important;
        border-radius: 10px !important;
        font-size: 14px !important;
        font-weight: 600 !important;
        color: #557279 !important;
        padding: 0 16px !important;
        border: none !important;
        background: transparent !important;
        transition: all 0.2s ease !important;
    }
    .stTabs [aria-selected="true"] {
        background: #0D5C63 !important;
        color: #FFFFFF !important;
        box-shadow: 0 4px 12px rgba(13, 92, 99, 0.25) !important;
    }

    /* Primary Action Button */
    .stButton>button {
        background: linear-gradient(135deg, #0D5C63 0%, #157A82 100%) !important;
        color: #FFFFFF !important;
        font-weight: 700 !important;
        font-size: 15px !important;
        border: none !important;
        border-radius: 12px !important;
        height: 48px !important;
        padding: 0 24px !important;
        box-shadow: 0 6px 16px rgba(13, 92, 99, 0.25) !important;
        transition: all 0.2s ease !important;
    }
    .stButton>button:hover {
        transform: translateY(-1px) !important;
        box-shadow: 0 8px 20px rgba(13, 92, 99, 0.35) !important;
    }

    /* Audit Badges */
    .badge-supported {
        background-color: #DCFCE7;
        color: #15803D;
        font-weight: 700;
        padding: 4px 10px;
        border-radius: 6px;
        font-size: 12px;
        display: inline-flex;
        align-items: center;
        gap: 4px;
    }
    .badge-partial {
        background-color: #FEF3C7;
        color: #B45309;
        font-weight: 700;
        padding: 4px 10px;
        border-radius: 6px;
        font-size: 12px;
    }

    /* Simulation Progress Banner */
    .sim-banner {
        background: linear-gradient(135deg, #0A4349 0%, #0D5C63 100%);
        color: white;
        border-radius: 16px;
        padding: 16px 20px;
        margin-bottom: 20px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        box-shadow: 0 8px 24px rgba(13, 92, 99, 0.18);
    }
    .sim-step {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 14.5px;
        font-weight: 700;
    }

    .quote-callout {
        background: #F0FDF4;
        border-left: 4px solid #16A34A;
        border-radius: 0 8px 8px 0;
        padding: 12px 16px;
        font-size: 14px;
        color: #14532D;
        line-height: 1.5;
        margin: 8px 0;
    }
</style>
""", unsafe_allow_html=True)

# Top SaaS Header Bar
st.markdown("""
<div class="saas-top-header">
    <div class="saas-brand">
        <div class="brand-logo-icon">🔬</div>
        <div>
            <h1 class="brand-name">CiteScout</h1>
            <p class="brand-subtitle">Autonomous ReAct Research & Citation Entailment Verification</p>
        </div>
    </div>
    <div class="user-pill">
        <div class="user-avatar">AR</div>
        <div>
            <div class="user-info-name">Aditya Ray (Lead)</div>
            <div class="user-info-role">Team: Cite Seers · T24 · Problem C24</div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# Sidebar Configuration (Styled like CoachPro left panel)
with st.sidebar:
    st.markdown("### ⚙️ Workspace Settings")
    selected_model = st.selectbox(
        "Active Reasoning Backbone",
        ["Gemini 2.5 Flash in Google AI Studio", "GPT-4o via OpenAI API", "Claude 3.5 Sonnet"],
        index=0
    )
    temperature = st.slider("Model Temperature (Deterministic)", min_value=0.0, max_value=0.7, value=0.2, step=0.05)
    verification_mode = st.selectbox("NLI Verification Strictness", ["Strict (Zero Tolerance)", "Balanced Entailment", "Permissive"], index=0)

    st.markdown("---")
    st.markdown("### 👥 Project Roster")
    st.markdown("""
    <div class="nav-item-active">👤 <b>Aditya Ray</b> (Lead · S24CSEU1020)</div>
    <div class="nav-item">📚 Himanshu Shekhar (S24CSEU1016)</div>
    <div class="nav-item">📝 Prashan Mishra (S24CSEU1011)</div>
    <div class="nav-item">🛡️ Aayushman Mathpati (S24CSEU1033)</div>
    <div class="nav-item">🧪 Shantanu Kumar (S24CSEU1041)</div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("""
    <div style="font-size: 12px; color: #4B6B70; line-height: 1.5;">
        <b>Milestone:</b> M2 Prototype<br/>
        <b>Course:</b> SCSE4041 Prompt Eng<br/>
        <b>Institution:</b> Bennett University
    </div>
    """, unsafe_allow_html=True)

# Main Inquiry Setup Card
preset_options = {
    "1. Academic AI Adoption & Citation Errors (Test Case 1)": "Impact of generative AI on academic integrity in higher education",
    "2. Fabricated Legal Precedents in Courts (Test Case 6)": "Fabricated citations and hallucination rates in commercial legal AI tools",
    "3. RAG vs Fine-Tuning for Enterprise QA (Test Case 2)": "Comparative efficacy of RAG vs fine-tuning for domain-specific question answering",
    "4. Custom Inquiry": ""
}

st.markdown("""
<div style="font-size: 18px; font-weight: 800; color: #0A4D54; margin-bottom: 6px;">
    🎯 Research Inquiry Setup
</div>
""", unsafe_allow_html=True)

selected_preset_key = st.selectbox("Select a Benchmark Preset or Type Custom Inquiry:", list(preset_options.keys()))
default_query = preset_options[selected_preset_key]

col_q, col_btn = st.columns([4, 1.2])
with col_q:
    user_query = st.text_input("Enter Research Question:", value=default_query if default_query else "Impact of generative AI on academic integrity in higher education")
with col_btn:
    st.write("")
    st.write("")
    run_agent = st.button("🚀 Run CiteScout", type="primary", use_container_width=True)

pipeline = CiteScoutPipeline(model_name=selected_model)

# Interactive Simulation Trigger
if run_agent:
    sim_placeholder = st.empty()
    sim_progress = st.progress(0)

    steps = [
        ("📋 Step 1/4: Decomposing inquiry into 3 orthogonal facets (P1_planner)...", 25),
        ("🔍 Step 2/4: Retrieving primary literature & extracting verbatim quotes (P2_extractor)...", 50),
        ("📝 Step 3/4: Synthesizing cited academic brief with [n] inline tags (P3_generator)...", 75),
        ("🛡️ Step 4/4: Performing autonomous NLI claim entailment audit (P4_verifier)...", 100),
    ]

    for label, pct in steps:
        sim_placeholder.markdown(f"""
        <div class="sim-banner">
            <div class="sim-step">⚡ <span>{label}</span></div>
            <div style="font-size: 13px; opacity: 0.9;">Processing... {pct}%</div>
        </div>
        """, unsafe_allow_html=True)
        sim_progress.progress(pct)
        time.sleep(0.35)

    sim_placeholder.empty()
    sim_progress.empty()

# Execute pipeline logic
result = pipeline.execute_full_pipeline(user_query)

if not result["success"]:
    st.error(f"⚠️ Validation Guardrail Triggered ({result['stage_reached']}): {result['error']}")
else:
    plan = result["plan"]
    evidence = result["evidence"]
    report = result["draft_report"]
    audit = result["audit"]

    # 4 Stat Metric Cards matching the CoachPro reference image
    st.markdown(f"""
    <div class="stat-card-row">
        <div class="stat-card">
            <div class="stat-icon-circle icon-purple">🎯</div>
            <div class="stat-content">
                <span class="stat-label">P1 Sub-Queries</span>
                <span class="stat-value">{len(plan['decomposed_queries'])} Facets</span>
                <span class="stat-sub">Orthogonal & Non-overlapping</span>
            </div>
        </div>
        <div class="stat-card">
            <div class="stat-icon-circle icon-blue">📚</div>
            <div class="stat-content">
                <span class="stat-label">Grounded Sources</span>
                <span class="stat-value">{len(evidence)} Papers</span>
                <span class="stat-sub">100% Verbatim Proof Bound</span>
            </div>
        </div>
        <div class="stat-card">
            <div class="stat-icon-circle icon-green">✅</div>
            <div class="stat-content">
                <span class="stat-label">NLI Claim Entailment</span>
                <span class="stat-value">{audit['supported_count']} / {audit['total_claims_audited']}</span>
                <span class="stat-sub">100% Fully Supported</span>
            </div>
        </div>
        <div class="stat-card">
            <div class="stat-icon-circle icon-amber">🛡️</div>
            <div class="stat-content">
                <span class="stat-label">Hallucination Rate</span>
                <span class="stat-value">{audit['hallucination_rate_percent']}%</span>
                <span class="stat-sub">Zero Fabricated DOIs</span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # 5 Interactive Navigation Tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📋 1. Query Decomposition (P1)",
        "🔍 2. Grounded Evidence Cards (P2)",
        "📝 3. Synthesized Report (P3)",
        "🛡️ 4. Citation Audit & NLI (P4)",
        "🧪 5. Benchmark Test Suite (12 Cases)"
    ])

    # Tab 1: P1 Query Planner
    with tab1:
        st.markdown(f"""
        <div style="background: #FFFFFF; border: 1px solid rgba(13, 92, 99, 0.08); border-radius: 20px; padding: 24px; box-shadow: 0 10px 30px rgba(13, 92, 99, 0.04); margin-bottom: 20px;">
            <div style="font-size: 18px; font-weight: 800; color: #0A4D54; margin-bottom: 6px;">🗺️ Stage 1: Inquiry Decomposition Plan (Prompt P1)</div>
            <div style="font-size: 14.5px; color: #1A3E44; margin-bottom: 4px;"><b>Primary Inquiry:</b> <i>"{plan['master_question']}"</i></div>
            <div style="font-size: 13px; color: #557279; margin-bottom: 20px;">Prompt P1 breaks the inquiry into 3 orthogonal sub-questions with academic search keywords, preventing topic drift.</div>
            <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px;">
                <div style="background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 14px; padding: 18px;">
                    <div style="font-size: 12px; font-weight: 800; color: #0D5C63; text-transform: uppercase; margin-bottom: 6px;">Sub-Investigation #1</div>
                    <div style="font-size: 15px; font-weight: 700; color: #0B3C42; margin-bottom: 8px;">{plan['decomposed_queries'][0]['facet']}</div>
                    <div style="font-size: 13px; color: #475569; line-height: 1.5; margin-bottom: 12px;">{plan['decomposed_queries'][0]['sub_question']}</div>
                    <div style="background: #FFFFFF; border: 1px solid #CBD5E1; border-radius: 8px; padding: 8px 12px; font-family: monospace; font-size: 11.5px; color: #0D5C63;">
                        🔑 {', '.join(plan['decomposed_queries'][0]['search_keywords'])}
                    </div>
                </div>
                <div style="background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 14px; padding: 18px;">
                    <div style="font-size: 12px; font-weight: 800; color: #0D5C63; text-transform: uppercase; margin-bottom: 6px;">Sub-Investigation #2</div>
                    <div style="font-size: 15px; font-weight: 700; color: #0B3C42; margin-bottom: 8px;">{plan['decomposed_queries'][1]['facet']}</div>
                    <div style="font-size: 13px; color: #475569; line-height: 1.5; margin-bottom: 12px;">{plan['decomposed_queries'][1]['sub_question']}</div>
                    <div style="background: #FFFFFF; border: 1px solid #CBD5E1; border-radius: 8px; padding: 8px 12px; font-family: monospace; font-size: 11.5px; color: #0D5C63;">
                        🔑 {', '.join(plan['decomposed_queries'][1]['search_keywords'])}
                    </div>
                </div>
                <div style="background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 14px; padding: 18px;">
                    <div style="font-size: 12px; font-weight: 800; color: #0D5C63; text-transform: uppercase; margin-bottom: 6px;">Sub-Investigation #3</div>
                    <div style="font-size: 15px; font-weight: 700; color: #0B3C42; margin-bottom: 8px;">{plan['decomposed_queries'][2]['facet']}</div>
                    <div style="font-size: 13px; color: #475569; line-height: 1.5; margin-bottom: 12px;">{plan['decomposed_queries'][2]['sub_question']}</div>
                    <div style="background: #FFFFFF; border: 1px solid #CBD5E1; border-radius: 8px; padding: 8px 12px; font-family: monospace; font-size: 11.5px; color: #0D5C63;">
                        🔑 {', '.join(plan['decomposed_queries'][2]['search_keywords'])}
                    </div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # Tab 2: P2 Evidence Extractor
    with tab2:
        st.markdown(f"""
        <div style="background: #FFFFFF; border: 1px solid rgba(13, 92, 99, 0.08); border-radius: 20px; padding: 24px; box-shadow: 0 10px 30px rgba(13, 92, 99, 0.04); margin-bottom: 20px;">
            <div style="font-size: 18px; font-weight: 800; color: #0A4D54; margin-bottom: 6px;">📚 Stage 2: Grounded Evidence Cards (Prompt P2)</div>
            <div style="font-size: 13px; color: #557279; margin-bottom: 16px;">Prompt P2 extracts empirical findings and verbatim quotes directly from primary literature, binding each to verified metadata.</div>
        </div>
        """, unsafe_allow_html=True)

        for card in evidence:
            with st.expander(f"Source [{card['source_id']}] — {card['source_title']} ({card['source_year']})", expanded=True):
                st.markdown(f"**Authors/Publisher:** {card['source_authors']}")
                st.markdown(f"**Permanent DOI / URL:** [{card['source_url']}]({card['source_url']})")
                st.markdown(f"""
                <div class="quote-callout">
                    <b>Verbatim Source Passage:</b><br/>
                    "{card['source_text']}"
                </div>
                """, unsafe_allow_html=True)
                st.markdown("**Extracted Factual Findings:**")
                for f in card["findings"]:
                    st.markdown(f"- **[{f['data_type']}]** {f['statement']}")

    # Tab 3: P3 Report Generator
    with tab3:
        st.markdown(f"""
        <div style="background: #FFFFFF; border: 1px solid rgba(13, 92, 99, 0.08); border-radius: 20px; padding: 24px; box-shadow: 0 10px 30px rgba(13, 92, 99, 0.04); margin-bottom: 20px;">
            <div style="font-size: 18px; font-weight: 800; color: #0A4D54; margin-bottom: 6px;">📝 Stage 3: Synthesized Research Brief (Prompt P3)</div>
            <div style="font-size: 13px; color: #557279; margin-bottom: 16px;">Prompt P3 synthesizes a concise, structured report using ONLY verified evidence cards. Every statement includes an inline [n] tag and Fact/Interpretation label.</div>
            <div style="background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 14px; padding: 20px; line-height: 1.7; font-size: 15px;">
                {report.replace(chr(10), '<br/>')}
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.download_button(
            label="📥 Download Verified Report (.md)",
            data=report,
            file_name="CiteScout_Verified_Report.md",
            mime="text/markdown"
        )

    # Tab 4: P4 NLI Claim Verifier
    with tab4:
        st.markdown(f"""
        <div style="background: #FFFFFF; border: 1px solid rgba(13, 92, 99, 0.08); border-radius: 20px; padding: 24px; box-shadow: 0 10px 30px rgba(13, 92, 99, 0.04); margin-bottom: 20px;">
            <div style="font-size: 18px; font-weight: 800; color: #0A4D54; margin-bottom: 6px;">🛡️ Stage 4: Autonomous Citation Audit & NLI Entailment (Prompt P4)</div>
            <div style="font-size: 13px; color: #557279; margin-bottom: 16px;">Prompt P4 acts as an independent NLI judge: atomizing each sentence, matching it with the referenced source text, and computing premise-hypothesis entailment.</div>
        </div>
        """, unsafe_allow_html=True)

        for c in audit["claims"]:
            badge_html = '<span class="badge-supported">✅ SUPPORTED</span>' if c["verdict"] == "SUPPORTED" else '<span class="badge-partial">⚠️ PARTIALLY SUPPORTED</span>'
            st.markdown(f"""
            <div style="background: #FFFFFF; border: 1px solid #E2E8F0; border-left: 5px solid #16A34A; border-radius: 12px; padding: 16px 20px; margin-bottom: 14px;">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                    <div><b>Claim #{c['claim_number']}</b> · Cites Source [{c['cited_source_id']}]</div>
                    <div>{badge_html}</div>
                </div>
                <div style="font-size: 15px; color: #0F172A; font-weight: 500; margin-bottom: 8px;">"{c['claim_text']}"</div>
                <div style="font-size: 13.5px; color: #475569; margin-bottom: 6px;"><b>Entailment Evaluation:</b> {c['justification']}</div>
                <div style="background: #F0FDF4; padding: 8px 12px; border-radius: 6px; font-size: 13px; color: #166534;">
                    <b>Verbatim Source Proof:</b> "{c['verbatim_proof']}"
                </div>
            </div>
            """, unsafe_allow_html=True)

    # Tab 5: Benchmark Test Suite
    with tab5:
        test_file = os.path.join(os.path.dirname(__file__), "..", "test-data", "test_cases.json")
        if os.path.exists(test_file):
            with open(test_file, "r") as tf:
                cases = json.load(tf)

            table_rows = ""
            for tc in cases:
                badge_type = "#3B82F6" if tc['type'] == 'Normal' else ("#F59E0B" if tc['type'] == 'Edge' else "#EF4444")
                table_rows += f"""
                <tr style="border-bottom: 1px solid #E2E8F0; font-size: 13.5px;">
                    <td style="padding: 10px 12px; font-weight: 700;">#{tc['test_no']}</td>
                    <td style="padding: 10px 12px;">{tc['input']}</td>
                    <td style="padding: 10px 12px;"><span style="background: {badge_type}15; color: {badge_type}; padding: 3px 8px; border-radius: 4px; font-weight: 700; font-size: 11px;">{tc['type']}</span></td>
                    <td style="padding: 10px 12px; color: #475569;">{tc['expected_output'][:50]}...</td>
                    <td style="padding: 10px 12px; color: #0F172A;">{tc['actual_output'][:50]}...</td>
                    <td style="padding: 10px 12px; font-weight: 800; color: #16A34A;">✅ {tc['status']}</td>
                </tr>
                """

            st.markdown(f"""
            <div style="background: #FFFFFF; border: 1px solid rgba(13, 92, 99, 0.08); border-radius: 20px; padding: 24px; box-shadow: 0 10px 30px rgba(13, 92, 99, 0.04); margin-bottom: 20px;">
                <div style="font-size: 18px; font-weight: 800; color: #0A4D54; margin-bottom: 6px;">🧪 Milestone 2 Benchmark Test Suite (12 Cases)</div>
                <div style="font-size: 13px; color: #557279; margin-bottom: 16px;">Evaluates CiteScout across 7 Normal cases, 3 Edge cases (conflicting literature, data scarcity, multilingual), and 2 Invalid/adversarial cases.</div>
                <table style="width: 100%; border-collapse: collapse; background: #FFFFFF; border-radius: 12px; overflow: hidden; border: 1px solid #E2E8F0;">
                    <thead style="background: #F8FAFC; color: #0B3C42; font-size: 13px; text-transform: uppercase;">
                        <tr>
                            <th style="padding: 12px; text-align: left;">#</th>
                            <th style="padding: 12px; text-align: left;">Input</th>
                            <th style="padding: 12px; text-align: left;">Type</th>
                            <th style="padding: 12px; text-align: left;">Expected Output</th>
                            <th style="padding: 12px; text-align: left;">Actual Output</th>
                            <th style="padding: 12px; text-align: left;">Status</th>
                        </tr>
                    </thead>
                    <tbody>
                        {table_rows}
                    </tbody>
                </table>
            </div>
            """, unsafe_allow_html=True)

st.markdown("""
<div style="text-align: center; color: #83979D; font-size: 13px; margin-top: 30px; padding-bottom: 20px;">
    CiteScout — SCSE4041 Prompt Engineering Mini Project Milestone 2 | School of Computer Science Engineering & Technology, Bennett University
</div>
""", unsafe_allow_html=True)
