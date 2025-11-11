import pandas as pd
import numpy as np
from scipy.interpolate import interp1d
import wireMass

def calculate_evtol_flight_times(power_csv, battery_excel):
    # Load power CSV
    power_data = pd.read_csv(power_csv)
    motorsList = power_data[['motor','motorM','motorMaxV','motorMaxContThrust', 'motorQty', 'batteryCableAWG']].drop_duplicates()

    # Load battery database and clean irrelevant rows
    battery_data = pd.read_excel(battery_excel, sheet_name="Cells")
    relevant_cols = ['Manufacturer', 'CellName', 'NomCap', 'maxV', 'nomV', 'minV', 'cellMass', 'contC']
    battery_data = battery_data.dropna(subset=relevant_cols)

    flightT = 5 # minimum flight time desired at MTOW
    mtowTotal = 215
    emptyMass = 115
    payloadMAX = 100
    payload_intervals = [60, 70, 80, 90, 100]
    structureMass = [30, 32, 34, 36, 38, 40, 42, 44, 46, 48, 50]
    usableSOC_intervals = [0.6, 0.7, 0.8, 0.9, 1]
    armsLengthM = 0.75 + 0.8 # 75cm arm + 80cm to battery center

    results = []

    for motor in motorsList['motor']:
        
        motorMaxV = motorsList.loc[motorsList['motor'] == motor, 'motorMaxV'].values[0]
        motorQty = motorsList.loc[motorsList['motor'] == motor, 'motorQty'].values[0]
        
        if motorQty > 4:
            #coaxialFac_intervals = [0.7, 0.75, 0.8, 0.82, 0.85, 0.9, 0.95, 1]
            coaxialFac_intervals = [0.75]
        else:
            coaxialFac_intervals = [1]

        thrust = power_data.loc[power_data['motor'] == motor, 'thrust'].values
        power = power_data.loc[power_data['motor'] == motor, 'power'].values
        power_interpolator = interp1d(thrust, power, fill_value="extrapolate")

        motorM = motorsList.loc[motorsList['motor'] == motor, 'motorM'].values[0]
        motorAWG = motorsList.loc[motorsList['motor'] == motor, 'batteryCableAWG'].values[0]

        for _, cell in battery_data.iterrows():
            maxV = cell['maxV']
            minV = cell['minV']
            nomV = cell['nomV']
            nomCap = cell['NomCap']
            cellMass = cell['cellMass']
            contC = cell['contC']
            cellCost = cell['Cost']
            
            for coaxFac in coaxialFac_intervals:

                # 2.1 Calculate powerMtow
                thrust_per_motor = mtowTotal / (coaxFac * motorQty) * 1000  # Convert to gf
                powerMtow = power_interpolator(thrust_per_motor) * motorQty

                # 2.2 Calculate ns
                ns = np.ceil(motorMaxV / maxV)

                # 2.3 Calculate iContMax
                iContMax = powerMtow / (ns * nomV)

                # 2.4 Calculate minParallel based on max I
                minParallelI = np.ceil(iContMax / (contC * nomCap))

                wireMassResults = wireMass.estimate_cable_mass(motorAwg=f"{motorAWG}", length_one_way_m=(8 * armsLengthM))

                for batteryUsableSOC in usableSOC_intervals:

                    # 2.5 Calculate minParallel based on min E
                    battery_energy = ns * nomCap * nomV * batteryUsableSOC # Wh
                    total_energy_needed = powerMtow * (flightT / 60)  # Wh
                    minParallelE = np.ceil(total_energy_needed / battery_energy)

                    # 2.6 Calculate minParallel
                    minParallel = max(minParallelI, minParallelE)
                    
                    for structureM in structureMass:

                        # 2.7 Calculate maxParallel
                        maxParallel = np.floor((mtowTotal - ((motorQty * motorM) + structureM + payloadMAX)) / (ns * cellMass * 1.33))

                        parallelList = [maxParallel, maxParallel - 1]

                        for numParallel in parallelList:
                            if numParallel < minParallel:
                                continue

                            # 2.9 Calculate payload intervals
                            total_battery_mass = numParallel * ns * cellMass * 1.33
                            total_motor_mass = motorQty * motorM
                            empty_mass = structureM + total_motor_mass + total_battery_mass
                            max_payload = mtowTotal - empty_mass

                            if max_payload < payloadMAX:
                                continue

                            for payload in payload_intervals:
                                total_mass = empty_mass + payload

                                if total_mass > mtowTotal:
                                    continue

                                thrust_total = total_mass / coaxFac * 1000  # Convert to gf
                                power_required = power_interpolator(thrust_total/motorQty) * motorQty
                                total_battery_energy = (battery_energy * numParallel)
                                flight_time = 60 * total_battery_energy / power_required  # Convert to minutes
                                payload_ratio = payload/empty_mass
                                
                                totalCellCost = cellCost * ns * numParallel

                                results.append({
                                    'Motor Model': motor,
                                    'Manufacturer': cell['Manufacturer'],
                                    'Cell Name': cell['CellName'],
                                    'Series': int(ns),
                                    'Parallel': int(numParallel),
                                    'Payload (kg)': payload,
                                    'Flight Time (min)': flight_time,
                                    'Power (W)': power_required,
                                    'Payload Ratio': payload_ratio,
                                    'Empty Mass': int(np.ceil(empty_mass)),
                                    'Motor Qty': motorQty,
                                    'Total Battery Mass': int(np.ceil(total_battery_mass)),
                                    'Total Mass': int(np.ceil(total_mass)),
                                    'Motors Mass': int(np.ceil(total_motor_mass)),
                                    'Structure Mass': int(np.ceil(structureM)),
                                    'Usable SOC': int((batteryUsableSOC*100)),
                                    'Coaxial efficiency': int((coaxFac*100)),
                                    'Total Cost': totalCellCost,
                                    "Wire Mass (kg)": wireMassResults['total_mass_kg'],
                                    'Wire Gauge': wireMassResults['awg_size']
                                })

    # Create a DataFrame for results
    results_df = pd.DataFrame(results)
    results_df.sort_values(by=['Motor Model', 'Manufacturer','Cell Name','Motor Qty','Series','Parallel','Total Battery Mass','Coaxial efficiency','Usable SOC','Payload (kg)','Total Cost','Structure Mass'], ascending=[True,True,True,True,True,True,True,True,True,True,True,True], inplace=True)
    #results_df.drop_duplicates(subset=['Motor Model', 'Manufacturer','Cell Name','Motor Qty','Series','Parallel','Total Battery Mass','Coaxial efficiency','Usable SOC','Payload (kg)','Total Cost'], keep = "last", inplace=True)
    results_df.drop_duplicates

    # Save to CSV

    output_csv = "ultraLightResults.csv"

    results_df.to_csv(output_csv, index=False)
    print(f"Results saved to {output_csv}")


# Example usage
calculate_evtol_flight_times("input_power_ultralight.csv", "C:/Users/Robson/OneDrive - mechatronic-group.com/ultraLightCellsDatabase.xlsx")
