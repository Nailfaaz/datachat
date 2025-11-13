"""
Visualization Executor Module
Handles safe execution of generated visualization code
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import io
import sys
from typing import Dict, Any, Optional, Tuple
import traceback


class VisualizationExecutor:
    """Safely executes visualization code and returns figures"""
    
    def __init__(self):
        self.last_error = None
        
    def execute_code(self, code: str, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Execute visualization code in a controlled environment
        
        Args:
            code: Python code to execute
            df: DataFrame to use in execution
            
        Returns:
            Dictionary with 'success', 'figure', 'error' keys
        """
        
        # Set up execution environment
        local_vars = {
            'df': df,
            'pd': pd,
            'plt': plt,
            'sns': sns,
            'np': np,
            'fig': None
        }
        
        # Capture stdout/stderr
        old_stdout = sys.stdout
        old_stderr = sys.stderr
        sys.stdout = io.StringIO()
        sys.stderr = io.StringIO()
        
        try:
            # Execute the code
            exec(code, local_vars)
            
            # Get the figure
            fig = local_vars.get('fig')
            
            if fig is None:
                # Try to get current figure from matplotlib
                try:
                    fig = plt.gcf()
                    if fig.get_axes():  # Check if figure has any plots
                        pass
                    else:
                        fig = None
                except:
                    fig = None
            
            if fig is None:
                return {
                    'success': False,
                    'figure': None,
                    'error': 'No figure was created. Make sure your code creates a figure and assigns it to the variable "fig".'
                }
            
            return {
                'success': True,
                'figure': fig,
                'error': None
            }
            
        except Exception as e:
            error_msg = f"{type(e).__name__}: {str(e)}"
            self.last_error = traceback.format_exc()
            
            return {
                'success': False,
                'figure': None,
                'error': error_msg,
                'traceback': self.last_error
            }
            
        finally:
            # Restore stdout/stderr
            sys.stdout = old_stdout
            sys.stderr = old_stderr
    
    def validate_code_safety(self, code: str) -> Tuple[bool, Optional[str]]:
        """
        Perform basic safety checks on code before execution
        
        Args:
            code: Code to validate
            
        Returns:
            Tuple of (is_safe, error_message)
        """
        
        # List of dangerous operations
        dangerous_keywords = [
            'import os',
            'import sys',
            'import subprocess',
            '__import__',
            'eval(',
            'exec(',
            'compile(',
            'open(',
            'file(',
            'input(',
            'raw_input(',
            '__builtins__',
            'globals(',
            'locals(',
            'vars(',
            'dir(',
            'delattr',
            'setattr',
            'rmdir',
            'remove',
            'unlink'
        ]
        
        code_lower = code.lower()
        
        for keyword in dangerous_keywords:
            if keyword.lower() in code_lower:
                return False, f"Code contains potentially unsafe operation: {keyword}"
        
        return True, None
    
    def create_error_figure(self, error_message: str):
        """Create a figure displaying an error message"""
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.text(
            0.5, 0.5, 
            f"Error creating visualization:\n\n{error_message}",
            ha='center', 
            va='center',
            fontsize=12,
            color='red',
            wrap=True
        )
        ax.axis('off')
        return fig
