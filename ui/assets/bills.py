from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QHeaderView, QHBoxLayout
)
from database import Session as SessionMaker
from models import Invoice


class BillsPage(QWidget):
    def __init__(self, back_callback):
        super().__init__()
        self.back_callback = back_callback
        self.session = SessionMaker()
        self.init_ui()
        self.load_bills()

    def init_ui(self):
        # MAIN layout
        main_layout = QVBoxLayout(self)

        # ─── TOP BAR ─────────────────────────
        top_bar = QHBoxLayout()

        back_btn = QPushButton("← Back")
        back_btn.clicked.connect(self.back_callback)

        top_bar.addWidget(back_btn)
        top_bar.addStretch()   # keeps layout consistent with other pages

        main_layout.addLayout(top_bar)

        # ─── TABLE ──────────────────────────
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(
            ["Invoice ID", "Customer", "Date", "GST Type"]
        )
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(40)

        main_layout.addWidget(self.table)

    def load_bills(self):
        self.table.setRowCount(0)
        invoices = self.session.query(Invoice).all()

        for i in invoices:
            row = self.table.rowCount()
            self.table.insertRow(row)

            self.table.setItem(row, 0, QTableWidgetItem(str(i.id)))
            self.table.setItem(
                row, 1,
                QTableWidgetItem(i.customer.name if i.customer else "")
            )
            self.table.setItem(row, 2, QTableWidgetItem(str(i.date)))
            self.table.setItem(row, 3, QTableWidgetItem(i.gst_type or ""))
