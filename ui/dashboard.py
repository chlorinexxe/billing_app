from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout
from PySide6.QtCore import Qt

class DashboardPage(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()
        label = QLabel("Dashboard")
        label.setAlignment(Qt.AlignCenter)
        label.setStyleSheet("font-size:24px; font-weight:bold;")
        layout.addWidget(label)
        self.setLayout(layout)
