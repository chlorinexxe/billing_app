from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QHeaderView, QMessageBox, QHBoxLayout
)
from PySide6.QtCore import Qt
from database import Session as SessionMaker
from models import Supplier


class SuppliersPage(QWidget):
    def __init__(self, back_callback):
        super().__init__()
        self.back_callback = back_callback
        self.session = SessionMaker()
        self.active_edit_row = None  # Track currently edited row
        self.init_ui()
        self.load_suppliers()

    def init_ui(self):
        main_layout = QVBoxLayout(self)

        # ─── TOP BAR ─────────────────────────
        top_bar = QHBoxLayout()
        back_btn = QPushButton("← Back")
        back_btn.clicked.connect(self.back_callback)

        add_btn = QPushButton("Add Supplier")
        top_bar.addWidget(back_btn)
        top_bar.addStretch()
        top_bar.addWidget(add_btn)
        main_layout.addLayout(top_bar)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(10)
        self.table.setHorizontalHeaderLabels([
            "ID", "Name", "Description", "Address", "GST No",
            "Cell", "Alt Cell", "Bank Name", "IFSC", "Actions"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(40)
        main_layout.addWidget(self.table)

        add_btn.clicked.connect(lambda _, t=self.table: self.add_supplier(t))

    # ─────────────────────────────── LOAD ───────────────────────────────
    def load_suppliers(self):
        self.table.blockSignals(True)
        self.table.setRowCount(0)

        suppliers = self.session.query(Supplier).all()
        for s in suppliers:
            row = self.table.rowCount()
            self.table.insertRow(row)

            # ID read-only
            id_item = QTableWidgetItem(str(s.id))
            id_item.setFlags(id_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(row, 0, id_item)

            # Other fields
            self.table.setItem(row, 1, QTableWidgetItem(s.name))
            self.table.setItem(row, 2, QTableWidgetItem(s.description or ""))
            self.table.setItem(row, 3, QTableWidgetItem(s.address or ""))
            self.table.setItem(row, 4, QTableWidgetItem(s.gst_number or ""))
            self.table.setItem(row, 5, QTableWidgetItem(s.cell or ""))
            self.table.setItem(row, 6, QTableWidgetItem(s.alt_cell or ""))
            self.table.setItem(row, 7, QTableWidgetItem(s.bank_name or ""))
            self.table.setItem(row, 8, QTableWidgetItem(s.bank_ifsc or ""))

            # Actions
            del_btn = QPushButton("Delete")
            del_btn.clicked.connect(lambda _, sup=s: self.delete_supplier(sup))
            self.table.setCellWidget(row, 9, del_btn)

        self.set_rows_editable(self.table, self.active_edit_row)
        self.table.blockSignals(False)

    # ─────────────────────────────── ADD ───────────────────────────────
    def add_supplier(self, table):
        if self.active_edit_row is not None:
            QMessageBox.warning(self, "Edit in progress", "Please save the current row before editing another.")
            return

        row = table.rowCount()
        table.insertRow(row)

        # Editable cells
        for col in range(1, 9):  # columns Name -> IFSC
            table.setItem(row, col, QTableWidgetItem(""))

        # Actions: Save button
        save_btn = QPushButton("Save")
        save_btn.clicked.connect(lambda _, r=row, t=table: self.save_new_supplier(r, t))
        table.setCellWidget(row, 9, save_btn)

        # Focus first editable cell
        table.setCurrentCell(row, 1)
        table.editItem(table.item(row, 1))

        # Set active edit row
        self.active_edit_row = row
        self.set_rows_editable(table, row)

    def save_new_supplier(self, row, table):
        items = [table.item(row, col) for col in range(1, 9)]
        if not items[0] or not items[0].text().strip():
            QMessageBox.warning(self, "Incomplete Data", "Supplier Name is required!")
            return

        supplier = Supplier(
            name=items[0].text().strip(),
            description=items[1].text().strip() if items[1] else "",
            address=items[2].text().strip() if items[2] else "",
            gst_number=items[3].text().strip() if items[3] else "",
            cell=items[4].text().strip() if items[4] else "",
            alt_cell=items[5].text().strip() if items[5] else "",
            bank_name=items[6].text().strip() if items[6] else "",
            bank_ifsc=items[7].text().strip() if items[7] else "",
        )

        self.session.add(supplier)
        self.session.commit()
        self.active_edit_row = None
        self.load_suppliers()

    # ─────────────────────────────── DELETE ───────────────────────────────
    def delete_supplier(self, supplier):
        reply = QMessageBox.question(
            self, "Confirm Delete", f"Delete supplier '{supplier.name}'?"
        )
        if reply != QMessageBox.Yes:
            return

        self.session.delete(supplier)
        self.session.commit()
        self.load_suppliers()

    # ─────────────────────────────── HELPER ───────────────────────────────
    def set_rows_editable(self, table, active_row):
        """Only allow active_row to be editable; others selectable but not editable."""
        for row in range(table.rowCount()):
            for col in range(1, 9):
                item = table.item(row, col)
                if item:
                    flags = item.flags()
                    if row == active_row:
                        item.setFlags(flags | Qt.ItemIsEditable)
                    else:
                        item.setFlags((flags | Qt.ItemIsSelectable | Qt.ItemIsEnabled) & ~Qt.ItemIsEditable)
