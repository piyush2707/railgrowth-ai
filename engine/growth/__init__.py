
"""
Defect growth analysis module.

Provides historical measurement comparison,
observed defect progression, traffic-normalized
growth analysis and experimental quadratic trend fitting.
"""

from engine.growth.growth_analyzer import analyse_defect_growth
from engine.growth.nonlinear_growth import analyse_quadratic_growth
from engine.growth.traffic_normalized_growth import (
    analyse_traffic_normalized_growth,
)

__all__ = [
    "analyse_defect_growth",
    "analyse_quadratic_growth",
    "analyse_traffic_normalized_growth",
]
