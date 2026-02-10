from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel,
                             QLineEdit, QPushButton, QFrame, QTableWidget,
                             QTableWidgetItem, QHeaderView, QDialog)
from PyQt6.QtCore import QTimer, Qt
from styles import (CARD_STYLE_IDLE, BTN_ON, BTN_OFF)


class MonitorDialog(QDialog):
    """
    A high-density system-wide monitor that displays all 30 channels
    in a tabular format for quick status overview.
    """

    def __init__(self, devices, parent=None):
        super().__init__(parent)
        self.setWindowTitle("System-Wide Channel Monitor")
        self.resize(1100, 600)
        self.devices = devices

        layout = QVBoxLayout(self)
        self.table = QTableWidget()

        # Define table headers for the system-wide overview
        headers = ["CH ID", "Status", "Pmp (Set)", "Vmp (Set)", "Volt (Act)", "Curr (Act)", "Power (Act)", "Eff %"]
        self.table.setColumnCount(len(headers))
        self.table.setHorizontalHeaderLabels(headers)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        layout.addWidget(self.table)

        # Internal timer to refresh the table content every second
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh_data)
        self.timer.start(1000)

    def refresh_data(self):
        """Updates the table rows with current data from the device models."""
        self.table.setRowCount(len(self.devices))
        for row, (name, dev) in enumerate(self.devices.items()):
            status_text = "RUNNING" if dev.is_on else "IDLE"

            # Prepare data row from the ItechDevice model
            data_cols = [
                name,
                status_text,
                f"{dev.target_pmp:.1f} W",
                f"{dev.target_vmp:.1f} V",
                f"{dev.last_v:.2f} V",
                f"{dev.last_i:.3f} A",
                f"{dev.last_p:.1f} W",
                f"{dev.last_eff:.1f} %"
            ]

            for col, text in enumerate(data_cols):
                item = QTableWidgetItem(text)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

                # Apply conditional formatting for the status column
                if col == 1:
                    item.setForeground(Qt.GlobalColor.green if dev.is_on else Qt.GlobalColor.gray)
                    font = item.font()
                    font.setBold(True)
                    item.setFont(font)

                self.table.setItem(row, col, item)


class ChannelCard(QFrame):
    """
    An individual control card for a single ITECH channel.
    Contains toggle buttons, setpoint inputs, and live readouts.
    """

    def __init__(self, dev, toggle_callback, update_callback):
        super().__init__()
        self.dev = dev
        self.setObjectName("card")
        self.setStyleSheet(CARD_STYLE_IDLE)

        layout = QVBoxLayout(self)

        # Header: Channel Name and Power Toggle Button
        header = QHBoxLayout()
        name_label = QLabel(f"<b>{dev.name}</b>")
        name_label.setStyleSheet("font-size: 14px; color: #1f2937;")
        header.addWidget(name_label)

        self.btn_pwr = QPushButton("OFF")
        self.btn_pwr.setFixedSize(55, 26)
        self.btn_pwr.setStyleSheet(BTN_OFF)
        self.btn_pwr.clicked.connect(lambda: toggle_callback(dev.name))

        header.addStretch()
        header.addWidget(self.btn_pwr)
        layout.addLayout(header)

        # Settings: Pmp and Vmp Input fields using a grid
        settings_grid = QGridLayout()

        pmp_label = QLabel("Pmp (W):")
        self.pmp_input = QLineEdit(str(dev.target_pmp))

        vmp_label = QLabel("Vmp (V):")
        self.vmp_input = QLineEdit(str(dev.target_vmp))

        settings_grid.addWidget(pmp_label, 0, 0)
        settings_grid.addWidget(self.pmp_input, 0, 1)
        settings_grid.addWidget(vmp_label, 1, 0)
        settings_grid.addWidget(self.vmp_input, 1, 1)
        layout.addLayout(settings_grid)

        # Connect text signals to the callback to update the model in real-time
        self.pmp_input.textChanged.connect(lambda val: update_callback(dev, "p", val))
        self.vmp_input.textChanged.connect(lambda val: update_callback(dev, "v", val))

        # Measurement Readout Label (styled as a status bar)
        self.readout_lbl = QLabel("0.00V | 0.000A | 0.0W")
        self.readout_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.readout_lbl.setStyleSheet("""
            background-color: #f3f4f6; 
            border-radius: 4px; 
            padding: 4px; 
            font-family: 'Consolas', monospace; 
            font-weight: bold;
            color: #374151;
        """)
        layout.addWidget(self.readout_lbl)

    def update_ui_state(self):
        """
        Syncs the widget's visual state with the underlying ItechDevice model.
        Called by the main UI timer loop.
        """
        # Update Power Button
        self.btn_pwr.setText("ON" if self.dev.is_on else "OFF")
        self.btn_pwr.setStyleSheet(BTN_ON if self.dev.is_on else BTN_OFF)

        # Update Readout Labels
        self.readout_lbl.setText(
            f"{self.dev.last_v:.2f}V | {self.dev.last_i:.3f}A | {self.dev.last_p:.1f}W"
        )