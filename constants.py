# --- SCPI Command Strings (ITECH IT3900C / IT-M3900 Series) ---

# Protection Settings
VOLT_PROT_STAT = "VOLT:PROT:STAT 1"
VOLT_PROT_VAL  = "VOLT:PROT 65"
VOLT_PROT_DEL  = "VOLT:PROT:DEL 1"
CURR_PROT_STAT = "CURR:PROT:STAT 1"
CURR_PROT_VAL  = "CURR:PROT 30"
CURR_PROT_DEL  = "CURR:PROT:DEL 1"

# Current Limits
CURR_LIM_POS   = "CURR:LIM 35"
CURR_LIM_NEG   = "CURR:LIM:NEG -1"

# SAS (Solar Array Simulation) Mode Setup
FUNC_MODE_SOL  = "FUNC:MODE SOL"
SOL_MODE_STAT  = "SOL:MODE STAT"  # Static mode
SOL_FILTER     = "SOLar:FILTer:LEVel FAST"
SOL_MATERIAL   = "SOLar:EDIT:SAS:MATERial 1" # 1:Si, 2:cSi, 3:HJT
SOL_FORMULA    = "SOLar:EDIT:SAS:FORMula EN50530"
SOL_TEMP       = "SOLar:EDIT:SAS:TEMPture 25"
SOL_IRR        = "SOLar:EDIT:SAS:IRR 1000"
SOL_SELECT     = "SOL 1"

# Power Control
OUTP_ON        = "OUTP ON"
OUTP_OFF       = "OUTP OFF"

# Measurement Queries
MEAS_V         = "MEAS:VOLT?"
MEAS_I         = "MEAS:CURR?"

# --- Application Logic Settings ---

# Communication Timing
VISA_TIMEOUT   = 2000   # Milliseconds
POLLING_RATE   = 0.3    # Seconds (Frequency of measurement updates)
INIT_DELAY     = 0.05   # Seconds (Delay between SCPI commands during init)

# Hardware Discovery
DISCOVERY_TIMEOUT = 800 # Milliseconds for *IDN? response