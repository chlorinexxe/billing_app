from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QComboBox, QSizePolicy
)
from models import Supplier


class SupplierSection(QWidget):
    def __init__(self, session):
        super().__init__()
        self.session = session
        self.suppliers = []
        self.init_ui()

        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Maximum)


    def init_ui(self):
        layout = QVBoxLayout(self)

        row = QHBoxLayout()
        row.addWidget(QLabel("Supplier:"))
        self.dropdown = QComboBox()
        row.addWidget(self.dropdown)
        layout.addLayout(row)

        self.gst_label = QLabel("GST No:")
        layout.addWidget(self.gst_label)

        self.dropdown.currentIndexChanged.connect(self.update_details)

    def load(self):
        self.suppliers = self.session.query(Supplier).all()
        self.dropdown.clear()
        for s in self.suppliers:
            self.dropdown.addItem(s.name)
        self.update_details()

    def update_details(self):
        idx = self.dropdown.currentIndex()
        if 0 <= idx < len(self.suppliers):
            gst = self.suppliers[idx].gst_number or ""
            self.gst_label.setText(f"GST No: {gst}")

    def get_selected(self):
        return self.suppliers[self.dropdown.currentIndex()]
