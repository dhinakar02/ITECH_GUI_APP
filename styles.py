MAIN_WINDOW_STYLE = "QMainWindow { background-color: #f0f2f5; }"

CARD_STYLE_IDLE = """
QFrame#card { 
    background-color: white; 
    border: 1px solid #d1d5db; 
    border-radius: 8px; 
}
"""

CARD_STYLE_ACTIVE = """
QFrame#card { 
    background-color: #f0f9ff; 
    border: 2px solid #3b82f6; 
    border-radius: 8px; 
}
"""

TERMINAL_STYLE = """
QPlainTextEdit {
    background-color: #1e1e1e;
    color: #4ade80;
    font-family: 'Consolas', 'Courier New';
    font-size: 11px;
    border-radius: 4px;
}
"""

BTN_ON = "background-color: #22c55e; color: white; font-weight: bold; border-radius: 4px;"
BTN_OFF = "background-color: #ef4444; color: white; font-weight: bold; border-radius: 4px;"
BTN_MONITOR = "background-color: #3b82f6; color: white; font-weight: bold; padding: 5px 15px;"