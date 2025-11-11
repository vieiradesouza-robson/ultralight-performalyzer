# This Python file uses the following encoding: utf-8
import sys

from PySide6.QtWidgets import QApplication, QMainWindow

# Important:
# You need to run the following command to generate the ui_form.py file
#     pyside6-uic form.ui -o ui_form.py, or
#     pyside2-uic form.ui -o ui_form.py
from ui_form import Ui_MainWindow
from power_estimator import estimate_power
import pandas as pd

power_database = pd.read_csv('input_power_ultralight.csv')
thrust = power_database.loc[power_database['motor'] == 'T-motor x-a14-24s', 'thrust'].values
power = power_database.loc[power_database['motor'] == 'T-motor x-a14-24s', 'power'].values
power_curve = pd.DataFrame({'thrust': thrust, 'power': power})

battery_data = pd.read_csv("HYH-SSB-H6457154B-13Ah-SOC-curve.csv")

class MainWindow(QMainWindow):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.setup_connections()

    def setup_connections(self):
        self.ui.calculate.clicked.connect(self.functionCalculate)

    def functionCalculate(self):

        thrust = float(self.ui.totalMass.text()) * 1000

        for i in range(4):

            try:
                soc = float(getattr(self.ui, f'soc{i+1}').currentText().replace('%', '')) / 100
            except:
                continue

            for j in range(4):
                try:
                    np = int(getattr(self.ui, f'np{j+1}').currentText())
                except:
                    continue

                powerResult = estimate_power(total_thrust = thrust, 
                             motor_power_curve = power_curve, 
                             motor_qty = 4, 
                             battery_SOC_curve = battery_data, 
                             battery_SOC = soc, 
                             battery_np = np, 
                             battery_ns = 26)

                if j == 0:
                    getattr(self.ui, f'voltage{i+1}').setText(f"{powerResult['total_battery_voltage']:.2f} V")
                    getattr(self.ui, f'current{i+1}').setText(f"{powerResult['motor_current']/2:.2f} A")

                getattr(self.ui, f'soc{i+1}np{j+1}').setText(f"{powerResult['battery_current']:.2f} A")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    widget = MainWindow()
    widget.show()
    sys.exit(app.exec())
