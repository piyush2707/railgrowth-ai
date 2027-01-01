
"""
Explainability tools for railway defect analysis.

Provides human-readable explanations of maintenance
priority screening results.
"""

from engine.explainability.priority_explainer import (
    explain_priority_results,
)

__all__ = [
    "explain_priority_results",
]
