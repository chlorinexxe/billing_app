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
        self.active_edit_row = None
        self.init_ui()
        self.load_suppliers()

    # ───────────────────────── UI ─────────────────────────
    def init_ui(self):
        main_layout = QVBoxLayout(self)

        # Top bar
        top_bar = QHBoxLayout()
        back_btn = QPushButton("← Back")
        back_btn.clicked.connect(self.handle_back)

        add_btn = QPushButton("➕ Add Supplier")
        add_btn.clicked.connect(self.add_supplier)

        top_bar.addWidget(back_btn)
        top_bar.addStretch()
        top_bar.addWidget(add_btn)
        main_layout.addLayout(top_bar)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(11)
        self.table.setHorizontalHeaderLabels([
            "ID", "Name", "Description", "Address", "State", "GST No",
            "Cell", "Alt Cell", "Bank Name", "IFSC", "Actions"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(40)
        main_layout.addWidget(self.table)
        self.table.cellDoubleClicked.connect(self.start_edit_existing_supplier)

    # ───────────────────────── LOAD ─────────────────────────
    def load_suppliers(self):
        self.table.blockSignals(True)
        self.table.setRowCount(0)

        suppliers = self.session.query(Supplier).all()
        for s in suppliers:
            row = self.table.rowCount()
            self.table.insertRow(row)

            # ID (read-only)
            id_item = QTableWidgetItem(str(s.id))
            id_item.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
            self.table.setItem(row, 0, id_item)

            self.table.setItem(row, 1, QTableWidgetItem(s.name))
            self.table.setItem(row, 2, QTableWidgetItem(s.description or ""))
            self.table.setItem(row, 3, QTableWidgetItem(s.address or ""))
            self.table.setItem(row, 4, QTableWidgetItem(s.state or ""))
            self.table.setItem(row, 5, QTableWidgetItem(s.gst_number or ""))
            self.table.setItem(row, 6, QTableWidgetItem(s.cell or ""))
            self.table.setItem(row, 7, QTableWidgetItem(s.alt_cell or ""))
            self.table.setItem(row, 8, QTableWidgetItem(s.bank_name or ""))
            self.table.setItem(row, 9, QTableWidgetItem(s.bank_ifsc or ""))

            del_btn = QPushButton("🗑 Delete")
            del_btn.clicked.connect(lambda _, sup=s: self.delete_supplier(sup))
            self.table.setCellWidget(row, 10, del_btn)

        self.set_rows_editable(None)
        self.table.blockSignals(False)

    # ───────────────────────── ADD ─────────────────────────
    def add_supplier(self):
        if self.active_edit_row is not None:
            QMessageBox.warning(
                self, "Edit in progress",
                "Please save the current supplier before adding another."
            )
            return

        row = self.table.rowCount()
        self.table.insertRow(row)

        # ID empty (read-only)
        id_item = QTableWidgetItem("")
        id_item.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
        self.table.setItem(row, 0, id_item)

        # Editable fields
        for col in range(1, 10):
            self.table.setItem(row, col, QTableWidgetItem(""))

        save_btn = QPushButton("💾 Save")
        save_btn.clicked.connect(lambda _, r=row: self.save_new_supplier(r))
        self.table.setCellWidget(row, 10, save_btn)

        self.active_edit_row = row
        self.set_rows_editable(row)

        self.table.setCurrentCell(row, 1)
        self.table.editItem(self.table.item(row, 1))

    # ───────────────────────── SAVE ─────────────────────────
    def save_new_supplier(self, row):
        name_item = self.table.item(row, 1)
        if not name_item or not name_item.text().strip():
            QMessageBox.warning(self, "Validation Error", "Supplier name is required.")
            return

        supplier = Supplier(
            name=name_item.text().strip(),
            description=self.table.item(row, 2).text().strip(),
            address=self.table.item(row, 3).text().strip(),
            state=self.table.item(row, 4).text().strip(),
            gst_number=self.table.item(row, 5).text().strip(),
            cell=self.table.item(row, 6).text().strip(),
            alt_cell=self.table.item(row, 7).text().strip(),
            bank_name=self.table.item(row, 8).text().strip(),
            bank_ifsc=self.table.item(row, 9).text().strip(),
        )

        self.session.add(supplier)
        self.session.commit()

        self.active_edit_row = None
        self.load_suppliers()

    # ───────────────────────── DELETE ─────────────────────────
    def delete_supplier(self, supplier):
        reply = QMessageBox.question(
            self, "Confirm Delete",
            f"Delete supplier '{supplier.name}'?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.session.delete(supplier)
            self.session.commit()
            self.load_suppliers()

    # ───────────────────────── HELPERS ─────────────────────────
    def set_rows_editable(self, active_row):
        for row in range(self.table.rowCount()):
            for col in range(1, 10):
                item = self.table.item(row, col)
                if not item:
                    continue

                if active_row == row:
                    item.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled | Qt.ItemIsEditable)
                else:
                    item.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)


    def start_edit_existing_supplier(self, row, column):
        if self.active_edit_row is not None:
            QMessageBox.warning(
                self,
                "Edit in progress",
                "Please save or cancel the current edit first."
            )
            return

        self.active_edit_row = row
        self.set_rows_editable(row)

        # Replace Delete button with Save + Cancel
        action_layout = QHBoxLayout()
        action_widget = QWidget()

        save_btn = QPushButton("💾 Save")
        cancel_btn = QPushButton("✖ Cancel")

        save_btn.clicked.connect(lambda _, r=row: self.save_existing_supplier(r))
        cancel_btn.clicked.connect(self.load_suppliers)

        action_layout.addWidget(save_btn)
        action_layout.addWidget(cancel_btn)
        action_layout.setContentsMargins(0, 0, 0, 0)
        action_widget.setLayout(action_layout)

        self.table.setCellWidget(row, 10, action_widget)

    def save_existing_supplier(self, row):
        supplier_id = int(self.table.item(row, 0).text())
        supplier = self.session.query(Supplier).get(supplier_id)

        supplier.name = self.table.item(row, 1).text().strip()
        supplier.description = self.table.item(row, 2).text().strip()
        supplier.address = self.table.item(row, 3).text().strip()
        supplier.state = self.table.item(row, 4).text().strip()
        supplier.gst_number = self.table.item(row, 5).text().strip()
        supplier.cell = self.table.item(row, 6).text().strip()
        supplier.alt_cell = self.table.item(row, 7).text().strip()
        supplier.bank_name = self.table.item(row, 8).text().strip()
        supplier.bank_ifsc = self.table.item(row, 9).text().strip()

        self.session.commit()
        self.active_edit_row = None
        self.load_suppliers()


    def handle_back(self):
        if self.active_edit_row is not None:
            reply = QMessageBox.question(
                self,
                "Discard changes?",
                "You have unsaved changes. Discard them and go back?",
                QMessageBox.Yes | QMessageBox.No
            )

            if reply == QMessageBox.No:
                return

            # Discard unsaved row
            self.active_edit_row = None
            self.load_suppliers()

        self.back_callback()
