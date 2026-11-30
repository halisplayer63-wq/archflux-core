from archflux import (
    calculate_shading_depth,
    calculate_solar_altitude,
    evaluate_window_to_wall_ratio,
)

# Example: Istanbul (~41.01 N), summer solar noon approximation
altitude = calculate_solar_altitude(
    latitude_deg=41.01,
    declination_deg=23.44,
    hour_angle_deg=0.0,
)
overhang_depth = calculate_shading_depth(
    window_height_m=1.8,
    solar_altitude_deg=altitude,
    wall_azimuth_offset_deg=15.0,
)
wwr_report = evaluate_window_to_wall_ratio(
    glazing_area_m2=18.0,
    gross_facade_area_m2=50.0,
)

print(f"Solar altitude: {altitude:.2f} deg")
print(f"Recommended overhang depth: {overhang_depth} m")
print("WWR evaluation:", wwr_report)
