"""
Data Profiler Module
Handles CSV analysis, type inference, and summary statistics
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any


class DataProfiler:
    """Profiles uploaded CSV data and generates summary statistics"""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.profile = None
        
    def profile_data(self) -> Dict[str, Any]:
        """Generate comprehensive data profile"""
        profile = {
            "shape": {
                "rows": len(self.df),
                "columns": len(self.df.columns)
            },
            "columns": self._profile_columns(),
            "missing_values": self._analyze_missing_values(),
            "memory_usage": self._get_memory_usage(),
            "summary_stats": self._generate_summary_stats()
        }
        
        self.profile = profile
        return profile
    
    def _profile_columns(self) -> List[Dict[str, Any]]:
        """Profile each column with type inference and statistics"""
        columns_info = []
        
        for col in self.df.columns:
            col_data = self.df[col]
            col_info = {
                "name": col,
                "dtype": str(col_data.dtype),
                "inferred_type": self._infer_column_type(col_data),
                "non_null_count": col_data.notna().sum(),
                "null_count": col_data.isna().sum(),
                "null_percentage": (col_data.isna().sum() / len(col_data)) * 100,
                "unique_count": col_data.nunique(),
                "unique_percentage": (col_data.nunique() / len(col_data)) * 100
            }
            
            # Add specific stats based on type
            if col_info["inferred_type"] == "numeric":
                col_info["stats"] = self._get_numeric_stats(col_data)
            elif col_info["inferred_type"] == "categorical":
                col_info["stats"] = self._get_categorical_stats(col_data)
            elif col_info["inferred_type"] == "datetime":
                col_info["stats"] = self._get_datetime_stats(col_data)
            
            columns_info.append(col_info)
        
        return columns_info
    
    def _infer_column_type(self, series: pd.Series) -> str:
        """Infer the semantic type of a column"""
        # Check if already datetime
        if pd.api.types.is_datetime64_any_dtype(series):
            return "datetime"
        
        # Try to convert to datetime
        try:
            pd.to_datetime(series.dropna(), errors='raise')
            return "datetime"
        except (ValueError, TypeError):
            pass
        
        # Check if numeric
        if pd.api.types.is_numeric_dtype(series):
            return "numeric"
        
        # Check if boolean
        if pd.api.types.is_bool_dtype(series):
            return "boolean"
        
        # Check if categorical (less than 50% unique values and reasonable cardinality)
        unique_ratio = series.nunique() / len(series)
        if unique_ratio < 0.5 and series.nunique() < 100:
            return "categorical"
        
        # Default to text
        return "text"
    
    def _get_numeric_stats(self, series: pd.Series) -> Dict[str, Any]:
        """Get statistics for numeric columns"""
        return {
            "mean": float(series.mean()) if not series.isna().all() else None,
            "median": float(series.median()) if not series.isna().all() else None,
            "std": float(series.std()) if not series.isna().all() else None,
            "min": float(series.min()) if not series.isna().all() else None,
            "max": float(series.max()) if not series.isna().all() else None,
            "q25": float(series.quantile(0.25)) if not series.isna().all() else None,
            "q75": float(series.quantile(0.75)) if not series.isna().all() else None
        }
    
    def _get_categorical_stats(self, series: pd.Series) -> Dict[str, Any]:
        """Get statistics for categorical columns"""
        value_counts = series.value_counts().head(10)
        return {
            "top_values": value_counts.to_dict(),
            "most_common": str(value_counts.index[0]) if len(value_counts) > 0 else None,
            "most_common_count": int(value_counts.iloc[0]) if len(value_counts) > 0 else None
        }
    
    def _get_datetime_stats(self, series: pd.Series) -> Dict[str, Any]:
        """Get statistics for datetime columns"""
        try:
            dt_series = pd.to_datetime(series, errors='coerce')
            return {
                "min_date": str(dt_series.min()) if not dt_series.isna().all() else None,
                "max_date": str(dt_series.max()) if not dt_series.isna().all() else None,
                "date_range_days": (dt_series.max() - dt_series.min()).days if not dt_series.isna().all() else None
            }
        except:
            return {}
    
    def _analyze_missing_values(self) -> Dict[str, Any]:
        """Analyze missing values in the dataset"""
        total_cells = self.df.shape[0] * self.df.shape[1]
        missing_cells = self.df.isna().sum().sum()
        
        return {
            "total_missing": int(missing_cells),
            "percentage_missing": (missing_cells / total_cells) * 100,
            "columns_with_missing": self.df.columns[self.df.isna().any()].tolist()
        }
    
    def _get_memory_usage(self) -> Dict[str, str]:
        """Get memory usage information"""
        memory_bytes = self.df.memory_usage(deep=True).sum()
        
        if memory_bytes < 1024:
            memory_str = f"{memory_bytes} bytes"
        elif memory_bytes < 1024 ** 2:
            memory_str = f"{memory_bytes / 1024:.2f} KB"
        elif memory_bytes < 1024 ** 3:
            memory_str = f"{memory_bytes / (1024 ** 2):.2f} MB"
        else:
            memory_str = f"{memory_bytes / (1024 ** 3):.2f} GB"
        
        return {
            "total": memory_str,
            "bytes": int(memory_bytes)
        }
    
    def _generate_summary_stats(self) -> pd.DataFrame:
        """Generate summary statistics using pandas describe"""
        return self.df.describe(include='all')
    
    def get_numeric_columns(self) -> List[str]:
        """Get list of numeric column names"""
        if self.profile is None:
            self.profile_data()
        
        return [col["name"] for col in self.profile["columns"] 
                if col["inferred_type"] == "numeric"]
    
    def get_categorical_columns(self) -> List[str]:
        """Get list of categorical column names"""
        if self.profile is None:
            self.profile_data()
        
        return [col["name"] for col in self.profile["columns"] 
                if col["inferred_type"] == "categorical"]
    
    def get_datetime_columns(self) -> List[str]:
        """Get list of datetime column names"""
        if self.profile is None:
            self.profile_data()
        
        return [col["name"] for col in self.profile["columns"] 
                if col["inferred_type"] == "datetime"]
    
    def get_column_info(self, column_name: str) -> Dict[str, Any]:
        """Get detailed information about a specific column"""
        if self.profile is None:
            self.profile_data()
        
        for col in self.profile["columns"]:
            if col["name"] == column_name:
                return col
        
        return None
    
    def generate_profile_summary(self) -> str:
        """Generate a human-readable summary of the data profile"""
        if self.profile is None:
            self.profile_data()
        
        summary = f"""
Dataset Profile Summary:
- Shape: {self.profile['shape']['rows']} rows × {self.profile['shape']['columns']} columns
- Memory Usage: {self.profile['memory_usage']['total']}
- Missing Values: {self.profile['missing_values']['total_missing']} ({self.profile['missing_values']['percentage_missing']:.2f}%)

Column Types:
- Numeric: {len(self.get_numeric_columns())} columns
- Categorical: {len(self.get_categorical_columns())} columns
- Datetime: {len(self.get_datetime_columns())} columns
- Text: {len([c for c in self.profile['columns'] if c['inferred_type'] == 'text'])} columns
        """
        
        return summary.strip()
