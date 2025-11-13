"""
Configuration settings for DataChat Viz
"""

import os
from typing import Dict, Any

class Config:
    """Application configuration"""
    
    # API Settings
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.1"))
    
    # Visualization Settings
    DEFAULT_FIGURE_SIZE: tuple = (10, 6)
    DEFAULT_DPI: int = 100
    MAX_ROWS_PREVIEW: int = 10
    MAX_SUGGESTIONS: int = 6
    MAX_DASHBOARD_PLOTS: int = 4
    
    # Data Processing
    MAX_FILE_SIZE_MB: int = 100
    SUPPORTED_FILE_TYPES: list = ['csv']
    
    # UI Settings
    QUERY_HISTORY_SIZE: int = 5
    
    # Chart Types
    SUPPORTED_CHART_TYPES: list = [
        'line', 'bar', 'scatter', 'histogram', 
        'box', 'heatmap', 'pie', 'violin'
    ]
    
    # Safety Settings
    CODE_TIMEOUT_SECONDS: int = 30
    
    @classmethod
    def validate(cls) -> Dict[str, Any]:
        """Validate configuration"""
        issues = []
        
        if not cls.OPENAI_API_KEY:
            issues.append("OPENAI_API_KEY is not set")
        
        return {
            'valid': len(issues) == 0,
            'issues': issues
        }
    
    @classmethod
    def get_summary(cls) -> str:
        """Get configuration summary"""
        return f"""
Configuration:
- Model: {cls.OPENAI_MODEL}
- Temperature: {cls.LLM_TEMPERATURE}
- Max file size: {cls.MAX_FILE_SIZE_MB}MB
- Query history: {cls.QUERY_HISTORY_SIZE} items
        """.strip()
