from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QPushButton, QMessageBox
from PySide6.QtCore import Qt
from database import Session as SessionMaker
from models import Supplier, Customer, Product, Invoice, InvoiceItem
from .product_table import ProductTable

class GenerateBillPage(QWidget):
    def __init__(self, back_callback=None):
        super().__init__()
        self.back_callback = back_callback
        self.session = SessionMaker()

        self.suppliers = []
        self.customers = []

        self.init_ui()
        self.refresh_master_data()
        self.generate_bill_button.clicked.connect(self.generate_bill)

    # ───────────── UI ─────────────
    def init_ui(self):
        layout = QVBoxLayout(self)

        # ---------------- CREATE COMBOS ----------------
        self.supplier_dropdown = QComboBox()
        self.customer_dropdown = QComboBox()

        # ---------------- SUPPLIER SECTION ----------------
        supplier_layout = QHBoxLayout()
        supplier_layout.addWidget(QLabel("Select Supplier:"))
        supplier_layout.addWidget(self.supplier_dropdown)
        layout.addLayout(supplier_layout)

        # Supplier GST details
        self.supplier_details = QLabel("GST No:")
        layout.addWidget(self.supplier_details)

        # ---------------- CUSTOMER SECTION ----------------
        customer_layout = QHBoxLayout()
        customer_layout.addWidget(QLabel("Select Customer:"))
        customer_layout.addWidget(self.customer_dropdown)
        layout.addLayout(customer_layout)

        # ---------------- TOTAL LABEL ----------------
        self.total_amount = QLabel("₹ 0.00")
        total_layout = QHBoxLayout()
        total_layout.addStretch()
        total_layout.addWidget(QLabel("Grand Total:"))
        total_layout.addWidget(self.total_amount)
        layout.addLayout(total_layout)

        # ---------------- PRODUCTS TABLE ----------------
        self.products_table = ProductTable(on_total_change=self.update_grand_total)
        layout.addWidget(self.products_table)

        # ---------------- BUTTONS ----------------
        buttons_layout = QHBoxLayout()
        self.generate_bill_button = QPushButton("Generate Bill")
        buttons_layout.addWidget(self.generate_bill_button)
        self.back_button = QPushButton("Back")
        buttons_layout.addWidget(self.back_button)
        layout.addLayout(buttons_layout)

        # Connect back button if provided
        if self.back_callback:
            self.back_button.clicked.connect(self.back_callback)

        # Connect supplier dropdown to update GST automatically
        self.supplier_dropdown.currentIndexChanged.connect(self.populate_supplier_details)

    # ───────────── DATA ─────────────
    def refresh_master_data(self):
        """Reload suppliers, customers, and products; auto-fill first row"""
        self.session.expire_all()

        # ---------------- SUPPLIERS ----------------
        self.suppliers = self.session.query(Supplier).all()
        self.supplier_dropdown.clear()
        for s in self.suppliers:
            self.supplier_dropdown.addItem(s.name)
        self.populate_supplier_details()

        # ---------------- CUSTOMERS ----------------
        self.customers = self.session.query(Customer).all()
        self.customer_dropdown.clear()
        for c in self.customers:
            self.customer_dropdown.addItem(c.name)

        # ---------------- PRODUCTS ----------------
        products = self.session.query(Product).all()
        products_map = {p.name: p for p in products}
        self.products_table.reload_products(products_map)

        # Reset table
        self.products_table.clear()
        self.products_table.add_row()

        # ---------------- AUTO-FILL FIRST ROW ----------------
        if products:
            first_product_name = products[0].name
            first_row_combo = self.products_table.cellWidget(0, 2)
            if first_row_combo:
                first_row_combo.setCurrentText(first_product_name)
                self.products_table.populate_product(0, first_product_name)

        # Update total
        self.update_grand_total(0.0)

    def populate_supplier_details(self):
        """Update GST label based on selected supplier"""
        idx = self.supplier_dropdown.currentIndex()
        if 0 <= idx < len(self.suppliers):
            gst = self.suppliers[idx].gst_number or ""
            self.supplier_details.setText(f"GST No: {gst}")
        else:
            self.supplier_details.setText("GST No:")

    def update_grand_total(self, total):
        """Update the grand total label"""
        self.total_amount.setText(f"₹ {total:.2f}")


    def generate_bill(self):
        # Get product rows
        rows_data = self.products_table.get_rows_data()

        if not rows_data:
            QMessageBox.warning(self, "Error", "No products added to the bill.")
            return

        # Get selected supplier and customer
        supplier_idx = self.supplier_dropdown.currentIndex()
        customer_idx = self.customer_dropdown.currentIndex()

        supplier = self.suppliers[supplier_idx] if 0 <= supplier_idx < len(self.suppliers) else None
        customer = self.customers[customer_idx] if 0 <= customer_idx < len(self.customers) else None

        if not supplier or not customer:
            QMessageBox.warning(self, "Error", "Select both supplier and customer.")
            return

        # Create invoice without total_amount (matches your model)
        invoice = Invoice(
            supplier_id=supplier.id,
            customer_id=customer.id,
        )
        self.session.add(invoice)
        self.session.commit()  # So invoice.id is generated

        # Add items to invoice
        for row in rows_data:
            # Find the product in DB
            product = self.session.query(Product).filter_by(name=row['name']).first()
            if not product:
                continue

            item = InvoiceItem(
                invoice_id=invoice.id,
                product_id=product.id,
                rate=row['rate'],
                quantity=row['qty']
            )
            self.session.add(item)

        self.session.commit()

        QMessageBox.information(self, "Success", f"Invoice #{invoice.id} generated successfully!")

        # Reset table for next bill
        self.products_table.clear()
        self.products_table.add_row()
        self.update_grand_total(0.0)
