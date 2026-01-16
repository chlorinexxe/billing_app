from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QGridLayout,
    QLabel, QComboBox, QLineEdit, QSizePolicy
)
from models import Customer


class CustomerSection(QWidget):
    def __init__(self, session):
        super().__init__()
        self.session = session
        self.customers = []
        self.init_ui()

        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Maximum)


    def init_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        container = QWidget()
        container.setStyleSheet("""
            QWidget {
                border: 1px solid #2f2f2f;
                border-radius: 6px;
                padding: 4px;
            }
            QLineEdit, QComboBox {
                border: 1px solid #3a3a3a;
                border-radius: 4px;
                padding: 4px;
            }
            QLineEdit:focus, QComboBox:focus {
                border: 1px solid #4da3ff;
            }
        """)

        layout = QVBoxLayout(container)
        grid = QGridLayout()
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(4)

        grid.setColumnStretch(1, 2)
        grid.setColumnStretch(3, 1)

        self.name = QComboBox()
        self.name.setEditable(True)
        self.phone = QLineEdit()
        self.state = QLineEdit()
        self.gst = QLineEdit()
        self.address = QLineEdit()

        grid.addWidget(QLabel("Customer Name"), 0, 0)
        grid.addWidget(self.name, 0, 1)

        grid.addWidget(QLabel("Phone"), 0, 2)
        grid.addWidget(self.phone, 0, 3)

        grid.addWidget(QLabel("GST No"), 1, 0)
        grid.addWidget(self.gst, 1, 1)

        grid.addWidget(QLabel("State"), 1, 2)
        grid.addWidget(self.state, 1, 3)

        grid.addWidget(QLabel("Address"), 2, 0)
        grid.addWidget(self.address, 2, 1, 1, 3)

        layout.addLayout(grid)
        outer.addWidget(container)

        self.name.currentIndexChanged.connect(self.populate)

    def load(self):
        self.customers = self.session.query(Customer).all()
        self.name.clear()
        for c in self.customers:
            self.name.addItem(c.name)

    def populate(self):
        idx = self.name.currentIndex()
        if 0 <= idx < len(self.customers):
            c = self.customers[idx]
            self.phone.setText(c.phone or "")
            self.state.setText(c.state or "")
            self.gst.setText(c.gst_number or "")
            self.address.setText(c.address or "")

    def get_data(self):
        return {
            "name": self.name.currentText().strip(),
            "phone": self.phone.text(),
            "state": self.state.text(),
            "gst": self.gst.text(),
            "address": self.address.text(),
        }
