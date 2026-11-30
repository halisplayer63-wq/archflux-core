from archflux import (
    calculate_shading_depth,
    calculate_solar_altitude,
    evaluate_window_to_wall_ratio,
)


def test_solar_altitude_positive_at_noon():
    alt = calculate_solar_altitude(latitude_deg=41.01, declination_deg=23.44, hour_angle_deg=0.0)
    assert alt > 60.0


def test_shading_depth_returns_positive_value():
    depth = calculate_shading_depth(window_height_m=2.0, solar_altitude_deg=55.0)
    assert depth > 0


def test_wwr_optimal_range():
    result = evaluate_window_to_wall_ratio(glazing_area_m2=15.0, gross_facade_area_m2=50.0)
    assert result["wwr_percent"] == 30.0
    assert "Optimal Balance" in result["assessment"]
