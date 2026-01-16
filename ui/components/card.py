from PySide6.QtWidgets import QFrame, QVBoxLayout, QLabel
from PySide6.QtCore import Qt, Signal

class StatCard(QFrame):
    clicked = Signal()  # optional, for clicks

    def __init__(self, title, value=0):
        super().__init__()
        self.setStyleSheet("""
            QFrame {
                background:#333;
                border-radius:10px;
                padding:10px;
            }

        """)
        layout = QVBoxLayout(self)
        self.title_label = QLabel(title)
        self.title_label.setStyleSheet("color:white; font-size:14px;")
        self.value_label = QLabel(str(value))
        self.value_label.setStyleSheet("color:white; font-size:28px; font-weight:bold;")
        layout.addWidget(self.title_label)
        layout.addWidget(self.value_label)

        # make clickable
        self.setCursor(Qt.PointingHandCursor)
        self.mousePressEvent = lambda e: self.clicked.emit()

    def set_value(self, val):
        self.value_label.setText(str(val))
