# =============================================================
# QueryMind — Natural Language to SQL Engine
# File: app.py
# Run: streamlit run app.py
# =============================================================

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os, json
from src.sql_engine import SQLEngine
from src.db_loader import load_sample_mysql_db

def auto_chart(df: pd.DataFrame, question: str):
    """
    Automatically pick the best chart type based on data shape and question.
    Time series → line, category comparison → bar, single value → indicator.
    """
    if df is None or df.empty or len(df.columns) < 2:
        return None

    cols     = df.columns.tolist()
    num_cols = df.select_dtypes(include='number').columns.tolist()
    str_cols = df.select_dtypes(include='object').columns.tolist()

    q_lower = question.lower()

    try:
        # Time series detection
        time_kws = ['month', 'year', 'date', 'week', 'trend', 'time', 'daily']
        if any(k in q_lower for k in time_kws) and len(num_cols) >= 1:
            x_col = str_cols[0] if str_cols else cols[0]
            y_col = num_cols[0]
            fig   = px.line(df, x=x_col, y=y_col,
                            title=f"{y_col} over {x_col}",
                            markers=True,
                            template='plotly_dark')
            fig.update_layout(plot_bgcolor='#0d1117', paper_bgcolor='#0d1117')
            return fig

        # Top N / ranking → horizontal bar
        rank_kws = ['top', 'best', 'highest', 'most', 'lowest', 'worst', 'ranking']
        if any(k in q_lower for k in rank_kws) and str_cols and num_cols:
            fig = px.bar(df, x=num_cols[0], y=str_cols[0],
                         orientation='h',
                         title=f"{num_cols[0]} by {str_cols[0]}",
                         template='plotly_dark',
                         color=num_cols[0],
                         color_continuous_scale='Blues')
            fig.update_layout(plot_bgcolor='#0d1117', paper_bgcolor='#0d1117',
                              yaxis={'categoryorder': 'total ascending'})
            return fig

        # Distribution / breakdown → pie
        dist_kws = ['breakdown', 'distribution', 'share', 'percentage', 'status']
        if any(k in q_lower for k in dist_kws) and str_cols and num_cols:
            fig = px.pie(df, names=str_cols[0], values=num_cols[0],
                         title=f"Distribution of {str_cols[0]}",
                         template='plotly_dark')
            fig.update_layout(paper_bgcolor='#0d1117')
            return fig

        # Default → vertical bar
        if str_cols and num_cols:
            fig = px.bar(df.head(20), x=str_cols[0], y=num_cols[0],
                         title=f"{num_cols[0]} by {str_cols[0]}",
                         template='plotly_dark',
                         color=num_cols[0],
                         color_continuous_scale='Viridis')
            fig.update_layout(plot_bgcolor='#0d1117', paper_bgcolor='#0d1117')
            return fig

    except Exception:
        pass

    return None

