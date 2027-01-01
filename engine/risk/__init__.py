
"""
Railway defect risk and maintenance prioritisation module.

Provides transparent screening indices to support
engineering review and maintenance planning.
"""

from engine.risk.priority_analyzer import calculate_priority_index

__all__ = [
    "calculate_priority_index",
]
