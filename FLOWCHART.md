# DataChat Viz - Application Flowchart

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                          DataChat Viz                                │
│                    (Streamlit Web Application)                       │
└─────────────────────────────────────────────────────────────────────┘
```

## Main Application Flow

```
                          START
                            │
                            ▼
                   ┌────────────────┐
                   │  Load App      │
                   │  - Config      │
                   │  - CSS Styles  │
                   │  - .env vars   │
                   └────────┬───────┘
                            │
                            ▼
                   ┌────────────────┐
                   │ Initialize     │
                   │ Session State  │
                   │ - df = None    │
                   │ - agent = None │
                   │ - history = [] │
                   └────────┬───────┘
                            │
                            ▼
                   ┌────────────────┐
                   │ Display Header │
                   │ "DataChat Viz" │
                   └────────┬───────┘
                            │
                            ▼
                   ┌────────────────┐
            ┌──────┤  Sidebar:      │
            │      │  File Upload?  │
            │      └────────┬───────┘
            │               │
            │ No            │ Yes
            │               ▼
            │      ┌────────────────┐
            │      │ Load CSV File  │
            │      └────────┬───────┘
            │               │
            │               ▼
            │      ┌────────────────────────┐
            │      │  Process DataFrame     │
            │      │  ┌──────────────────┐  │
            │      │  │ DataProfiler     │  │
            │      │  │ - profile_data() │  │
            │      │  │ - infer types    │  │
            │      │  └──────────────────┘  │
            │      └────────┬───────────────┘
            │               │
            │               ▼
            │      ┌────────────────┐
            │      │ Initialize     │
            │      │ LangChain Agent│
            │      │ (OpenAI GPT)   │
            │      └────────┬───────┘
            │               │
            ▼               ▼
    ┌────────────┐  ┌─────────────┐
    │ Show       │  │ Display     │
    │ Welcome    │  │ Data Profile│
    │ Message    │  │ - Rows      │
    │            │  │ - Columns   │
    │            │  │ - Memory    │
    │            │  │ - Missing % │
    └─────┬──────┘  └──────┬──────┘
          │                │
          │                ▼
          │         ┌──────────────┐
          │         │ Data Preview │
          │         │ (First 10    │
          │         │  rows)       │
          │         └──────┬───────┘
          │                │
          └────────┬───────┘
                   │
                   ▼
          ┌────────────────┐
          │ Chat Interface │
          │ Text Input     │
          └────────┬───────┘
                   │
                   ▼
          ┌────────────────┐
     ┌────┤ User enters    │
     │    │ query?         │
     │    └────────┬───────┘
     │             │
     │ No          │ Yes
     │             ▼
     │    ┌────────────────┐
     │    │ Click Generate │
     │    │ Button         │
     │    └────────┬───────┘
     │             │
     │             ▼
     │    ┌─────────────────────────┐
     │    │   EXECUTE QUERY         │
     │    │   (execute_query())     │
     │    └────────┬────────────────┘
     │             │
     │             ▼
     │    ┌────────────────────────────┐
     │    │ Step 1: Generate Code      │
     │    │ ┌────────────────────────┐ │
     │    │ │ VisualizationAgent     │ │
     │    │ │ - Send query to GPT    │ │
     │    │ │ - Include df_info      │ │
     │    │ │ - Get Python code      │ │
     │    │ └────────────────────────┘ │
     │    └────────┬───────────────────┘
     │             │
     │             ▼
     │    ┌────────────────────────────┐
     │    │ Step 2: Execute Code       │
     │    │ ┌────────────────────────┐ │
     │    │ │ VisualizationExecutor  │ │
     │    │ │ - Sandbox environment  │ │
     │    │ │ - Run generated code   │ │
     │    │ │ - Return figure        │ │
     │    │ └────────────────────────┘ │
     │    └────────┬───────────────────┘
     │             │
     │             ▼
     │    ┌────────────────────────────┐
     │    │ Step 3: Generate Explain   │
     │    │ ┌────────────────────────┐ │
     │    │ │ VisualizationAgent     │ │
     │    │ │ - Explain the chart    │ │
     │    │ │ - Natural language     │ │
     │    │ └────────────────────────┘ │
     │    └────────┬───────────────────┘
     │             │
     │             ▼
     │    ┌────────────────────────────┐
     │    │ Store in History           │
     │    │ - Query                    │
     │    │ - Figure (matplotlib)      │
     │    │ - Explanation              │
     │    │ - Code                     │
     │    │ - Timestamp                │
     │    └────────┬───────────────────┘
     │             │
     │             ▼
     │    ┌────────────────────────────┐
     │    │ Display All Visualizations │
     │    │ (Loop through history)     │
     │    │                            │
     │    │ For each query:            │
     │    │ - Show query text          │
     │    │ - Display figure (18x10)   │
     │    │ - Show explanation         │
     │    │ - Collapsible code view    │
     │    │ - Separator line           │
     │    └────────┬───────────────────┘
     │             │
     └─────────────┘
                   │
                   ▼
                 [LOOP]
            (User can enter
             another query)
