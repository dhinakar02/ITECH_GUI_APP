import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QScrollArea, QPlainTextEdit,
                             QPushButton, QGridLayout)
from PyQt6.QtCore import QTimer


from models import ItechDevice
from hardware import CommandWorker, DiscoveryWorker
from ui_components import MonitorDialog, ChannelCard
import styles


class ItechApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ITECH Multi-Channel SAS Control System")
        self.resize(1150, 850)
        self.setStyleSheet(styles.MAIN_WINDOW_STYLE)

        # Initialize 30 device models
        self.devices = {f"CH {i + 1:02d}": ItechDevice(i + 1) for i in range(30)}
        self.monitor_window = None

        # Build the user interface
        self.setup_ui()

        # Start the background communication thread
        self.hw_worker = CommandWorker(self.devices)
        self.hw_worker.start()

        # UI Refresh Timer (updates labels and button states from models)
        self.ui_timer = QTimer()
        self.ui_timer.timeout.connect(self.sync_ui_with_models)
        self.ui_timer.start(500)

    def setup_ui(self):
        """Creates the layout, control bars, terminal, and channel grid."""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # Top Control Bar
        toolbar = QHBoxLayout()

        btn_scan = QPushButton("SCAN INSTRUMENTS")
        btn_scan.clicked.connect(self.run_device_discovery)

        btn_monitor = QPushButton("OPEN SYSTEM MONITOR")
        btn_monitor.setStyleSheet(styles.BTN_MONITOR)
        btn_monitor.clicked.connect(self.toggle_monitor_window)

        btn_all_on = QPushButton("GLOBAL ON")
        btn_all_on.clicked.connect(lambda: self.set_global_power(True))

        btn_all_off = QPushButton("GLOBAL OFF")
        btn_all_off.clicked.connect(lambda: self.set_global_power(False))

        toolbar.addWidget(btn_scan)
        toolbar.addWidget(btn_monitor)
        toolbar.addStretch()
        toolbar.addWidget(btn_all_on)
        toolbar.addWidget(btn_all_off)
        main_layout.addLayout(toolbar)

        # Logging Terminal
        self.terminal = QPlainTextEdit()
        self.terminal.setReadOnly(True)
        self.terminal.setFixedHeight(100)
        self.terminal.setStyleSheet(styles.TERMINAL_STYLE)
        self.terminal.appendPlainText("System Ready. Click SCAN to begin...")
        main_layout.addWidget(self.terminal)

        # Scrollable Area for Channel Cards
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none; background-color: transparent;")

        container = QWidget()
        self.grid_layout = QGridLayout(container)

        # Generate the UI cards and link them to the models
        for i, (name, dev) in enumerate(self.devices.items()):
            card = ChannelCard(dev, self.toggle_channel_power, self.update_device_params)

            # Map model references for easy updating
            dev.ui_btn = card.btn_pwr
            dev.ui_labels = card.readout_lbl
            dev.card_frame = card

            self.grid_layout.addWidget(card, i // 3, i % 3)

        scroll.setWidget(container)
        main_layout.addWidget(scroll)

    def toggle_monitor_window(self):
        """Logic to show/focus the high-density system table."""
        if not self.monitor_window or not self.monitor_window.isVisible():
            self.monitor_window = MonitorDialog(self.devices, self)
            self.monitor_window.show()
        else:
            self.monitor_window.raise_()
            self.monitor_window.activateWindow()

    def toggle_channel_power(self, name):
        """Toggles the 'is_on' state of a device model."""
        dev = self.devices[name]
        dev.is_on = not dev.is_on
        dev.needs_full_init = True  # Signal hardware thread to re-send init sequence

    def set_global_power(self, state):
        """Sets power state for all devices currently mapped to a VISA address."""
        for dev in self.devices.values():
            if dev.visa_addr:
                dev.is_on = state
                dev.needs_full_init = True

    def update_device_params(self, dev, p_type, value):
        """Updates setpoints in the model from UI input."""
        try:
            val = float(value)
            if p_type == "p":
                dev.target_pmp = val
            else:
                dev.target_vmp = val
            dev.needs_full_init = True
        except ValueError:
            pass  # Ignore invalid numeric input

    def sync_ui_with_models(self):
        """Updates the visual state of all cards based on the underlying data models."""
        for dev in self.devices.values():
            if dev.card_frame:
                dev.card_frame.update_ui_state()

    def run_device_discovery(self):
        """Initializes the background discovery thread."""
        self.discovery_worker = DiscoveryWorker()
        self.discovery_worker.log_sig.connect(self.terminal.appendPlainText)
        self.discovery_worker.done_sig.connect(self.on_discovery_complete)
        self.discovery_worker.start()

    def on_discovery_complete(self, results):
        """Maps discovered VISA resources to the 30 available channels."""
        self.terminal.appendPlainText(f"Discovery complete. Found {len(results)} ITECH units.")
        for i, (addr, idn) in enumerate(results):
            if i < 30:
                name = list(self.devices.keys())[i]
                dev = self.devices[name]
                dev.visa_addr = addr
                dev.idn_info = idn
                # Update card border to indicate connectivity
                dev.card_frame.setStyleSheet(styles.CARD_STYLE_ACTIVE)

    def closeEvent(self, event):
        """Cleanup: Stop hardware polling before closing the app."""
        self.hw_worker.stop()
        self.hw_worker.wait()
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ItechApp()
    window.show()
    sys.exit(app.exec())