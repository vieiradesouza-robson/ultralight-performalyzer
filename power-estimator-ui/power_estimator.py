import pandas as pd
import numpy as np
from scipy.interpolate import interp1d

def estimate_power(total_thrust, motor_power_curve, motor_qty, battery_SOC_curve, battery_SOC, battery_np, battery_ns):

    motor_thrust = total_thrust / motor_qty
    motor_power_interpolator = interp1d(motor_power_curve['thrust'].values, motor_power_curve['power'].values, fill_value="extrapolate")
    motor_power = motor_power_interpolator(motor_thrust)
    total_power = motor_power * motor_qty

    battery_interpolator = interp1d(battery_SOC_curve['SOC'].values, battery_SOC_curve['voltage'].values, fill_value="extrapolate")
    battery_voltage = battery_ns * battery_interpolator(battery_SOC)
    total_battery_current = total_power / battery_voltage
    battery_current = total_battery_current / battery_np

    motor_current = total_battery_current / motor_qty

    return {
        'total_power': total_power,
        'motor_power': motor_power,
        'motor_current': motor_current,
        'battery_SOC': battery_SOC,
        'battery_np': battery_np,
        'battery_ns': battery_ns,
        'single_cell_voltage': battery_voltage / battery_ns,
        'total_battery_voltage': battery_voltage,
        'total_current': total_battery_current,
        'battery_current': battery_current
        }

# power_database = pd.read_csv('input_power_ultralight.csv')
# thrust = power_database.loc[power_database['motor'] == 'T-motor x-a14-24s', 'thrust'].values
# power = power_database.loc[power_database['motor'] == 'T-motor x-a14-24s', 'power'].values
# power_curve = pd.DataFrame({'thrust': thrust, 'power': power})

# battery_data = pd.read_csv("HYH-SSB-H6457154B-13Ah-SOC-curve.csv")

# power100SOC = estimate_power(total_thrust = 149396, 
#                              motor_power_curve = power_curve, 
#                              motor_qty = 4, 
#                              battery_SOC_curve = battery_data, 
#                              battery_SOC = 1, 
#                              battery_np = 2, 
#                              battery_ns = 26)

# print(power100SOC)
