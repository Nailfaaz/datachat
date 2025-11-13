"""
Insight Generator Module
Generates AI-powered insights and dashboard recommendations
"""

import pandas as pd
from typing import Dict, List, Any
from modules.langchain_agent import VisualizationAgent


class InsightGenerator:
    """Generates insights and analysis recommendations"""
    
    def __init__(self, agent: VisualizationAgent):
        self.agent = agent
        
    def generate_dashboard_queries(
        self, 
        df_info: Dict[str, Any], 
        num_plots: int = 5
    ) -> List[str]:
        """
        Generate queries for automatic dashboard creation
        
        Args:
            df_info: DataFrame information
            num_plots: Number of plots to generate
            
        Returns:
            List of visualization queries
        """
        
        queries = []
        
        # Add distribution plots for numeric columns
        numeric_cols = df_info.get('numeric_columns', [])
        if numeric_cols:
            queries.append(f"Show distribution of {numeric_cols[0]} as a histogram")
            
        # Add correlation heatmap if multiple numeric columns
        if len(numeric_cols) >= 2:
            queries.append("Create a correlation heatmap of all numeric columns")
            
        # Add categorical analysis
        categorical_cols = df_info.get('categorical_columns', [])
        if categorical_cols and numeric_cols:
            queries.append(f"Show {numeric_cols[0]} by {categorical_cols[0]} as a bar chart")
            
        # Add time series if datetime column exists
        datetime_cols = df_info.get('datetime_columns', [])
        if datetime_cols and numeric_cols:
            queries.append(f"Plot {numeric_cols[0]} over time as a line chart")
            
        # Add box plot for outlier detection
        if len(numeric_cols) >= 1:
            queries.append(f"Show box plot for {numeric_cols[0]} to identify outliers")
        
        # Fill remaining slots with agent suggestions
        if len(queries) < num_plots:
            remaining = num_plots - len(queries)
            suggestions = self.agent.suggest_visualizations(df_info, num_suggestions=remaining)
            queries.extend(suggestions[:remaining])
        
        return queries[:num_plots]
    
    def generate_key_insights(
        self, 
        df: pd.DataFrame,
        df_info: Dict[str, Any],
        profile_summary: str
    ) -> Dict[str, Any]:
        """
        Generate comprehensive insights about the dataset
        
        Args:
            df: The DataFrame
            df_info: DataFrame information
            profile_summary: Data profile summary
            
        Returns:
            Dictionary with various insights
        """
        
        insights = {
            'data_quality': self._analyze_data_quality(df, df_info),
            'statistical_summary': self._generate_statistical_insights(df, df_info),
            'ai_insights': self.agent.generate_insights(df_info, profile_summary),
            'recommendations': self._generate_recommendations(df, df_info)
        }
        
        return insights
    
    def _analyze_data_quality(self, df: pd.DataFrame, df_info: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze data quality issues"""
        
        quality_issues = []
        quality_score = 100
        
        # Check for missing values
        missing_pct = (df.isna().sum().sum() / (df.shape[0] * df.shape[1])) * 100
        if missing_pct > 0:
            quality_issues.append(f"Missing values: {missing_pct:.2f}% of data")
            quality_score -= min(missing_pct, 30)
        
        # Check for duplicate rows
        duplicates = df.duplicated().sum()
        if duplicates > 0:
            dup_pct = (duplicates / len(df)) * 100
            quality_issues.append(f"Duplicate rows: {duplicates} ({dup_pct:.2f}%)")
            quality_score -= min(dup_pct, 20)
        
        # Check for columns with single value
        single_value_cols = [col for col in df.columns if df[col].nunique() == 1]
        if single_value_cols:
            quality_issues.append(f"Constant columns: {', '.join(single_value_cols)}")
            quality_score -= len(single_value_cols) * 5
        
        # Check for high cardinality in categorical columns
        for col in df_info.get('categorical_columns', []):
            unique_pct = (df[col].nunique() / len(df)) * 100
            if unique_pct > 90:
                quality_issues.append(f"High cardinality in '{col}': {df[col].nunique()} unique values")
        
        return {
            'score': max(quality_score, 0),
            'issues': quality_issues,
            'status': 'Good' if quality_score > 80 else 'Fair' if quality_score > 60 else 'Poor'
        }
    
    def _generate_statistical_insights(self, df: pd.DataFrame, df_info: Dict[str, Any]) -> List[str]:
        """Generate statistical insights from the data"""
        
        insights = []
        
        # Analyze numeric columns
        numeric_cols = df_info.get('numeric_columns', [])
        for col in numeric_cols[:3]:  # Limit to first 3 numeric columns
            if col in df.columns:
                mean_val = df[col].mean()
                median_val = df[col].median()
                
                # Check for skewness
                if abs(mean_val - median_val) / (df[col].std() + 0.0001) > 0.5:
                    skew_direction = "right" if mean_val > median_val else "left"
                    insights.append(f"'{col}' shows {skew_direction}-skewed distribution")
                
                # Check for outliers using IQR method
                Q1 = df[col].quantile(0.25)
                Q3 = df[col].quantile(0.75)
                IQR = Q3 - Q1
                outliers = ((df[col] < (Q1 - 1.5 * IQR)) | (df[col] > (Q3 + 1.5 * IQR))).sum()
                if outliers > 0:
                    outlier_pct = (outliers / len(df)) * 100
                    if outlier_pct > 5:
                        insights.append(f"'{col}' has {outliers} potential outliers ({outlier_pct:.1f}%)")
        
        # Analyze categorical columns
        categorical_cols = df_info.get('categorical_columns', [])
        for col in categorical_cols[:2]:  # Limit to first 2 categorical columns
            if col in df.columns:
                top_value = df[col].mode()[0] if len(df[col].mode()) > 0 else None
                if top_value:
                    top_count = (df[col] == top_value).sum()
                    top_pct = (top_count / len(df)) * 100
                    if top_pct > 50:
                        insights.append(f"'{col}' is dominated by '{top_value}' ({top_pct:.1f}%)")
        
        return insights
    
    def _generate_recommendations(self, df: pd.DataFrame, df_info: Dict[str, Any]) -> List[str]:
        """Generate recommendations for analysis"""
        
        recommendations = []
        
        numeric_cols = df_info.get('numeric_columns', [])
        categorical_cols = df_info.get('categorical_columns', [])
        datetime_cols = df_info.get('datetime_columns', [])
        
        # Correlation analysis
        if len(numeric_cols) >= 2:
            recommendations.append("Explore correlations between numeric variables with a heatmap")
        
        # Time series analysis
        if datetime_cols and numeric_cols:
            recommendations.append("Analyze trends over time using line charts")
        
        # Categorical comparisons
        if categorical_cols and numeric_cols:
            recommendations.append("Compare numeric metrics across categories")
        
        # Outlier detection
        if numeric_cols:
            recommendations.append("Check for outliers using box plots")
        
        # Missing value analysis
        if df.isna().any().any():
            recommendations.append("Investigate patterns in missing data")
        
        return recommendations
    
    def suggest_next_questions(self, last_query: str, df_info: Dict[str, Any]) -> List[str]:
        """
        Suggest follow-up questions based on the last query
        
        Args:
            last_query: The last query executed
            df_info: DataFrame information
            
        Returns:
            List of suggested follow-up questions
        """
        
        # Use the agent to generate context-aware suggestions
        suggestions = self.agent.suggest_visualizations(df_info, num_suggestions=3)
        
        # Add some generic follow-ups
        generic_suggestions = [
            "Show me the summary statistics",
            "Are there any outliers in the data?",
            "What are the correlations between variables?"
        ]
        
        # Combine and limit
        all_suggestions = suggestions + generic_suggestions
        return all_suggestions[:5]
