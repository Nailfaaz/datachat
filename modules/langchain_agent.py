"""
LangChain Agent Module
Handles natural language query understanding and code generation
"""

import os
from typing import Dict, Any, Optional
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
import pandas as pd


class VisualizationAgent:
    """LangChain agent for generating visualization code from natural language"""
    
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-4o-mini", temperature: float = 0.1):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.model = model
        self.temperature = temperature
        
        # Set the API key in environment for langchain-openai
        if self.api_key:
            os.environ["OPENAI_API_KEY"] = self.api_key
            
        self.llm = ChatOpenAI(
            model=self.model,
            temperature=self.temperature
        )
        
    def generate_visualization_code(
        self, 
        query: str, 
        df_info: Dict[str, Any],
        df_head: str
    ) -> Dict[str, Any]:
        """
        Generate Python code for visualization based on natural language query
        
        Args:
            query: Natural language query from user
            df_info: Dictionary containing dataframe information (columns, types, etc.)
            df_head: String representation of df.head()
            
        Returns:
            Dictionary with 'code', 'plot_type', and 'explanation'
        """
        
        system_prompt = """You are an expert data analyst and Python programmer specialized in data visualization.
Your task is to generate Python code that creates visualizations from pandas DataFrames using Matplotlib and Seaborn.

CRITICAL RULES:
1. The DataFrame is already loaded as variable 'df' - DO NOT reload it
2. Use ONLY these libraries: pandas (as pd), matplotlib.pyplot (as plt), seaborn (as sns), numpy (as np)
3. All required imports are already done - DO NOT include import statements
4. ALWAYS create figure with: fig, ax = plt.subplots(figsize=(16, 9))
5. Use the 'ax' object for plotting (e.g., ax.plot(), ax.bar(), sns.barplot(ax=ax))
6. ALWAYS assign the result to variable 'fig'
7. DO NOT use plt.show() or fig.show()
8. DO NOT include any file I/O operations
9. Make visualizations clean, properly labeled with titles, axis labels, and legends
10. Handle missing values appropriately
11. Use appropriate color schemes and styling
12. ALWAYS call plt.tight_layout() at the end

OUTPUT FORMAT:
Return ONLY valid Python code that can be executed directly. The code should:
- Create a visualization
- Return the figure object (variable name: fig)
- Be complete and executable without modifications

EXAMPLE OUTPUT:
```python
fig, ax = plt.subplots(figsize=(16, 9))
df.groupby('category')['sales'].sum().plot(kind='bar', ax=ax, color='steelblue')
ax.set_title('Total Sales by Category', fontsize=18, fontweight='bold')
ax.set_xlabel('Category', fontsize=15)
ax.set_ylabel('Sales', fontsize=15)
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
```"""

        user_prompt = f"""Dataset Information:
- Columns: {', '.join(df_info['columns'])}
- Column Types: {df_info['column_types']}
- Shape: {df_info['shape']}
- Numeric Columns: {', '.join(df_info.get('numeric_columns', []))}
- Categorical Columns: {', '.join(df_info.get('categorical_columns', []))}
- Datetime Columns: {', '.join(df_info.get('datetime_columns', []))}

First few rows:
{df_head}

User Query: {query}

Generate Python code to create the requested visualization. Return ONLY the executable Python code, no explanations or markdown."""

        try:
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ]
            
            response = self.llm.invoke(messages)
            code = response.content.strip()
            
            # Clean up code - remove markdown code blocks if present
            if code.startswith("```python"):
                code = code[9:]
            elif code.startswith("```"):
                code = code[3:]
            if code.endswith("```"):
                code = code[:-3]
            code = code.strip()
            
            # Determine plot type from code
            plot_type = self._infer_plot_type(code)
            
            return {
                "code": code,
                "plot_type": plot_type,
                "success": True
            }
            
        except Exception as e:
            return {
                "code": None,
                "plot_type": None,
                "success": False,
                "error": str(e)
            }
    
    def _infer_plot_type(self, code: str) -> str:
        """Infer the type of plot from the generated code"""
        code_lower = code.lower()
        
        if "scatter" in code_lower:
            return "scatter"
        elif "bar" in code_lower or "barh" in code_lower:
            return "bar"
        elif "hist" in code_lower:
            return "histogram"
        elif "box" in code_lower:
            return "box"
        elif "heatmap" in code_lower:
            return "heatmap"
        elif "pie" in code_lower:
            return "pie"
        elif "line" in code_lower or "plot(" in code_lower:
            return "line"
        elif "violin" in code_lower:
            return "violin"
        else:
            return "unknown"
    
    def generate_explanation(
        self, 
        query: str, 
        df_info: Dict[str, Any],
        plot_type: str
    ) -> str:
        """
        Generate a natural language explanation of the visualization
        
        Args:
            query: Original user query
            df_info: DataFrame information
            plot_type: Type of plot created
            
        Returns:
            Natural language explanation
        """
        
        system_prompt = """You are a data analyst explaining visualizations to non-technical users.
Generate a brief, clear explanation (2-4 sentences) of what the visualization shows.
Focus on insights and patterns, not technical details."""

        user_prompt = f"""The user asked: "{query}"

A {plot_type} chart was created from a dataset with:
- {df_info['shape'][0]} rows and {df_info['shape'][1]} columns
- Columns: {', '.join(df_info['columns'][:5])}{'...' if len(df_info['columns']) > 5 else ''}

Provide a brief explanation of what this visualization shows and why it's useful for answering the user's question."""

        try:
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ]
            
            response = self.llm.invoke(messages)
            return response.content.strip()
            
        except Exception as e:
            return f"Visualization created successfully for: {query}"
    
    def suggest_visualizations(self, df_info: Dict[str, Any], num_suggestions: int = 5) -> list:
        """
        Suggest relevant visualizations for the dataset
        
        Args:
            df_info: DataFrame information
            num_suggestions: Number of suggestions to generate
            
        Returns:
            List of suggested queries/visualizations
        """
        
        system_prompt = f"""You are a data analyst suggesting useful visualizations for a dataset.
Suggest {num_suggestions} specific, actionable visualization queries that would provide valuable insights.

Rules:
- Suggest diverse types of visualizations
- Reference actual column names from the dataset
- Make suggestions specific and executable
- Focus on potentially interesting patterns or relationships
- Format each suggestion as a clear, natural language query"""

        user_prompt = f"""Dataset Information:
- Shape: {df_info['shape'][0]} rows × {df_info['shape'][1]} columns
- Columns: {', '.join(df_info['columns'])}
- Numeric Columns: {', '.join(df_info.get('numeric_columns', []))}
- Categorical Columns: {', '.join(df_info.get('categorical_columns', []))}
- Datetime Columns: {', '.join(df_info.get('datetime_columns', []))}

Suggest {num_suggestions} visualization queries that would be most insightful for this dataset.
Return only the queries, one per line, no numbering or extra text."""

        try:
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ]
            
            response = self.llm.invoke(messages)
            suggestions = [s.strip() for s in response.content.strip().split('\n') if s.strip()]
            
            # Remove numbering if present
            suggestions = [s.lstrip('0123456789.-) ') for s in suggestions]
            
            return suggestions[:num_suggestions]
            
        except Exception as e:
            return [
                "Show distribution of numeric columns",
                "Compare categories with bar charts",
                "Create a correlation heatmap",
                "Plot time series trends",
                "Analyze top values"
            ]
    
    def generate_insights(self, df_info: Dict[str, Any], profile_summary: str) -> str:
        """
        Generate key insights about the dataset
        
        Args:
            df_info: DataFrame information
            profile_summary: Data profile summary
            
        Returns:
            Natural language insights
        """
        
        system_prompt = """You are a data analyst providing insights about a dataset.
Generate 3-5 key observations about the dataset that would be valuable for analysis.
Focus on data quality, interesting patterns, and potential areas for investigation."""

        user_prompt = f"""Dataset Profile:
{profile_summary}

Columns: {', '.join(df_info['columns'])}
Numeric Columns: {', '.join(df_info.get('numeric_columns', []))}
Categorical Columns: {', '.join(df_info.get('categorical_columns', []))}

Provide 3-5 key insights or observations about this dataset. Format as bullet points."""

        try:
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ]
            
            response = self.llm.invoke(messages)
            return response.content.strip()
            
        except Exception as e:
            return "Dataset loaded successfully. Ready for analysis."
