"""
ArchFlux Core
Open-source computational design, parametric facade optimization,
and preliminary daylighting simulation toolkit for AEC workflows.
"""

__version__ = "0.1.0-dev"

from .solar import calculate_solar_altitude, calculate_shading_depth
from .facade import evaluate_window_to_wall_ratio

__all__ = [
    "calculate_solar_altitude",
    "calculate_shading_depth",
    "evaluate_window_to_wall_ratio",
]
