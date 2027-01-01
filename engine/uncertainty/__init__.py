
"""
Statistical uncertainty analysis module.

Provides confidence intervals and uncertainty
estimates for observed railway defect growth rates.
"""

from engine.uncertainty.growth_uncertainty import (
    estimate_growth_uncertainty,
)

__all__ = [
    "estimate_growth_uncertainty",
]
