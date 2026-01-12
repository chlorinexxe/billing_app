# ui/generate_bill/generate_bill_page.py
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QTableWidget,
    QTableWidgetItem, QPushButton, QHeaderView, QMessageBox , QInputDialog
)
from PySide6.QtCore import Qt
from database import Session as SessionMaker
from models import Supplier, Customer, Product, Invoice, InvoiceItem
from datetime import datetime

class GenerateBillPage(QWidget):
    def __init__(self, back_callback):
        super().__init__()
        self.back_callback = back_callback
        self.session = SessionMaker()
        self.active_edit_row = None

        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)

        # ─── TOP BAR ───
        top_bar = QHBoxLayout()
        back_btn = QPushButton("← Back")
        back_btn.clicked.connect(self.back_callback)
        top_bar.addWidget(back_btn)
        top_bar.addStretch()
        layout.addLayout(top_bar)

        # ─── Supplier Selection ───
        supplier_layout = QHBoxLayout()
        supplier_label = QLabel("Supplier:")
        self.supplier_dropdown = QComboBox()
        self.load_suppliers()
        self.supplier_dropdown.currentIndexChanged.connect(self.on_supplier_change)

        supplier_layout.addWidget(supplier_label)
        supplier_layout.addWidget(self.supplier_dropdown)
        layout.addLayout(supplier_layout)

        # Supplier details display
        self.supplier_details = QLabel("GST: ")
        layout.addWidget(self.supplier_details)

        # ─── Customer Selection ───
        customer_layout = QHBoxLayout()
        customer_label = QLabel("Customer:")
        self.customer_dropdown = QComboBox()
        self.load_customers()
        self.customer_dropdown.currentIndexChanged.connect(self.on_customer_change)

        customer_layout.addWidget(customer_label)
        customer_layout.addWidget(self.customer_dropdown)
        layout.addLayout(customer_layout)

        # Customer details display
        self.customer_details = QLabel("Phone: | Address: | GST: ")
        layout.addWidget(self.customer_details)

        # ─── Products Table ───
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["S.No", "Product Name", "Qty", "Price", "Actions"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False)
        layout.addWidget(self.table)

        # Add product button
        add_product_btn = QPushButton("Add Product")
        add_product_btn.clicked.connect(lambda: self.add_product_row())
        layout.addWidget(add_product_btn)

        # Generate bill button
        generate_btn = QPushButton("Generate Bill")
        generate_btn.clicked.connect(self.generate_bill)
        layout.addWidget(generate_btn)

    # ─── Data Loading ───
    def load_suppliers(self):
        self.supplier_dropdown.clear()
        suppliers = self.session.query(Supplier).all()
        self.suppliers_map = {s.name: s for s in suppliers}
        for s in suppliers:
            self.supplier_dropdown.addItem(s.name)

    def load_customers(self):
        self.customer_dropdown.clear()
        customers = self.session.query(Customer).all()
        self.customers_map = {c.name: c for c in customers}
        for c in customers:
            self.customer_dropdown.addItem(c.name)
        self.customer_dropdown.addItem("Add New Customer")  # option to add

    # ─── Handlers ───
    def on_supplier_change(self):
        name = self.supplier_dropdown.currentText()
        supplier = self.suppliers_map.get(name)
        if supplier:
            self.supplier_details.setText(f"GST: {supplier.gst_number or ''}")

    def on_customer_change(self):
        name = self.customer_dropdown.currentText()
        if name == "Add New Customer":
            self.add_new_customer_inline()
        else:
            customer = self.customers_map.get(name)
            if customer:
                self.customer_details.setText(
                    f"Phone: {customer.phone or ''} | Address: {customer.address or ''} | GST: {customer.gst_number or ''}"
                )

    # ─── Inline Product Row ───
    def add_product_row(self):
        if self.active_edit_row is not None:
            QMessageBox.warning(self, "Edit in progress", "Save the current row before editing another.")
            return

        row = self.table.rowCount()
        self.table.insertRow(row)

        self.table.setItem(row, 0, QTableWidgetItem(str(row + 1)))  # S.No
        self.table.setItem(row, 1, QTableWidgetItem(""))  # Product Name
        self.table.setItem(row, 2, QTableWidgetItem("1"))  # Qty default 1
        self.table.setItem(row, 3, QTableWidgetItem("0.0"))  # Price default 0.0

        save_btn = QPushButton("Save")
        save_btn.clicked.connect(lambda _, r=row: self.save_product_row(r))
        self.table.setCellWidget(row, 4, save_btn)

        self.active_edit_row = row
        self.set_rows_editable(row)

    def save_product_row(self, row):
        name_item = self.table.item(row, 1)
        qty_item = self.table.item(row, 2)
        price_item = self.table.item(row, 3)

        if not name_item or not qty_item or not price_item:
            return

        name = name_item.text().strip()
        if not name:
            QMessageBox.warning(self, "Incomplete Data", "Product name is required")
            return

        try:
            qty = float(qty_item.text())
            price = float(price_item.text())
        except ValueError:
            QMessageBox.warning(self, "Invalid Data", "Quantity and Price must be numbers")
            return

        # Check if product exists, else create
        product = self.session.query(Product).filter_by(name=name).first()
        if not product:
            product = Product(name=name, price=price, category=None)
            self.session.add(product)
            self.session.commit()

        # Reset editing
        self.active_edit_row = None
        self.set_rows_editable(None)

    def set_rows_editable(self, active_row):
        for row in range(self.table.rowCount()):
            for col in range(1, 4):  # Product name, qty, price
                item = self.table.item(row, col)
                if item:
                    flags = item.flags()
                    if row == active_row:
                        item.setFlags(flags | Qt.ItemIsEditable)
                    else:
                        item.setFlags((flags | Qt.ItemIsSelectable | Qt.ItemIsEnabled) & ~Qt.ItemIsEditable)

    # ─── Add new customer inline ───
    def add_new_customer_inline(self):
        # For simplicity, pop up a dialog for now
        name, ok = QInputDialog.getText(self, "New Customer", "Customer Name:")
        if not ok or not name:
            return
        phone, ok = QInputDialog.getText(self, "Phone (optional):")
        if not ok:
            phone = ""
        address, ok = QInputDialog.getText(self, "Address (optional):")
        if not ok:
            address = ""
        gst, ok = QInputDialog.getText(self, "GST No (optional):")
        if not ok:
            gst = ""

        customer = Customer(name=name, phone=phone, address=address, gst_number=gst)
        self.session.add(customer)
        self.session.commit()
        self.load_customers()
        self.customer_dropdown.setCurrentText(name)

    # ─── Generate Bill Placeholder ───
    def generate_bill(self):
        QMessageBox.information(self, "Info", "Bill generation logic will come here.")