```

## Module Breakdown

### 1. **app.py** (Main Application)
```
┌─────────────────────────────────┐
│         Main Functions          │
├─────────────────────────────────┤
│ • main()                        │
│   - Entry point                 │
│   - UI layout                   │
│                                 │
│ • initialize_agent()            │
│   - Create LangChain agent      │
│   - Load OpenAI API key         │
│                                 │
│ • process_dataframe()           │
│   - Profile CSV data            │
│   - Extract metadata            │
│                                 │
│ • execute_query()               │
│   - Orchestrate generation      │
│   - Handle errors               │
│                                 │
│ • display_data_profile()        │
│   - Show metrics                │
└─────────────────────────────────┘
```

### 2. **data_profiler.py**
```
┌─────────────────────────────────┐
│       DataProfiler Class        │
├─────────────────────────────────┤
│ Input: pandas DataFrame         │
│                                 │
│ Functions:                      │
│ • profile_data()                │
│   - Analyze shape, memory       │
│   - Missing values              │
│   - Column types                │
│                                 │
│ • _infer_column_type()          │
│   - Numeric / Categorical       │
│   - DateTime / Text             │
│                                 │
│ • get_numeric_columns()         │
│ • get_categorical_columns()     │
│ • get_datetime_columns()        │
│                                 │
│ Output: Profile dictionary      │
└─────────────────────────────────┘
```

### 3. **langchain_agent.py**
```
┌──────────────────────────────────┐
│   VisualizationAgent Class       │
├──────────────────────────────────┤
│ LLM: OpenAI GPT-4o-mini          │
│                                  │
│ Functions:                       │
│ • generate_visualization_code()  │
│   Input:                         │
│   - User query (natural lang)    │
│   - DataFrame info               │
│   - Sample rows                  │
│                                  │
│   Process:                       │
│   - Create system prompt         │
│   - Include data context         │
│   - Call GPT API                 │
│   - Extract Python code          │
│                                  │
│   Output:                        │
│   - Matplotlib/Seaborn code      │
│   - Plot type                    │
│                                  │
│ • generate_explanation()         │
│   - Natural language summary     │
│   - Why chart is useful          │
│                                  │
│ • _infer_plot_type()             │
│   - Detect: bar, line, scatter   │
│   - histogram, heatmap, etc.     │
└──────────────────────────────────┘
```

### 4. **visualization_executor.py**
```
┌──────────────────────────────────┐
│  VisualizationExecutor Class     │
├──────────────────────────────────┤
│ Purpose: Safe code execution     │
│                                  │
│ Functions:                       │
│ • execute_code()                 │
│   Input:                         │
│   - Python code string           │
│   - DataFrame                    │
│                                  │
│   Process:                       │
│   - Create sandbox environment   │
│   - Provide: df, plt, sns, np    │
│   - Execute with exec()          │
│   - Capture figure               │
│   - Handle errors                │
│                                  │
│   Output:                        │
│   - Success status               │
│   - Matplotlib figure            │
│   - Error message (if any)       │
│                                  │
│ • validate_code_safety()         │
│   - Check for dangerous ops      │
│   - Block: file I/O, imports     │
│                                  │
│ • create_error_figure()          │
│   - Display error as plot        │
└──────────────────────────────────┘
```

### 5. **insight_generator.py**
```
┌──────────────────────────────────┐
│    InsightGenerator Class        │
├──────────────────────────────────┤
│ Purpose: AI-powered insights     │
│                                  │
│ Functions:                       │
│ • generate_key_insights()        │
│   - Data quality score           │
│   - Statistical summary          │
│   - AI analysis                  │
│   - Recommendations              │
│                                  │
│ • generate_dashboard_queries()   │
│   - Suggest visualizations       │
│                                  │
│ Note: Currently not used in      │
│       simplified UI              │
└──────────────────────────────────┘
```

## Data Flow Diagram

```
┌──────────┐      ┌──────────────┐      ┌─────────────────┐
│ CSV File │─────▶│ DataProfiler │─────▶│ df_info dict    │
└──────────┘      └──────────────┘      │ - columns       │
                                        │ - types         │
                                        │ - shape         │
                                        └────────┬────────┘
                                                 │
                                                 ▼
