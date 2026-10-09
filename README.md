# DataChat Viz 📊

> Upload a CSV, speak in natural language, get smart visualizations, analysis, and auto dashboards.

## Features

### MVP Features ✅
- **CSV Upload & Data Preview**: Upload local CSV files and view data structure
- **Data Profiling**: Automatic summary statistics, type inference, and data quality checks
- **Natural Language Queries**: Ask questions in plain English and get visualizations
- **Smart Visualizations**: Automatic chart generation (line, bar, scatter, histogram, box plots, heatmaps)
- **AI Explanations**: Get natural language descriptions of your visualizations

### Advanced Features ⭐
- **Auto Dashboard Generator**: Automatically create comprehensive dashboards
- **Query History**: Track and reuse past queries
- **Insight Generator**: AI-powered insights and suggested next questions

### Planned
- **Multi-CSV Support**: Join and analyze multiple datasets
- **Simple Forecasting**: Time-series predictions

## Installation

1. Clone the repository:
```bash
git clone https://github.com/Nailfaaz/datachat.git
cd datachat
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env and add your OpenAI API key
```

## Usage

Run the Streamlit app:
```bash
streamlit run app.py
```

Then open your browser to `http://localhost:8501`

## Example Queries

- "Show revenue by month as a line chart"
- "Plot a correlation heatmap of all numeric columns"
- "Which product category has the highest profit margin?"
- "Create a bar chart comparing sales across regions"
- "Show the distribution of customer ages"
- "Generate a dashboard for this dataset"

## Tech Stack

- **Backend**: Python, LangChain, Pandas
- **Visualization**: Matplotlib, Plotly, Seaborn
- **Frontend**: Streamlit
- **AI Model**: OpenAI GPT-4o-mini (configurable)

## Project Structure

```
datachat/
├── app.py                      # Main Streamlit application
├── modules/
│   ├── data_profiler.py        # Data profiling and analysis
│   ├── langchain_agent.py      # LangChain agent for code generation
│   ├── visualization_executor.py # Visualization execution
│   └── insight_generator.py    # Insight generation
├── requirements.txt
├── .env.example
└── README.md
```

## License

MIT
