def evaluate_window_to_wall_ratio(glazing_area_m2: float, gross_facade_area_m2: float) -> dict:
    """
    Evaluates the Window-to-Wall Ratio (WWR) and returns a preliminary
    daylighting vs. thermal load classification for early-stage design.
    """
    if gross_facade_area_m2 <= 0:
        raise ValueError("Gross facade area must be greater than zero.")
    if glazing_area_m2 < 0 or glazing_area_m2 > gross_facade_area_m2:
        raise ValueError("Glazing area must be between 0 and gross facade area.")

    wwr = (glazing_area_m2 / gross_facade_area_m2) * 100.0

    if wwr < 20.0:
        status = "Low Daylighting Potential - Consider increasing glazing for natural light."
    elif 20.0 <= wwr <= 45.0:
        status = "Optimal Balance - Good daylight penetration with controlled thermal gain."
    else:
        status = "High Solar Gain Risk - External shading devices strongly recommended."

    return {
        "wwr_percent": round(wwr, 2),
        "glazing_area_m2": glazing_area_m2,
        "gross_facade_area_m2": gross_facade_area_m2,
        "assessment": status,
    }
