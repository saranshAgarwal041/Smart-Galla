import streamlit as st
import plotly.express as px
from db import init_db, add_transaction, delete_transaction, clear_all_transactions, run_query
from ai_engine import transcribe_voice, parse_entry, text_to_sql

st.set_page_config(page_title="Smart Galla | AI Retail Ledger", page_icon="📊", layout="wide")
init_db()

def style_table(df):
    colors = {"Udhaar": "#b91c1c", "UPI": "#1d4ed8", "Cash": "#15803d"}
    styler = df.style.format(precision=0).set_properties(**{"color": "#0f172a", "font-weight": "600"})
    for col in ["amount", "transaction_type"]:
        if col in df.columns:
            styler = styler.set_properties(subset=[col], **{"color": "#020617", "font-weight": "800"})
    if "payment_type" in df.columns:
        styler = styler.map(lambda v: f"color: {colors.get(v, '#0f172a')}; font-weight: 800;", subset=["payment_type"])
    return styler

st.markdown("""
<style>
    .stApp { background-color: #f1f5f9; color: #0f172a; }
    section[data-testid="stSidebar"] { background-color: #0f172a; }
    section[data-testid="stSidebar"] * { color: #e2e8f0 !important; }
    section[data-testid="stSidebar"] div[data-baseweb="select"] * { color: #0f172a !important; }
    .hero-banner {
        background: linear-gradient(135deg, #0f172a, #1e293b 60%, #065f46);
        padding: 1.5rem 2rem; border-radius: 12px; color: white; margin-bottom: 1.5rem;
        border-left: 6px solid #10b981;
    }
    .hero-banner h1 { margin: 0; font-size: 1.8rem; color: #fff; }
    .hero-banner p { margin: 0.3rem 0 0; color: #cbd5e1; }
    div[data-testid="stMetric"], div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #ffffff; border-radius: 12px; border: 1px solid #e2e8f0;
    }
    div[data-testid="stMetric"] { border-top: 4px solid #10b981; padding: 1rem; }
    .stButton>button[kind="primary"] {
        background: #059669; border: none; color: white; border-radius: 8px; font-weight: 600; width: 100%;
    }
    section[data-testid="stSidebar"] .stButton>button {
        background-color: #1e293b; border: 1px solid #334155; color: #f8fafc !important; width: 100%;
    }
</style>
""", unsafe_allow_html=True)

df_all = run_query("SELECT * FROM ledger ORDER BY id DESC")

with st.sidebar:
    st.markdown("### 🏪 Store Controls")
    st.info("• *Ramesh ko 5kg chawal 300 ka udhaar diya*\n• *2 litre tel 320 UPI sale*\n• *Bijli bill 800 cash expense*")
    st.divider()
    if not df_all.empty:
        selected_id = st.selectbox(
            "Entry Delete Karein:", df_all['id'].tolist(),
            format_func=lambda x: f"#{x} | {df_all.loc[df_all['id']==x, 'customer_name'].values[0]} (₹{df_all.loc[df_all['id']==x, 'amount'].values[0]:,.0f})"
        )
        if st.button("🗑️ Delete Selected Entry"):
            delete_transaction(selected_id)
            st.rerun()
        if st.button("⚠️ Clear All Ledger"):
            clear_all_transactions()
            st.rerun()

st.markdown('<div class="hero-banner"><h1>📊 Smart Galla — AI Retail Ledger & Hisab Assistant</h1><p>Multilingual Voice Accounting • Automated Cash/Udhaar Tracking • Natural Language SQL Analytics</p></div>', unsafe_allow_html=True)

sales = df_all[df_all['transaction_type'] == 'Sale'] if not df_all.empty else df_all
cash_total = sales[sales['payment_type'] == 'Cash']['amount'].sum() if not df_all.empty else 0
upi_total = sales[sales['payment_type'] == 'UPI']['amount'].sum() if not df_all.empty else 0
udhaar_total = sales[sales['payment_type'] == 'Udhaar']['amount'].sum() if not df_all.empty else 0
expense_total = df_all[df_all['transaction_type'] == 'Expense']['amount'].sum() if not df_all.empty else 0

k1, k2, k3, k4 = st.columns(4)
k1.metric("💵 Cash Collection", f"₹{cash_total:,.0f}")
k2.metric("📱 UPI Collection", f"₹{upi_total:,.0f}")
k3.metric("📒 Pending Udhaar", f"₹{udhaar_total:,.0f}")
k4.metric("🏦 Net In-Hand Galla", f"₹{(cash_total + upi_total - expense_total):,.0f}")

tab1, tab2, tab3 = st.tabs(["➕ New Entry (Voice / Text)", "🤖 AI Hisab Assistant (Text-to-SQL)", "📈 Analytics & Full Ledger"])

with tab1:
    c1, c2 = st.columns(2, gap="large")
    with c1:
        with st.container(border=True):
            st.markdown("#### 🎙️ Voice Entry")
            audio = st.audio_input("Record", key="entry_voice", label_visibility="collapsed")
            if audio and st.button("Save Voice Entry", type="primary"):
                data = parse_entry(transcribe_voice(audio.read()))
                add_transaction(**data)
                st.rerun()
    with c2:
        with st.container(border=True):
            st.markdown("#### ⌨️ Quick Text Entry")
            txt = st.text_input("Details", placeholder="e.g., Sohan ko 10kg aata 450 ka udhaar diya", label_visibility="collapsed")
            if st.button("Save Text Entry", type="primary") and txt:
                add_transaction(**parse_entry(txt))
                st.rerun()

    if not df_all.empty:
        st.markdown("#### 🕒 Recent Transactions")
        st.dataframe(style_table(df_all.head(5)), use_container_width=True, hide_index=True)

with tab2:
    q1, q2 = st.columns(2, gap="large")
    question = None
    with q1:
        with st.container(border=True):
            st.markdown("**🎙️ Bol Kar Poochein**")
            q_audio = st.audio_input("Question", key="query_voice", label_visibility="collapsed")
            if q_audio and st.button("Ask via Voice", type="primary"):
                question = transcribe_voice(q_audio.read())
    with q2:
        with st.container(border=True):
            st.markdown("**⌨️ Type Karke Poochein**")
            q_txt = st.text_input("Question", placeholder="e.g., Kis customer par sabse zyada udhaar baaki hai?", label_visibility="collapsed")
            if st.button("Ask AI", type="primary") and q_txt:
                question = q_txt

    if question:
        sql = text_to_sql(question)
        st.code(sql, language="sql")
        if sql.upper().startswith("SELECT"):
            st.dataframe(style_table(run_query(sql)), use_container_width=True, hide_index=True)
        else:
            st.error("Sirf SELECT queries allowed hain!")

with tab3:
    if not df_all.empty:
        left, right = st.columns(2)
        left.plotly_chart(px.bar(df_all, x="payment_type", y="amount", color="item", title="Revenue by Payment Mode"), use_container_width=True)
        right.plotly_chart(px.pie(df_all, names="payment_type", values="amount", title="Payment Share (%)", hole=0.45), use_container_width=True)
        st.markdown("#### 📋 Complete Store Ledger")
        st.dataframe(style_table(df_all), use_container_width=True, hide_index=True)
    else:
        st.info("Pehle kuch transactions add karein.")