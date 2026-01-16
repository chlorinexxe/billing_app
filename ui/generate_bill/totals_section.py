# ui/generate_bill/totals_section.py
from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel,QSizePolicy
class TotalsSection(QWidget):
    def __init__(self):
        super().__init__()
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.init_ui()

    def init_ui(self):
        layout = QHBoxLayout(self)
        layout.addStretch()
        layout.addWidget(QLabel("Total Taxable Value:"))

        self.total_label = QLabel("₹ 0.00")
        self.total_label.setStyleSheet("font-weight: bold;")

        layout.addWidget(self.total_label)

    def set_total(self, total):
        self.total_label.setText(f"₹ {total:.2f}")

    def reset(self):
        self.set_total(0.0)
