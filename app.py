"""
DataChat Viz - Main Streamlit Application
Upload CSV, ask questions in natural language, get smart visualizations
"""

import streamlit as st
import pandas as pd
from dotenv import load_dotenv
import os
from datetime import datetime

from modules.data_profiler import DataProfiler
from modules.langchain_agent import VisualizationAgent
from modules.visualization_executor import VisualizationExecutor
from modules.insight_generator import InsightGenerator

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="DataChat Viz",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS - Enhanced Modern UI
st.markdown("""
<style>
    /* Main container styling */
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        background-attachment: fixed;
    }
    
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        background: rgba(255, 255, 255, 0.95);
        border-radius: 20px;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
        backdrop-filter: blur(10px);
        max-width: 100%;
    }
    
    /* Header styling */
    .main-header {
        font-size: 3.5rem;
        font-weight: 800;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 0.5rem;
        letter-spacing: -1px;
    }
    
    .sub-header {
        text-align: center;
        color: #6b7280;
        margin-bottom: 2rem;
        font-size: 1.1rem;
        font-weight: 400;
    }
    
    /* Metric cards */
    [data-testid="stMetricValue"] {
        font-size: 2rem;
        font-weight: 700;
        color: #667eea;
    }
    
    [data-testid="stMetricLabel"] {
        font-size: 1rem;
        color: #6b7280;
        font-weight: 500;
    }
    
    [data-testid="metric-container"] {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.08) 0%, rgba(118, 75, 162, 0.08) 100%);
        padding: 1.5rem;
        border-radius: 15px;
        border: 1px solid rgba(102, 126, 234, 0.2);
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
        backdrop-filter: blur(10px);
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.6rem 1.5rem;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 4px 6px rgba(102, 126, 234, 0.3);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(102, 126, 234, 0.4);
    }
    
    /* Input fields */
    .stTextInput > div > div > input {
        border-radius: 10px;
        border: 2px solid #e5e7eb;
        padding: 0.6rem;
        transition: all 0.3s ease;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
    }
    
    /* File uploader */
    .stFileUploader {
        background: linear-gradient(135deg, #667eea10 0%, #764ba210 100%);
        border-radius: 15px;
        padding: 1.5rem;
        border: 2px dashed #667eea;
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
        background: transparent;
        padding: 0.5rem 0;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.08) 0%, rgba(118, 75, 162, 0.08) 100%);
        border-radius: 12px;
        padding: 0.8rem 2rem;
        font-weight: 600;
        border: 1px solid rgba(102, 126, 234, 0.2);
        transition: all 0.3s ease;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.15) 0%, rgba(118, 75, 162, 0.15) 100%);
        transform: translateY(-2px);
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: white !important;
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
        transform: translateY(-2px);
    }
    
    /* Dataframe */
    .stDataFrame {
        border-radius: 15px;
        overflow: hidden;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
    }
    
    /* Full width for plots */
    .stPlot {
        width: 100%;
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background: linear-gradient(135deg, #667eea10 0%, #764ba210 100%);
        border-radius: 10px;
        font-weight: 600;
        border: 1px solid rgba(102, 126, 234, 0.2);
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
    }
    
    [data-testid="stSidebar"] .stMarkdown {
        color: white;
    }
    
    [data-testid="stSidebar"] h1, 
    [data-testid="stSidebar"] h2, 
    [data-testid="stSidebar"] h3 {
        color: white;
    }
    
    /* File uploader */
    [data-testid="stFileUploader"] {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.05) 0%, rgba(118, 75, 162, 0.05) 100%);
        border: 2px dashed #667eea;
        border-radius: 15px;
        padding: 2rem;
        transition: all 0.3s ease;
    }
    
    [data-testid="stFileUploader"]:hover {
        border-color: #764ba2;
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
        transform: scale(1.01);
    }
    
    /* Success/Info/Warning boxes */
    .stSuccess {
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.08) 0%, rgba(5, 150, 105, 0.08) 100%);
        border-left: 4px solid #10b981;
        border-radius: 10px;
    }
    
    .stInfo {
        background: linear-gradient(135deg, rgba(59, 130, 246, 0.08) 0%, rgba(37, 99, 235, 0.08) 100%);
        border-left: 4px solid #3b82f6;
        border-radius: 10px;
        padding: 1rem;
    }
    
    .stWarning {
        background: linear-gradient(135deg, rgba(245, 158, 11, 0.08) 0%, rgba(217, 119, 6, 0.08) 100%);
        border-left: 4px solid #f59e0b;
        border-radius: 10px;
        padding: 1rem;
    }
    
    /* Progress bar */
    .stProgress > div > div > div {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    
    /* Query history */
    .query-history {
        background: linear-gradient(135deg, #667eea10 0%, #764ba210 100%);
        padding: 0.8rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        cursor: pointer;
        border: 1px solid rgba(102, 126, 234, 0.2);
        transition: all 0.3s ease;
    }
    
    .query-history:hover {
        transform: translateX(5px);
        box-shadow: 0 4px 6px rgba(102, 126, 234, 0.2);
        border-color: #667eea;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Smooth animations */
    * {
        transition: all 0.2s ease;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'df' not in st.session_state:
    st.session_state.df = None
if 'profiler' not in st.session_state:
    st.session_state.profiler = None
if 'agent' not in st.session_state:
    st.session_state.agent = None
if 'executor' not in st.session_state:
    st.session_state.executor = VisualizationExecutor()
if 'query_history' not in st.session_state:
    st.session_state.query_history = []
if 'df_info' not in st.session_state:
    st.session_state.df_info = None
if 'insight_generator' not in st.session_state:
    st.session_state.insight_generator = None


def initialize_agent():
    """Initialize the LangChain agent"""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        st.error("⚠️ OpenAI API key not found. Please set OPENAI_API_KEY in .env file")
        st.info("Create a `.env` file in the project root with: `OPENAI_API_KEY=your_key_here`")
        st.stop()
    
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    temperature = float(os.getenv("LLM_TEMPERATURE", "0.1"))
    
    st.session_state.agent = VisualizationAgent(api_key=api_key, model=model, temperature=temperature)
    st.session_state.insight_generator = InsightGenerator(st.session_state.agent)


def process_dataframe(df: pd.DataFrame):
    """Process uploaded dataframe"""
    st.session_state.df = df
    st.session_state.profiler = DataProfiler(df)
    profile = st.session_state.profiler.profile_data()
    
    # Create df_info dictionary
    st.session_state.df_info = {
        'columns': df.columns.tolist(),
        'column_types': {col: str(df[col].dtype) for col in df.columns},
        'shape': df.shape,
        'numeric_columns': st.session_state.profiler.get_numeric_columns(),
        'categorical_columns': st.session_state.profiler.get_categorical_columns(),
        'datetime_columns': st.session_state.profiler.get_datetime_columns()
    }
    
    return profile


def display_data_profile(profile):
    """Display data profiling information"""
    st.markdown("""
        <h3 style="
            color: #667eea;
            font-weight: 700;
            margin-top: 2rem;
            margin-bottom: 1rem;
            display: flex;
            align-items: center;
        ">
            Data Profile
        </h3>
    """, unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Rows", f"{profile['shape']['rows']:,}")
    with col2:
        st.metric("Columns", profile['shape']['columns'])
    with col3:
        st.metric("Memory", profile['memory_usage']['total'])
    with col4:
        missing_pct = profile['missing_values']['percentage_missing']
        st.metric("Missing Data", f"{missing_pct:.1f}%")


def execute_query(query: str):
    """Execute a natural language query"""
    if st.session_state.df is None or st.session_state.agent is None:
        st.error("Please upload a CSV file first")
        return
    
    with st.spinner("Understanding your question..."):
        # Generate code
        df_head = st.session_state.df.head(10).to_string()
        result = st.session_state.agent.generate_visualization_code(
            query=query,
            df_info=st.session_state.df_info,
            df_head=df_head
        )
        
        if not result['success']:
            st.error(f"Failed to generate visualization: {result.get('error', 'Unknown error')}")
            return
        
        code = result['code']
        plot_type = result['plot_type']
    
    with st.spinner("Creating visualization..."):
        # Execute code
        exec_result = st.session_state.executor.execute_code(code, st.session_state.df)
        
        if not exec_result['success']:
            st.error(f"Error executing code: {exec_result['error']}")
            with st.expander("View Generated Code"):
                st.code(code, language='python')
            if 'traceback' in exec_result:
                with st.expander("Debug Information"):
                    st.code(exec_result['traceback'])
            return
        
        fig = exec_result['figure']
    
    with st.spinner("Generating explanation..."):
        # Generate explanation
        explanation = st.session_state.agent.generate_explanation(
            query=query,
            df_info=st.session_state.df_info,
            plot_type=plot_type
        )
    
    # Add to history with figure
    st.session_state.query_history.insert(0, {
        'query': query,
        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        'plot_type': plot_type,
        'figure': fig,
        'explanation': explanation,
        'code': code
    })
    
    # Display all visualizations from history
    st.markdown("---")
    st.subheader("Visualizations")
    
    for idx, item in enumerate(st.session_state.query_history):
        st.markdown(f"**Query {len(st.session_state.query_history) - idx}:** {item['query']}")
        
        # Display figure at full width
        fig = item['figure']
        fig.set_size_inches(18, 10)
        st.pyplot(fig, use_container_width=True)
        
        st.caption(f"**Explanation:** {item['explanation']}")
        
        with st.expander("View Code"):
            st.code(item['code'], language='python')
        
        if idx < len(st.session_state.query_history) - 1:
            st.markdown("---")


def generate_auto_dashboard():
    """Generate automatic dashboard"""
    if st.session_state.df is None or st.session_state.insight_generator is None:
        st.error("Please upload a CSV file first")
        return
    
    st.subheader("🎯 Auto-Generated Dashboard")
    
    with st.spinner("Generating dashboard visualizations..."):
        # Get suggested queries
        queries = st.session_state.insight_generator.generate_dashboard_queries(
            st.session_state.df_info,
            num_plots=4
        )
        
        # Create grid layout
        cols = st.columns(2)
        
        for idx, query in enumerate(queries):
            with cols[idx % 2]:
                st.markdown(f"**{query}**")
                
                # Generate and execute visualization
                df_head = st.session_state.df.head(10).to_string()
                result = st.session_state.agent.generate_visualization_code(
                    query=query,
                    df_info=st.session_state.df_info,
                    df_head=df_head
                )
                
                if result['success']:
                    exec_result = st.session_state.executor.execute_code(
                        result['code'], 
                        st.session_state.df
                    )
                    
                    if exec_result['success']:
                        fig = exec_result['figure']
                        st.pyplot(fig)
                    else:
                        st.warning(f"Could not create: {query}")
                else:
                    st.warning(f"Could not generate: {query}")
                
                st.markdown("---")


def main():
    """Main application"""
    
    # Header with enhanced styling
    st.markdown("""
        <div style="text-align: center; padding: 2rem 0 1rem 0;">
            <h1 style="
                font-size: 3.5rem;
                font-weight: 800;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                margin-bottom: 0.5rem;
                text-shadow: 0 4px 6px rgba(102, 126, 234, 0.3);
            ">
                DataChat Viz
            </h1>
            <p style="
                font-size: 1.3rem;
                color: #666;
                font-weight: 300;
                margin-top: 0;
            ">
                Upload a CSV, speak in natural language, get smart visualizations
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    # Initialize agent
    if st.session_state.agent is None:
        initialize_agent()
    
    # Sidebar
    with st.sidebar:
        st.header("Data Upload")
        
        uploaded_file = st.file_uploader(
            "Choose a CSV file",
            type=['csv'],
            help="Upload a CSV file to start analyzing"
        )
        
        if uploaded_file is not None:
            try:
                df = pd.read_csv(uploaded_file)
                
                if st.session_state.df is None or not df.equals(st.session_state.df):
                    profile = process_dataframe(df)
                    st.success(f"Loaded {len(df)} rows × {len(df.columns)} columns")
                
            except Exception as e:
                st.error(f"Error loading CSV: {str(e)}")
                return
        
        # Settings
        st.markdown("---")
        st.header("Settings")
        
        show_data_preview = st.checkbox("Show data preview", value=True)
        show_profile = st.checkbox("Show data profile", value=True)
    
    # Main content area
    if st.session_state.df is None:
        st.info("Upload a CSV file from the sidebar to get started!")
        
        # Show example queries
        st.subheader("Example Queries")
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("""
            - Show revenue by month as a line chart
            - Plot a correlation heatmap of numeric columns
            - Which category has the highest sales?
            - Create a bar chart of top 10 products
            """)
        
        with col2:
            st.markdown("""
            - Show distribution of customer ages
            - Plot sales by region as a pie chart
            - Compare profit margins across categories
            - Show box plot to identify outliers
            """)
        
        return
    
    # Data loaded - show interface
    if show_data_preview:
        st.subheader("Data Preview")
        st.dataframe(st.session_state.df.head(10), use_container_width=True)
    
    if show_profile:
        display_data_profile(st.session_state.profiler.profile)
    
    # Chat interface
    st.markdown("---")
    st.subheader("Ask a Question")
    
    query = st.text_input(
        "What would you like to visualize?",
        placeholder="e.g., Show revenue by month as a line chart",
        key="query_input"
    )
    
    if st.button("Generate", type="primary"):
        if query:
            execute_query(query)
        else:
            st.warning("Please enter a query")


if __name__ == "__main__":
    main()
