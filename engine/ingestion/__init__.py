
"""
USFD data ingestion module.

Responsible for receiving and preparing railway
inspection records for further analysis.
"""

from engine.ingestion.loader import load_inspection_data

__all__ = ["load_inspection_data"]
