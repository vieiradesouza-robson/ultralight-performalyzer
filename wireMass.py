def estimate_cable_mass(length_one_way_m, current_amps=0, motorAwg = "", derating_factor=1.0):
    """
    Estimate the mass of an EV high voltage DC cable harness.
    
    Parameters:
    current_amps (float): Continuous current requirement in Amps
    length_one_way_m (float): One-way length of the harness in meters
    derating_factor (float): Factor to account for bundling/high temp (0.7-1.0)
    
    Returns:
    dict: Contains AWG size, total mass, and other details
    """
    
    # AWG data: [AWG, ampacity (free air), mass_per_meter (insulated, grams)]
    awg_data = [
        ["14", 15, 35],
        ["12", 20, 50],
        ["10", 30, 75],
        ["8", 50, 120],
        ["7", 60, 150],
        ["6", 70, 180],
        ["4", 100, 280],
        ["3", 120, 340],
        ["2", 130, 420],
        ["1", 150, 520],
        ["1/0", 170, 650],
        ["2/0", 200, 820],
        ["3/0", 250, 1020],
        ["4/0", 300, 1300]
    ]
    
    # Find the smallest AWG that meets the current requirement
    selected_awg = None

    if motorAwg == "":
        for awg, ampacity, mass_per_m in awg_data:
            derated_ampacity = ampacity * derating_factor
            if derated_ampacity >= current_amps:
                selected_awg = (awg, ampacity, mass_per_m)
                break
    else:
        # If a specific motor AWG is provided, use it directly
        for awg in awg_data:
            if awg[0] == motorAwg:
                selected_awg = awg
                break
    
    # If no AWG is found, use the largest available
    if selected_awg is None:
        selected_awg = awg_data[-1]
        # print(f"Warning: Current requirement ({current_amps}A) exceeds maximum available ampacity. Using largest AWG ({selected_awg[0]}).")
    
    awg_size, ampacity, mass_per_m = selected_awg
    
    # Calculate total mass
    loop_length = 2 * length_one_way_m  # Positive and negative wires
    total_mass_grams = loop_length * mass_per_m
    total_mass_kg = total_mass_grams / 1000
    
    # Return results
    return {
        "awg_size": awg_size,
        "ampacity_free_air": ampacity,
        "derated_ampacity": ampacity * derating_factor,
        "mass_per_meter": mass_per_m,
        "loop_length_m": loop_length,
        "total_mass_kg": total_mass_kg,
        "total_mass_lbs": total_mass_kg * 2.20462  # Convert to pounds for reference
    }

# # Example usage
# if __name__ == "__main__":
#     # Example: 150A continuous current, 3.5m one-way length
#     result = estimate_cable_mass(150, 3.5)
#     print(f"Selected AWG: {result['awg_size']}")
#     print(f"Total mass: {result['total_mass_kg']:.2f} kg ({result['total_mass_lbs']:.2f} lbs)")
    
#     # Example with derating for bundling
#     result_derated = estimate_cable_mass(150, 3.5, derating_factor=0.8)
#     print(f"\nWith derating (bundled):")
#     print(f"Selected AWG: {result_derated['awg_size']}")
#     print(f"Total mass: {result_derated['total_mass_kg']:.2f} kg ({result_derated['total_mass_lbs']:.2f} lbs)")