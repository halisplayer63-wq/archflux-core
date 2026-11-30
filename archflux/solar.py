import math


def calculate_solar_altitude(latitude_deg: float, declination_deg: float, hour_angle_deg: float) -> float:
    """
    Calculates solar altitude angle (in degrees) for a given latitude,
    solar declination, and hour angle.
    """
    lat = math.radians(latitude_deg)
    dec = math.radians(declination_deg)
    ha = math.radians(hour_angle_deg)

    sin_alt = (
        math.sin(lat) * math.sin(dec)
        + math.cos(lat) * math.cos(dec) * math.cos(ha)
    )
    sin_alt = max(-1.0, min(1.0, sin_alt))
    return math.degrees(math.asin(sin_alt))


def calculate_shading_depth(window_height_m: float, solar_altitude_deg: float, wall_azimuth_offset_deg: float = 0.0) -> float:
    """
    Computes the required horizontal overhang / louver depth (in meters)
    to fully shade a vertical glazing element at a given solar altitude.
    """
    if solar_altitude_deg <= 0:
        return 0.0
    if solar_altitude_deg >= 90:
        return 0.0

    alt_rad = math.radians(solar_altitude_deg)
    az_rad = math.radians(wall_azimuth_offset_deg)

    # Profile angle calculation for oblique solar incidence
    tan_profile = math.tan(alt_rad) / max(0.01, math.cos(az_rad))
    depth = window_height_m / tan_profile
    return round(depth, 3)
