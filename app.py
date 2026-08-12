import streamlit as st
import pandas as pd
import json
import os
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
from nlp_engine import LocalNLPEngine

# -----------------------------------------
# Page Configuration
# -----------------------------------------
st.set_page_config(
    page_title="KaStack - Intelligent Message Processing",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -----------------------------------------
# Custom CSS Styling (SaaS Dashboard Aesthetic)
# -----------------------------------------
CUSTOM_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    /* Hide Streamlit Defaults */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Dark Theme Base */
    .stApp {
        background-color: #0e1117;
        color: #e2e8f0;
    }

    /* KPI Cards Glassmorphism */
    .kpi-card {
        background: rgba(22, 27, 34, 0.7);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
        margin-bottom: 20px;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .kpi-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 15px rgba(0, 242, 254, 0.15);
        border-color: rgba(0, 242, 254, 0.3);
    }
    .kpi-title {
        font-size: 0.9rem;
        color: #94a3b8;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 8px;
    }
    .kpi-value {
        font-size: 2.2rem;
        font-weight: 700;
        color: #f8fafc;
        background: -webkit-linear-gradient(45deg, #4facfe, #00f2fe);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .kpi-icon {
        font-size: 1.5rem;
        margin-right: 8px;
        opacity: 0.8;
    }

    /* Badges & Pills */
    .badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .badge-action_required { background-color: rgba(239, 68, 68, 0.15); color: #ef4444; border: 1px solid rgba(239, 68, 68, 0.3); }
    .badge-meeting_event { background-color: rgba(59, 130, 246, 0.15); color: #3b82f6; border: 1px solid rgba(59, 130, 246, 0.3); }
    .badge-personal_information { background-color: rgba(168, 85, 247, 0.15); color: #a855f7; border: 1px solid rgba(168, 85, 247, 0.3); }
    .badge-promotional { background-color: rgba(234, 179, 8, 0.15); color: #eab308; border: 1px solid rgba(234, 179, 8, 0.3); }
    .badge-sensitive_information { background-color: rgba(244, 63, 94, 0.15); color: #f43f5e; border: 1px solid rgba(244, 63, 94, 0.3); }
    .badge-general_information { background-color: rgba(148, 163, 184, 0.15); color: #94a3b8; border: 1px solid rgba(148, 163, 184, 0.3); }

    /* Risk Badges */
    .risk-critical { background-color: #7f1d1d; color: #fecaca; border: 1px solid #b91c1c; }
    .risk-high { background-color: #9a3412; color: #fed7aa; border: 1px solid #c2410c; }
    .risk-medium { background-color: #854d0e; color: #fef08a; border: 1px solid #a16207; }
    .risk-low { background-color: #14532d; color: #bbf7d0; border: 1px solid #15803d; }

    /* Task Priority Badges */
    .priority-high { border-left: 4px solid #ef4444 !important; }
    .priority-medium { border-left: 4px solid #f59e0b !important; }
    .priority-low { border-left: 4px solid #10b981 !important; }

    /* Task Cards */
    .task-card {
        background: #161b22;
        border: 1px solid #30363d;
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 16px;
        transition: all 0.2s ease;
    }
    .task-card:hover {
        background: #1c2128;
        border-color: #4facfe;
    }
    .task-title {
        font-weight: 600;
        font-size: 1.05rem;
        color: #f0f6fc;
        margin-bottom: 8px;
    }
    .task-meta {
        display: flex;
        gap: 16px;
        font-size: 0.8rem;
        color: #8b949e;
    }
    .task-meta div {
        display: flex;
        align-items: center;
        gap: 4px;
    }

    /* Sensitive Data Masking Font */
    .masked-text {
        font-family: 'Courier New', Courier, monospace;
        background: #21262d;
        padding: 4px 8px;
        border-radius: 4px;
        color: #ff7b72;
        font-weight: 600;
        letter-spacing: 0.1em;
    }

    /* Custom Tables */
    table {
        width: 100%;
        border-collapse: separate;
        border-spacing: 0;
        border-radius: 12px;
        overflow: hidden;
        border: 1px solid #30363d;
    }
    th {
        background: #161b22;
        color: #8b949e;
        font-weight: 600;
        text-transform: uppercase;
        font-size: 0.75rem;
        letter-spacing: 0.05em;
        padding: 12px 16px;
        text-align: left;
        border-bottom: 1px solid #30363d;
    }
    td {
        padding: 12px 16px;
        border-bottom: 1px solid #21262d;
        color: #c9d1d9;
        font-size: 0.9rem;
        vertical-align: middle;
    }
    tr:last-child td {
        border-bottom: none;
    }
    tr:hover td {
        background: rgba(48, 54, 61, 0.5);
    }

    /* Banner */
    .privacy-banner {
        background: linear-gradient(90deg, rgba(239,68,68,0.1) 0%, rgba(244,63,94,0.1) 100%);
        border: 1px solid rgba(244,63,94,0.3);
        border-radius: 12px;
        padding: 16px 24px;
        color: #fecdd3;
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 24px;
    }
    .privacy-banner strong {
        color: #fda4af;
    }

    /* Tabs Override */
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
        background-color: transparent;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: transparent;
        border-radius: 4px 4px 0px 0px;
        gap: 8px;
        padding-top: 10px;
        padding-bottom: 10px;
        color: #8b949e;
    }
    .stTabs [aria-selected="true"] {
        color: #4facfe !important;
        border-bottom: 2px solid #00f2fe !important;
        font-weight: 600;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# -----------------------------------------
# Helper Functions
# -----------------------------------------
@st.cache_resource
def get_engine():
    return LocalNLPEngine()

engine = get_engine()

@st.cache_data
def load_json(path):
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return []

# Load Data
cls_data = load_json("outputs/classification_results.json")
tasks_data = load_json("outputs/tasks_and_events.json")
sens_data = load_json("outputs/sensitive_information.json")

# Load Mandatory IDs
mandatory_ids = [f"MSG_{i:03d}" for i in range(1, 16)]
if os.path.exists("data/mandatory_ids.json"):
    with open("data/mandatory_ids.json") as f:
        mandatory_ids = json.load(f)

# Convert Data to DataFrames for easy filtering
df_cls = pd.DataFrame(cls_data) if cls_data else pd.DataFrame()
df_tasks = pd.DataFrame(tasks_data) if tasks_data else pd.DataFrame()
df_sens = pd.DataFrame(sens_data) if sens_data else pd.DataFrame()

# -----------------------------------------
# Sidebar Navigation & Global Filters
# -----------------------------------------
with st.sidebar:
    st.markdown("""
        <div style='text-align: center; margin-bottom: 2rem;'>
            <h2 style='background: -webkit-linear-gradient(45deg, #4facfe, #00f2fe); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin-bottom: 0;'>KaStack</h2>
            <p style='color: #8b949e; font-size: 0.8rem; margin-top: 4px;'>AI Message Processor</p>
        </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<hr style='border-color: #30363d; margin: 1rem 0;'>", unsafe_allow_html=True)
    
    st.subheader("🔍 Global Filters")
    search_query = st.text_input("Search Message ID", placeholder="e.g. MSG_001")
    
    selected_categories = []
    if not df_cls.empty:
        categories = df_cls['category'].unique().tolist()
        selected_categories = st.multiselect("Filter Categories", categories, default=[])
    
    st.markdown("<hr style='border-color: #30363d; margin: 1rem 0;'>", unsafe_allow_html=True)
    st.caption("🔒 **Privacy First**")
    st.caption("100% Local Inference. Zero External APIs.")

# Apply Global Filters
if search_query:
    if not df_cls.empty: df_cls = df_cls[df_cls['message_id'].str.contains(search_query, case=False, na=False)]
    if not df_tasks.empty: df_tasks = df_tasks[df_tasks['source_message_id'].str.contains(search_query, case=False, na=False)]
    if not df_sens.empty: df_sens = df_sens[df_sens['message_id'].str.contains(search_query, case=False, na=False)]

if selected_categories and not df_cls.empty:
    df_cls = df_cls[df_cls['category'].isin(selected_categories)]
    # Filter related tables based on classified messages
    valid_ids = df_cls['message_id'].tolist()
    if not df_tasks.empty: df_tasks = df_tasks[df_tasks['source_message_id'].isin(valid_ids)]
    if not df_sens.empty: df_sens = df_sens[df_sens['message_id'].isin(valid_ids)]

# -----------------------------------------
# Main UI Layout (Tabs)
# -----------------------------------------
tab_dashboard, tab_classification, tab_tasks, tab_sensitive, tab_mandatory, tab_analyzer = st.tabs([
    "📊 Dashboard", 
    "🏷️ Classification", 
    "📅 Tasks & Events", 
    "🛡️ Privacy Log", 
    "🎯 Mandatory 15 IDs",
    "⚡ Sandbox"
])

# ==========================================
# 1. Dashboard Tab
# ==========================================
with tab_dashboard:
    st.markdown("### 📈 Executive Overview")
    
    # KPI Cards
    col1, col2, col3, col4 = st.columns(4)
    
    total_msgs = len(df_cls) if not df_cls.empty else 0
    action_req = len(df_cls[df_cls['category'] == 'action_required']) if not df_cls.empty else 0
    total_sens = len(df_sens) if not df_sens.empty else 0
    total_tasks = len(df_tasks) if not df_tasks.empty else 0
    
    with col1:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title"><span class="kpi-icon">📨</span> Total Messages</div>
            <div class="kpi-value">{total_msgs}</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col2:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title"><span class="kpi-icon">⚡</span> Action Required</div>
            <div class="kpi-value">{action_req}</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col3:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title"><span class="kpi-icon">🔒</span> Privacy Flags</div>
            <div class="kpi-value" style="background: -webkit-linear-gradient(45deg, #f43f5e, #fb7185); -webkit-background-clip: text;">{total_sens}</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col4:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title"><span class="kpi-icon">📅</span> Extracted Tasks</div>
            <div class="kpi-value">{total_tasks}</div>
        </div>
        """, unsafe_allow_html=True)

    # Charts
    st.markdown("<br>", unsafe_allow_html=True)
    if not df_cls.empty:
        cat_counts = df_cls['category'].value_counts().reset_index()
        cat_counts.columns = ['Category', 'Count']
        
        # Color mapping matching the badges
        color_map = {
            'action_required': '#ef4444',
            'meeting_event': '#3b82f6',
            'personal_information': '#a855f7',
            'promotional': '#eab308',
            'sensitive_information': '#f43f5e',
            'general_information': '#94a3b8'
        }
        
        fig = px.pie(cat_counts, values='Count', names='Category', hole=0.7,
                     color='Category', color_discrete_map=color_map)
        
        fig.update_layout(
            title="Message Distribution by Category",
            title_font=dict(size=20, color="#f0f6fc", family="Inter"),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#8b949e', family="Inter"),
            showlegend=True,
            legend=dict(orientation="v", yanchor="top", y=0.5, xanchor="left", x=1.0)
        )
        
        fig.update_traces(textposition='inside', textinfo='percent+label',
                          marker=dict(line=dict(color='#0e1117', width=2)))
        
        st.plotly_chart(fig, use_container_width=True)

# ==========================================
# 2. Classification Tab
# ==========================================
def render_confidence_bar(conf):
    width = int(conf * 100)
    color = "#10b981" if width >= 90 else "#f59e0b" if width >= 75 else "#ef4444"
    return f"""
    <div style="width: 100%; background: #21262d; border-radius: 99px; height: 8px; margin-top: 4px;">
        <div style="width: {width}%; background: {color}; height: 100%; border-radius: 99px;"></div>
    </div>
    <div style="font-size: 0.7rem; color: #8b949e; text-align: right; margin-top: 2px;">{width}%</div>
    """

with tab_classification:
    st.markdown("### 🏷️ Classification Results")
    
    if df_cls.empty:
        st.info("No classification data found for the current filters.")
    else:
        # We render a custom HTML table for the first 100 rows to prevent massive DOM slow down
        display_df = df_cls.head(100)
        
        table_html = "<table><tr><th>Message ID</th><th>Category</th><th>Confidence</th><th>Reason</th></tr>"
        for _, row in display_df.iterrows():
            cat = row['category']
            conf_html = render_confidence_bar(row['confidence'])
            badge = f'<span class="badge badge-{cat}">{cat.replace("_", " ")}</span>'
            reason = row['reason']
            msg_id = row['message_id']
            
            table_html += f"""
            <tr>
                <td style="font-family: monospace; font-weight: 600; color: #4facfe;">{msg_id}</td>
                <td>{badge}</td>
                <td style="width: 150px;">{conf_html}</td>
                <td><div style="max-height: 40px; overflow: hidden; text-overflow: ellipsis; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical;" title="{reason}">{reason}</div></td>
            </tr>
            """
        table_html += "</table>"
        
        if len(df_cls) > 100:
            st.caption(f"Showing 100 of {len(df_cls)} results.")
            
        st.markdown(table_html, unsafe_allow_html=True)

# ==========================================
# 3. Tasks & Events Tab
# ==========================================
with tab_classification: pass # To avoid context issues

with tab_tasks:
    st.markdown("### 📅 Extracted Tasks & Events")
    
    if df_tasks.empty:
        st.info("No tasks or events found.")
    else:
        col1, col2 = st.columns(2)
        
        for idx, row in df_tasks.iterrows():
            priority = str(row.get('priority', 'medium')).lower()
            item_type = str(row.get('type', 'task')).upper()
            title = row.get('title', 'Untitled')
            deadline = row.get('deadline')
            time_val = row.get('time')
            person = row.get('person')
            msg_id = row.get('source_message_id')
            
            deadline_str = f"📅 {deadline}" if deadline else "📅 No Deadline"
            time_str = f"⏰ {time_val}" if time_val else ""
            person_str = f"👤 {person}" if person and pd.notna(person) else ""
            
            card_html = f"""
            <div class="task-card priority-{priority}">
                <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                    <div class="task-title">{title}</div>
                    <span class="badge" style="background: #21262d; border: 1px solid #30363d; color: #8b949e;">{item_type}</span>
                </div>
                <div class="task-meta" style="margin-top: 12px;">
                    <div>{deadline_str}</div>
                    <div>{time_str}</div>
                    <div>{person_str}</div>
                </div>
                <div style="margin-top: 12px; font-size: 0.75rem; color: #4facfe; font-family: monospace;">Ref: {msg_id}</div>
            </div>
            """
            
            # Alternate columns
            target_col = col1 if idx % 2 == 0 else col2
            target_col.markdown(card_html, unsafe_allow_html=True)

# ==========================================
# 4. Privacy Log Tab
# ==========================================
with tab_sensitive:
    st.markdown("""
    <div class="privacy-banner">
        <span style="font-size: 2rem;">🔒</span>
        <div>
            <div style="font-weight: 600; font-size: 1.1rem; margin-bottom: 4px;">Zero-Leak Data Masking Active</div>
            <div style="font-size: 0.9rem;">All passwords, OTPs, financial details, and PII are strictly masked. <strong>Raw values are never logged, stored, or sent to external APIs.</strong></div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("### 🛡️ Privacy Violations & Masking Log")
    
    if df_sens.empty:
        st.success("No sensitive information detected in the current view.")
    else:
        table_html = "<table><tr><th>Message ID</th><th>Type</th><th>Risk Level</th><th>Masked Content</th><th>Action Taken</th></tr>"
        for _, row in df_sens.iterrows():
            msg_id = row['message_id']
            sens_type = str(row['sensitivity_type']).replace('_', ' ').title()
            risk = str(row['risk']).lower()
            masked_text = row['masked_text']
            action = str(row['recommended_action']).replace('_', ' ').title()
            
            risk_badge = f'<span class="badge risk-{risk}">{risk.upper()}</span>'
            action_badge = f'<span class="badge" style="background: #21262d; color: #c9d1d9;">{action}</span>'
            
            table_html += f"""
            <tr>
                <td style="font-family: monospace; font-weight: 600; color: #4facfe;">{msg_id}</td>
                <td style="font-weight: 500;">{sens_type}</td>
                <td>{risk_badge}</td>
                <td><span class="masked-text">{masked_text}</span></td>
                <td>{action_badge}</td>
            </tr>
            """
        table_html += "</table>"
        st.markdown(table_html, unsafe_allow_html=True)

# ==========================================
# 5. Mandatory 15 IDs Tab
# ==========================================
with tab_mandatory:
    st.markdown("### 🎯 Mandatory 15 Messages Validation")
    st.write("Demonstrating model outputs exclusively for the mandatory test message IDs provided with the dataset.")
    
    if df_cls.empty:
        st.warning("No data generated yet.")
    else:
        mand_df = pd.DataFrame(cls_data) # Use unfiltered raw data
        mand_df = mand_df[mand_df['message_id'].isin(mandatory_ids)]
        
        if mand_df.empty:
            st.info("None of the mandatory IDs were found in the dataset.")
        else:
            table_html = "<table><tr><th>Message ID</th><th>Category</th><th>Confidence</th><th>Reason</th></tr>"
            for _, row in mand_df.iterrows():
                cat = row['category']
                conf_html = render_confidence_bar(row['confidence'])
                badge = f'<span class="badge badge-{cat}">{cat.replace("_", " ")}</span>'
                reason = row['reason']
                msg_id = row['message_id']
                
                table_html += f"""
                <tr>
                    <td style="font-family: monospace; font-weight: 600; color: #4facfe;">{msg_id}</td>
                    <td>{badge}</td>
                    <td style="width: 150px;">{conf_html}</td>
                    <td><div style="max-height: 40px; overflow: hidden; text-overflow: ellipsis; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical;" title="{reason}">{reason}</div></td>
                </tr>
                """
            table_html += "</table>"
            st.markdown(table_html, unsafe_allow_html=True)

# ==========================================
# 6. Sandbox Tab (Live Text Analyzer)
# ==========================================
with tab_analyzer:
    st.markdown("### ⚡ Live Text Analyzer (Local Sandbox)")
    st.caption("Test the classification and privacy masking engine in real-time.")
    
    user_input = st.text_area("Enter a sample message:", "Your OTP is 948201. Please verify your login at 10:00 AM tomorrow.", height=100)
    
    if st.button("Analyze Message", type="primary"):
        with st.spinner("Analyzing locally..."):
            res_class = engine.classify_message(user_input, "DEMO_001")
            res_sens = engine.detect_and_mask_sensitivity(user_input, "DEMO_001")
            
            st.markdown("---")
            st.markdown("#### Results")
            
            # Display similar to the tabs
            cat = res_class['category']
            badge = f'<span class="badge badge-{cat}">{cat.replace("_", " ")}</span>'
            
            st.markdown(f"**Classification:** {badge}", unsafe_allow_html=True)
            st.markdown(f"**Confidence:** {res_class['confidence']*100:.1f}%")
            st.markdown(f"**Reason:** {res_class['reason']}")
            
            if res_sens["is_sensitive"]:
                st.markdown("<br>#### 🛡️ Privacy Masking Triggered", unsafe_allow_html=True)
                
                det = res_sens["details"]
                risk = det['risk']
                risk_badge = f'<span class="badge risk-{risk}">{risk.upper()}</span>'
                
                st.markdown(f"**Sensitivity Type:** {det['sensitivity_type'].replace('_', ' ').title()}")
                st.markdown(f"**Risk Level:** {risk_badge}", unsafe_allow_html=True)
                st.markdown(f"**Action Required:** {det['recommended_action'].replace('_', ' ').title()}")
                
                st.markdown(f"**Masked Output:**")
                st.markdown(f'<div class="masked-text" style="font-size: 1.1rem; padding: 12px; margin-top: 8px;">{res_sens["masked_output"]}</div>', unsafe_allow_html=True)
            else:
                st.success("No sensitive information detected in this text.")
