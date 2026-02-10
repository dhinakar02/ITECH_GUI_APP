

class ItechDevice:
    """
    Central data model representing an ITECH instrument channel.
    This class acts as the shared state between the hardware threads
    and the user interface.
    """

    def __init__(self, id_num):
        self.id = id_num
        self.name = f"CH {id_num:02d}"

        # Connection properties
        self.visa_addr = ""
        self.idn_info = ""

        # Control states
        self.is_on = False
        self.needs_full_init = False

        # User-definable SAS (Solar Array Simulation) parameters
        self.target_vmp = 34.0
        self.target_pmp = 500.0

        # Real-time measurement readbacks
        self.last_v = 0.0
        self.last_i = 0.0
        self.last_p = 0.0
        self.last_eff = 0.0

        # UI Component references (hooks for direct UI updates)
        self.ui_btn = None
        self.ui_labels = None
        self.card_frame = None

    def __repr__(self):
        return f"<ItechDevice {self.name} @ {self.visa_addr if self.visa_addr else 'Unmapped'}>"