# ── Page config ───────────────────────────────────────────────
st.set_page_config(
    page_title="QueryMind — NL to SQL",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
.main-header {
    background: linear-gradient(135deg, #0d1b2a 0%, #1b263b 50%, #415a77 100%);
    padding: 2rem;
    border-radius: 12px;
    margin-bottom: 2rem;
    text-align: center;
}
.main-header h1 { color: #e0e8f0; font-size: 2.2rem; margin: 0; }
.main-header p  { color: #a0b8d0; margin: 0.5rem 0 0; }
.sql-box {
    background: #0d1117;
    border: 1px solid #30363d;
    border-radius: 8px;
    padding: 1rem;
    font-family: monospace;
    font-size: 0.9rem;
    color: #79c0ff;
    margin: 0.5rem 0;
    white-space: pre-wrap;
}
.thought-box {
    background: #1a1a2e;
    border-left: 3px solid #9c27b0;
    padding: 0.8rem;
    border-radius: 0 8px 8px 0;
    font-size: 0.85rem;
    color: #c0a0e0;
    margin: 0.5rem 0;
}
.query-hist {
    background: #1e2a1e;
    border: 1px solid #2a4a2a;
    border-radius: 8px;
    padding: 0.6rem 0.8rem;
    font-size: 0.82rem;
    color: #90c090;
    margin: 0.2rem 0;
    cursor: pointer;
}
.metric-big {
    background: #1e1e2e;
    border: 1px solid #2a2a4a;
    border-radius: 10px;
    padding: 1.2rem;
    text-align: center;
}
.stButton > button {
    background: #1a3a6b;
    color: white;
    border: none;
    border-radius: 8px;
    font-weight: 500;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="main-header">
    <h1>🧠 QueryMind</h1>
    <p>Ask questions in plain English — get SQL, results, and charts instantly</p>
</div>
""", unsafe_allow_html=True)

# ── Session state ─────────────────────────────────────────────
if 'engine'  not in st.session_state: st.session_state.engine  = None
if 'db_config' not in st.session_state: st.session_state.db_config = None
if 'history' not in st.session_state: st.session_state.history = []
if 'schema'  not in st.session_state: st.session_state.schema  = ""

# ── Sidebar ───────────────────────────────────────────────────
with st.sidebar:
    st.header("⚙️ Setup")

    api_key = st.text_input(
        "Groq API Key",
        type="password",
        help="Free from: console.groq.com"
    )

    st.subheader("🗄️ MySQL Settings")
    pg_host = st.text_input("Host", value="localhost")
    pg_port = st.text_input("Port", value="3306")
    pg_user = st.text_input("Username", value="root")
    pg_password = st.text_input("Password", type="password")
    pg_dbname = st.text_input("Database", value="ecommercedb")

    if st.button("🌱 Create/Load Sample Data"):
        if not pg_password:
            st.warning("Please enter your MySQL password.")
        else:
            with st.spinner(f"Creating database '{pg_dbname}' and loading data..."):
                try:
                    load_sample_mysql_db(pg_host, pg_port, pg_user, pg_password, pg_dbname)
                    st.success(f"✅ Sample data loaded into '{pg_dbname}'!")
                except Exception as e:
                    st.error(f"Failed to create DB: {str(e)}")

    if api_key and pg_host and pg_user and pg_password and pg_dbname:
        if st.button("🚀 Initialize QueryMind", use_container_width=True):
            with st.spinner("Connecting to MySQL and setting up AI engine..."):
                try:
                    db_config = {
                        "host": pg_host,
                        "port": pg_port,
                        "user": pg_user,
                        "password": pg_password,
                        "database": pg_dbname
                    }
                    st.session_state.db_config = db_config

                    engine = SQLEngine(
                        api_key=api_key,
                        db_config=db_config
                    )
                    st.session_state.engine = engine
                    st.session_state.schema = engine.get_schema_description()
                    st.success("✅ QueryMind ready!")

                except Exception as e:
                    st.error(f"Error: {str(e)}")

    st.divider()

    # Schema viewer
    if st.session_state.schema:
        with st.expander("📋 Database Schema", expanded=False):
            st.code(st.session_state.schema, language="sql")

    # Query history
    if st.session_state.history:
        st.subheader("🕐 Query History")
        for item in reversed(st.session_state.history[-5:]):
            st.markdown(
                f'<div class="query-hist">💬 {item["question"][:50]}...</div>',
                unsafe_allow_html=True
            )

# ── Main area ─────────────────────────────────────────────────
if not st.session_state.engine:
    col1, col2, col3 = st.columns(3)
    for col, num, title, desc in [
        (col1, "1", "🔑 Add API Key", "Enter Groq API key in sidebar"),
        (col2, "2", "🗄️ Connect DB", "Enter your MySQL credentials"),
        (col3, "3", "🚀 Initialize", "Click Initialize QueryMind"),
    ]:
        with col:
            st.markdown(f"""
            <div class="metric-big">
                <h2>{num}</h2>
                <strong>{title}</strong><br>
                <small style="color:#888">{desc}</small>
            </div>""", unsafe_allow_html=True)

    st.info("👈 Set up QueryMind in the sidebar to start querying your data")

    # Show sample questions
    st.subheader("💡 What you can ask:")
    samples = [
        "Show me top 10 customers by total order value",
        "Which product category has the most sales this month?",
        "What is the average delivery time by city?",
        "How many orders were cancelled last quarter?",
        "Show monthly revenue trend for 2023",
        "Which sellers have the highest rating?",
    ]
    for s in samples:
        st.markdown(f"- *{s}*")

else:
    # ── Query input ───────────────────────────────────────────
    st.subheader("💬 Ask a Question")

    col_q, col_btn = st.columns([5, 1])
    with col_q:
        question = st.text_input(
            "Question",
            placeholder="e.g. Show me top 10 customers by total order value",
            label_visibility="collapsed"
        )
    with col_btn:
        run_btn = st.button("Run ▶", use_container_width=True)

    # Quick question buttons
    quick = [
        "Top 10 customers by revenue",
        "Monthly sales trend",
        "Best selling categories",
        "Average order value by city",
        "Orders by status breakdown",
        "Top 5 sellers by rating"
    ]
    st.markdown("**Quick queries:**")
    qcols = st.columns(3)
    for i, q in enumerate(quick):
        with qcols[i % 3]:
            if st.button(q, key=f"q_{i}", use_container_width=True):
                question = q
                run_btn  = True

    # ── Process query ─────────────────────────────────────────
    if run_btn and question:
        with st.spinner("Generating SQL and fetching results..."):
            result = st.session_state.engine.query(question)

        if result['success']:
            # Save to history
            st.session_state.history.append({
                'question': question,
                'sql':      result['sql'],
                'rows':     len(result['data']) if result['data'] is not None else 0
            })

            # ── Show results ──────────────────────────────────
            st.divider()

            # Tabs for output
            tab1, tab2, tab3 = st.tabs(["📊 Results & Chart", "🔍 SQL Query", "🧠 AI Reasoning"])

            with tab1:
                if result['data'] is not None and len(result['data']) > 0:
                    df = pd.DataFrame(result['data'], columns=result['columns'])

                    # Summary metrics
                    c1, c2, c3 = st.columns(3)
                    c1.metric("Rows returned", len(df))
                    c2.metric("Columns", len(df.columns))
                    c3.metric("Query time", f"{result.get('time_ms', 0):.0f}ms")

                    # Auto chart
                    chart = auto_chart(df, question)
                    if chart:
                        st.plotly_chart(chart, use_container_width=True)

                    # Data table
                    st.dataframe(df, use_container_width=True, height=300)

                    # Download
                    csv = df.to_csv(index=False)
                    st.download_button(
                        "⬇️ Download CSV",
                        csv,
                        "querymind_results.csv",
                        "text/csv"
                    )
                else:
                    st.info("Query returned no results.")

            with tab2:
                st.markdown("**Generated SQL:**")
                st.markdown(
                    f'<div class="sql-box">{result["sql"]}</div>',
                    unsafe_allow_html=True
                )
                if result.get('retried'):
                    st.caption("⚠️ Query was auto-corrected after initial error")

            with tab3:
                if result.get('reasoning'):
                    st.markdown(
                        f'<div class="thought-box">🤔 {result["reasoning"]}</div>',
                        unsafe_allow_html=True
                    )
                st.caption(f"Schema used: {len(st.session_state.schema)} chars")

        else:
            st.error(f"❌ {result['error']}")
            if result.get('sql'):
                st.code(result['sql'], language='sql')

