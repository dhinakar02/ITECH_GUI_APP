import pyvisa
import time
from PyQt6.QtCore import QThread, pyqtSignal
from constants import *
from models import ItechDevice


class CommandWorker(QThread):
    """
    Background thread handling the main SCPI communication loop.
    It iterates through all mapped devices to fetch measurements and
    initialize SAS settings when required.
    """

    def __init__(self, devices):
        super().__init__()
        self.devices = devices
        self.rm = pyvisa.ResourceManager()
        self.running = True

    def run(self):
        while self.running:
            for dev in self.devices.values():
                if not dev.visa_addr:
                    continue

                try:
                    # Open communication with the instrument
                    inst = self.rm.open_resource(dev.visa_addr)
                    inst.timeout = VISA_TIMEOUT

                    if dev.is_on:
                        # If a state change or param update occurred, re-init SAS mode
                        if dev.needs_full_init:
                            self.apply_sas_configuration(inst, dev)
                            dev.needs_full_init = False

                        # Query live measurements (Voltage and Current)
                        v_raw = inst.query(MEAS_V)
                        i_raw = inst.query(MEAS_I)

                        v = float(v_raw)
                        i = float(i_raw)

                        # Update the model with calculated values
                        dev.last_v = v
                        dev.last_i = i
                        dev.last_p = v * i

                        # Calculate solar efficiency based on Pmp setpoint
                        if dev.target_pmp > 0:
                            dev.last_eff = (dev.last_p / dev.target_pmp) * 100
                        else:
                            dev.last_eff = 0.0
                    else:
                        # Ensure output is OFF if the UI toggle is set to OFF
                        inst.write(OUTP_OFF)
                        # Set flag to ensure it re-configures settings when turned back ON
                        dev.needs_full_init = True

                    inst.close()
                except Exception:
                    # Individual device errors (timeout, disconnect) are caught
                    # here to prevent the whole loop from crashing.
                    pass

            # Polling frequency control
            time.sleep(POLLING_RATE)

    def apply_sas_configuration(self, inst, dev):
        """
        Sends the specific sequence for Solar Array Simulation (SAS).
        Uses commands centralized in constants.py.
        """
        config_sequence = [
            VOLT_PROT_STAT,
            VOLT_PROT_VAL,
            VOLT_PROT_DEL,
            CURR_PROT_STAT,
            CURR_PROT_VAL,
            CURR_PROT_DEL,
            CURR_LIM_POS,
            CURR_LIM_NEG,
            FUNC_MODE_SOL,
            SOL_MODE_STAT,
            SOL_FILTER,
            SOL_MATERIAL,
            SOL_FORMULA,
            SOL_TEMP,
            f"SOLar:EDIT:SAS:PMP {dev.target_pmp}",
            f"SOLar:EDIT:SAS:VMP {dev.target_vmp}",
            SOL_IRR,
            SOL_SELECT,
            OUTP_ON
        ]

        for cmd in config_sequence:
            try:
                inst.write(cmd)
                time.sleep(INIT_DELAY)
            except:
                break

    def stop(self):
        """Safely terminates the polling thread."""
        self.running = False


class DiscoveryWorker(QThread):
    """
    Threaded VISA bus scanner to identify connected ITECH instruments
    without blocking the main GUI thread.
    """
    log_sig = pyqtSignal(str)
    done_sig = pyqtSignal(list)

    def run(self):
        rm = pyvisa.ResourceManager()
        matched_instruments = []

        try:
            # List all available resources on the bus
            available_resources = rm.list_resources()
            for res in available_resources:
                # Skip serial COM ports (ASRL) to speed up discovery and avoid hangs
                if res.startswith('ASRL'):
                    continue

                try:
                    inst = rm.open_resource(res)
                    inst.timeout = 800
                    idn_response = inst.query("*IDN?").strip()
                    inst.close()

                    # Check if the device identification matches ITECH series
                    if any(model in idn_response.upper() for model in ["ITECH", "IT39", "IT-M"]):
                        matched_instruments.append((res, idn_response))
                        self.log_sig.emit(f"SUCCESS: {res} identified as {idn_response}")
                    else:
                        self.log_sig.emit(f"SKIPPED: {res} is not a compatible ITECH unit")

                except Exception:
                    self.log_sig.emit(f"TIMEOUT: {res} did not respond to *IDN?")

        except Exception as e:
            self.log_sig.emit(f"RESOURCE ERROR: {str(e)}")

        self.done_sig.emit(matched_instruments)