┌──────────┐      ┌──────────────────┐   ┌─────────────────┐
│ User     │─────▶│ Natural Language │──▶│ Visualization   │
│ Query    │      │ Query            │   │ Agent (GPT)     │
└──────────┘      └──────────────────┘   └────────┬────────┘
                                                   │
                                                   ▼
                                          ┌─────────────────┐
                                          │ Python Code     │
                                          │ (matplotlib)    │
                                          └────────┬────────┘
                                                   │
                                                   ▼
┌──────────┐      ┌──────────────────┐   ┌─────────────────┐
│DataFrame │─────▶│ Visualization    │──▶│ Matplotlib      │
└──────────┘      │ Executor         │   │ Figure          │
                  │ (Safe exec)      │   └────────┬────────┘
                  └──────────────────┘            │
                                                  ▼
                                         ┌─────────────────┐
                                         │ Display in      │
                                         │ Streamlit       │
                                         │ (18x10 inches)  │
                                         └─────────────────┘
```

## Session State Management

```
st.session_state
├── df: pandas.DataFrame (uploaded CSV)
├── profiler: DataProfiler instance
├── agent: VisualizationAgent instance
├── executor: VisualizationExecutor instance
├── df_info: dict (metadata)
├── insight_generator: InsightGenerator instance
└── query_history: list of dicts
    └── [
         {
           'query': str,
           'timestamp': str,
           'plot_type': str,
           'figure': matplotlib.figure.Figure,
           'explanation': str,
           'code': str
         },
         ...
        ]
```

## Key Technologies

```
┌─────────────────────────────────────────┐
│           Technology Stack              │
├─────────────────────────────────────────┤
│ Frontend:                               │
│ • Streamlit (UI Framework)              │
│ • Custom CSS (Gradient themes)          │
│                                         │
│ Backend:                                │
│ • Python 3.8+                           │
│ • Pandas (Data manipulation)            │
│ • Matplotlib/Seaborn (Visualization)    │
│                                         │
│ AI/ML:                                  │
│ • LangChain (AI Framework)              │
│ • OpenAI GPT-4o-mini (LLM)              │
│ • langchain-openai (Integration)        │
│                                         │
│ Configuration:                          │
│ • python-dotenv (Environment vars)      │
│ • .env file (API keys)                  │
└─────────────────────────────────────────┘
```

## Error Handling Flow

```
                 ┌──────────────┐
                 │ User Action  │
                 └──────┬───────┘
                        │
                        ▼
             ┌──────────────────┐
             │ Try: Execute     │
             └──────┬───────────┘
                    │
        ┌───────────┴───────────┐
        │                       │
        ▼                       ▼
    [SUCCESS]              [EXCEPTION]
        │                       │
        ▼                       ▼
┌───────────────┐    ┌──────────────────┐
│ Display       │    │ Catch Error      │
│ Visualization │    │ - Get traceback  │
└───────────────┘    │ - Log message    │
                     └────────┬─────────┘
                              │
                              ▼
                     ┌──────────────────┐
                     │ Display Error    │
                     │ - st.error()     │
                     │ - Show code      │
                     │ - Show traceback │
                     └──────────────────┘
```

## Security Sandbox

```
┌────────────────────────────────────┐
│   Code Execution Sandbox           │
├────────────────────────────────────┤
│ Allowed:                           │
│ ✓ pandas operations (df)           │
│ ✓ matplotlib plotting (plt)        │
│ ✓ seaborn visualizations (sns)     │
│ ✓ numpy calculations (np)          │
│                                    │
│ Blocked:                           │
│ ✗ import statements                │
│ ✗ file I/O (open, read, write)    │
│ ✗ system calls (os, subprocess)    │
│ ✗ eval/exec recursion              │
│ ✗ network operations               │
│ ✗ __builtins__ manipulation        │
└────────────────────────────────────┘
```
