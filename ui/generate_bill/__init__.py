from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
    QTableWidget, QTableWidgetItem, QPushButton, QHeaderView,
    QMessageBox, QLineEdit
)
from PySide6.QtCore import Qt
from database import Session as SessionMaker
from models import Supplier, Customer, Product, Invoice

class GenerateBillPage(QWidget):
    def __init__(self, back_callback):
        super().__init__()
        self.back_callback = back_callback
        self.session = SessionMaker()
        self.active_edit_row = None  # Track currently editing row
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)

        # ===== TOP BAR =====
        top_bar = QHBoxLayout()
        back_btn = QPushButton("← Back")
        back_btn.clicked.connect(self.back_callback)
        top_bar.addWidget(back_btn)
        top_bar.addStretch()
        layout.addLayout(top_bar)

        # ===== SUPPLIER SELECTION =====
        supplier_layout = QHBoxLayout()
        supplier_layout.addWidget(QLabel("Supplier:"))

        self.supplier_dropdown = QComboBox()
        self.load_suppliers()
        self.supplier_dropdown.currentIndexChanged.connect(self.populate_supplier_details)
        supplier_layout.addWidget(self.supplier_dropdown)

        self.supplier_details = QLabel("GST No: ")
        supplier_layout.addWidget(self.supplier_details)
        layout.addLayout(supplier_layout)

        # ===== CUSTOMER SELECTION =====
        customer_layout = QHBoxLayout()
        customer_layout.addWidget(QLabel("Customer:"))

        self.customer_dropdown = QComboBox()
        self.load_customers()
        customer_layout.addWidget(self.customer_dropdown)

        self.customer_name_input = QLineEdit()
        self.customer_name_input.setPlaceholderText("New customer name")
        customer_layout.addWidget(self.customer_name_input)

        layout.addLayout(customer_layout)

        # ===== PRODUCTS TABLE =====
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["S.No", "Product", "Price", "HSN", "Actions"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False)
        layout.addWidget(self.table)

        # ===== ADD PRODUCT BUTTON =====
        add_btn = QPushButton("Add Product")
        add_btn.clicked.connect(self.add_product_row)
        layout.addWidget(add_btn)

        # ===== GENERATE BILL BUTTON =====
        generate_btn = QPushButton("Generate Bill")
        generate_btn.clicked.connect(self.generate_bill)
        layout.addWidget(generate_btn)

    # ---------------- LOAD SUPPLIERS ----------------
    def load_suppliers(self):
        self.supplier_dropdown.clear()
        suppliers = self.session.query(Supplier).all()
        self.suppliers_list = suppliers
        for s in suppliers:
            self.supplier_dropdown.addItem(s.name, s.id)
        self.populate_supplier_details()

    def populate_supplier_details(self):
        index = self.supplier_dropdown.currentIndex()
        if index >= 0 and index < len(self.suppliers_list):
            s = self.suppliers_list[index]
            self.supplier_details.setText(f"GST No: {s.gst_number or ''}")
        else:
            self.supplier_details.setText("GST No: ")

    # ---------------- LOAD CUSTOMERS ----------------
    def load_customers(self):
        self.customer_dropdown.clear()
        customers = self.session.query(Customer).all()
        self.customers_list = customers
        for c in customers:
            self.customer_dropdown.addItem(c.name, c.id)

    # ---------------- ADD PRODUCT ROW ----------------
    def add_product_row(self):
        if self.active_edit_row is not None:
            QMessageBox.warning(self, "Edit in progress", "Please save the current row first.")
            return

        row = self.table.rowCount()
        self.table.insertRow(row)

        # S.No
        self.table.setItem(row, 0, QTableWidgetItem(str(row + 1)))
        self.table.item(row, 0).setFlags(Qt.ItemIsEnabled)

        # Product (editable)
        self.table.setItem(row, 1, QTableWidgetItem(""))
        # Price
        self.table.setItem(row, 2, QTableWidgetItem(""))
        # HSN
        self.table.setItem(row, 3, QTableWidgetItem(""))

        # Actions: Save button
        save_btn = QPushButton("Save")
        save_btn.clicked.connect(lambda _, r=row: self.save_product_row(r))
        self.table.setCellWidget(row, 4, save_btn)

        # Mark active row
        self.active_edit_row = row
        self.set_rows_editable(row)

    def save_product_row(self, row):
        product_item = self.table.item(row, 1)
        price_item = self.table.item(row, 2)
        hsn_item = self.table.item(row, 3)

        if not product_item or not price_item:
            return

        name = product_item.text().strip()
        price_text = price_item.text().strip()
        hsn = hsn_item.text().strip() if hsn_item else ""

        if not name or not price_text:
            QMessageBox.warning(self, "Incomplete Data", "Product name and price are required.")
            return

        try:
            price = float(price_text)
        except ValueError:
            QMessageBox.warning(self, "Invalid Input", "Price must be a number.")
            return

        # Check if product exists
        product = self.session.query(Product).filter_by(name=name).first()
        if not product:
            product = Product(name=name, price=price, hsn=hsn, category="Misc")
            self.session.add(product)
            self.session.commit()

        # Reset active row
        self.active_edit_row = None
        self.set_rows_editable(None)
        # Refresh table S.No
        self.refresh_sno()

    # ---------------- ENABLE/DISABLE ROW EDITING ----------------
    def set_rows_editable(self, active_row):
        for row in range(self.table.rowCount()):
            for col in range(1, 4):
                item = self.table.item(row, col)
                if item:
                    flags = item.flags()
                    if row == active_row:
                        item.setFlags(flags | Qt.ItemIsEditable)
                    else:
                        item.setFlags((flags | Qt.ItemIsSelectable | Qt.ItemIsEnabled) & ~Qt.ItemIsEditable)

    # ---------------- REFRESH SERIAL NUMBERS ----------------
    def refresh_sno(self):
        for i in range(self.table.rowCount()):
            self.table.item(i, 0).setText(str(i + 1))

    # ---------------- GENERATE BILL ----------------
    def generate_bill(self):
        # Get supplier
        supplier_index = self.supplier_dropdown.currentIndex()
        supplier = self.suppliers_list[supplier_index] if supplier_index >= 0 else None

        # Get customer
        customer_index = self.customer_dropdown.currentIndex()
        if customer_index >= 0:
            customer = self.customers_list[customer_index]
        else:
            # New customer
            name = self.customer_name_input.text().strip()
            if not name:
                QMessageBox.warning(self, "Customer Required", "Please select or enter a customer.")
                return
            customer = Customer(name=name)
            self.session.add(customer)
            self.session.commit()
            self.load_customers()  # refresh dropdown

        # Gather products
        products = []
        for row in range(self.table.rowCount()):
            p_name = self.table.item(row, 1).text()
            p_price = float(self.table.item(row, 2).text())
            p_hsn = self.table.item(row, 3).text()
            products.append({
                "name": p_name,
                "price": p_price,
                "hsn": p_hsn
            })

        # Save invoice to DB
        invoice = Invoice(
            customer_id=customer.id,
            supplier_id=supplier.id if supplier else None
        )
        self.session.add(invoice)
        self.session.commit()

        QMessageBox.information(self, "Bill Generated", "Invoice has been saved!")

        # Clear table for next bill
        self.table.setRowCount(0)
        self.customer_name_input.clear()
