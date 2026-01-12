from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QHeaderView, QMessageBox, QHBoxLayout
)
from PySide6.QtCore import Qt
from database import Session as SessionMaker
from models import Customer


class CustomersPage(QWidget):
    def __init__(self, back_callback):
        super().__init__()
        self.back_callback = back_callback
        self.session = SessionMaker()
        self.active_edit_row = None  # Track the row being added/edited
        self.init_ui()
        self.load_customers()

    def init_ui(self):
        main_layout = QVBoxLayout(self)

        # ─── TOP BAR ─────────────────────────
        top_bar = QHBoxLayout()
        back_btn = QPushButton("← Back")
        back_btn.clicked.connect(self.back_callback)

        add_btn = QPushButton("Add Customer")
        top_bar.addWidget(back_btn)
        top_bar.addStretch()
        top_bar.addWidget(add_btn)
        main_layout.addLayout(top_bar)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(
            ["ID", "Name", "Phone", "Address", "GST No", "Actions"]
        )
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(40)
        main_layout.addWidget(self.table)

        add_btn.clicked.connect(lambda _, t=self.table: self.add_customer_inline(t))

    # ─────────────────────────────── LOAD ───────────────────────────────
    def load_customers(self):
        self.table.blockSignals(True)
        self.table.setRowCount(0)

        customers = self.session.query(Customer).all()
        for c in customers:
            row = self.table.rowCount()
            self.table.insertRow(row)

            # ID read-only
            id_item = QTableWidgetItem(str(c.id))
            id_item.setFlags(id_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(row, 0, id_item)

            self.table.setItem(row, 1, QTableWidgetItem(c.name))
            self.table.setItem(row, 2, QTableWidgetItem(c.phone or ""))
            self.table.setItem(row, 3, QTableWidgetItem(c.address or ""))
            self.table.setItem(row, 4, QTableWidgetItem(c.gst_number or ""))

            # Actions: Delete
            del_btn = QPushButton("Delete")
            del_btn.clicked.connect(lambda _, cust=c: self.delete_customer(cust))
            self.table.setCellWidget(row, 5, del_btn)

        # Lock non-active rows
        self.set_rows_editable(self.table, self.active_edit_row)
        self.table.blockSignals(False)

    # ─────────────────────────────── ADD INLINE ───────────────────────────────
    def add_customer_inline(self, table):
        if self.active_edit_row is not None:
            QMessageBox.warning(self, "Edit in progress", "Please save the current row before editing another.")
            return

        row = table.rowCount()
        table.insertRow(row)

        # Editable cells: Name, Phone, Address, GST
        for col in range(1, 5):
            table.setItem(row, col, QTableWidgetItem(""))

        # Actions: Save button
        save_btn = QPushButton("Save")
        save_btn.clicked.connect(lambda _, r=row, t=table: self.save_new_customer(r, t))
        table.setCellWidget(row, 5, save_btn)

        # Focus first cell
        table.setCurrentCell(row, 1)
        table.editItem(table.item(row, 1))

        # Set active edit row
        self.active_edit_row = row
        self.set_rows_editable(table, row)

    def save_new_customer(self, row, table):
        items = [table.item(row, col) for col in range(1, 5)]
        if not items[0] or not items[0].text().strip():
            QMessageBox.warning(self, "Incomplete Data", "Customer Name is required!")
            return

        customer = Customer(
            name=items[0].text().strip(),
            phone=items[1].text().strip() if items[1] else "",
            address=items[2].text().strip() if items[2] else "",
            gst_number=items[3].text().strip() if items[3] else ""
        )

        self.session.add(customer)
        self.session.commit()
        self.active_edit_row = None
        self.load_customers()

    # ─────────────────────────────── DELETE ───────────────────────────────
    def delete_customer(self, customer):
        reply = QMessageBox.question(
            self, "Confirm Delete", f"Delete customer '{customer.name}'?"
        )
        if reply != QMessageBox.Yes:
            return

        self.session.delete(customer)
        self.session.commit()
        self.load_customers()

    # ─────────────────────────────── HELPER ───────────────────────────────
    def set_rows_editable(self, table, active_row):
        """Only allow active_row to be editable; others selectable but not editable."""
        for row in range(table.rowCount()):
            for col in range(1, 5):
                item = table.item(row, col)
                if item:
                    flags = item.flags()
                    if row == active_row:
                        item.setFlags(flags | Qt.ItemIsEditable)
                    else:
                        item.setFlags((flags | Qt.ItemIsSelectable | Qt.ItemIsEnabled) & ~Qt.ItemIsEditable)
