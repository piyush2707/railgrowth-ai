
"""
Railway defect location-matching module.

Provides deterministic matching of repeated USFD
inspection observations across inspection runs.
"""

from engine.matching.location_matcher import assign_location_groups

__all__ = [
    "assign_location_groups",
]
