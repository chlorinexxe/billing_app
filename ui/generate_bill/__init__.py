from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QComboBox, QPushButton, QMessageBox,
    QLineEdit, QTextEdit , QGridLayout
)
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

        # ───────────────── UI ─────────────────
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignTop)
        layout.setSpacing(8)

        # ───── SUPPLIER ─────
        supplier_layout = QHBoxLayout()
        supplier_layout.addWidget(QLabel("Supplier:"))
        self.supplier_dropdown = QComboBox()
        supplier_layout.addWidget(self.supplier_dropdown)
        layout.addLayout(supplier_layout)

        self.supplier_details = QLabel("GST No:")
        layout.addWidget(self.supplier_details)

        self.supplier_dropdown.currentIndexChanged.connect(
            self.populate_supplier_details
        )

        # ───── CUSTOMER SECTION ─────
        customer_widget = QWidget()
        customer_widget.setStyleSheet("""
            QWidget {
                border: 1px solid #2f2f2f;
                border-radius: 6px;
                padding: 6px;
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

        customer_layout = QVBoxLayout(customer_widget)
        customer_layout.setSpacing(6)

        grid = QGridLayout()
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(6)

        # Column sizing
        grid.setColumnStretch(1, 2)
        grid.setColumnStretch(3, 1)

        # ───── Row 0 ─────
        grid.addWidget(QLabel("Customer Name"), 0, 0)
        self.customer_dropdown = QComboBox()
        self.customer_dropdown.setEditable(True)
        grid.addWidget(self.customer_dropdown, 0, 1)

        grid.addWidget(QLabel("Phone"), 0, 2)
        self.customer_phone = QLineEdit()
        grid.addWidget(self.customer_phone, 0, 3)

        # ───── Row 1 ─────
        grid.addWidget(QLabel("GST No"), 1, 0)
        self.customer_gst = QLineEdit()
        grid.addWidget(self.customer_gst, 1, 1)

        grid.addWidget(QLabel("State"), 1, 2)
        self.customer_state = QLineEdit()
        grid.addWidget(self.customer_state, 1, 3)

        # ───── Row 2 (ADDRESS — FIXED) ─────
        grid.addWidget(QLabel("Address"), 2, 0)

        self.customer_address = QLineEdit()
        self.customer_address.setPlaceholderText("Address")
        grid.addWidget(self.customer_address, 2, 1, 1, 3)  # span right side

        customer_layout.addLayout(grid)
        layout.addWidget(customer_widget)

        self.customer_dropdown.currentIndexChanged.connect(
            self.populate_customer_details
        )

        # ───── TOTAL ─────
        total_layout = QHBoxLayout()
        total_layout.addStretch()
        total_layout.addWidget(QLabel("Total Taxable Value:"))
        self.total_amount = QLabel("₹ 0.00")
        total_layout.addWidget(self.total_amount)
        layout.addLayout(total_layout)

        # ───── PRODUCTS ─────
        self.products_table = ProductTable(
            on_total_change=self.update_grand_total
        )
        layout.addWidget(self.products_table)

        # ───── BUTTONS ─────
        btn_layout = QHBoxLayout()
        self.generate_bill_button = QPushButton("Generate Bill")
        btn_layout.addWidget(self.generate_bill_button)

        self.back_button = QPushButton("Back")
        btn_layout.addWidget(self.back_button)
        layout.addLayout(btn_layout)

        if self.back_callback:
            self.back_button.clicked.connect(self.back_callback)

    # ───────────────── DATA ─────────────────
    def refresh_master_data(self):
        self.session.expire_all()

        # Suppliers
        self.suppliers = self.session.query(Supplier).all()
        self.supplier_dropdown.clear()
        for s in self.suppliers:
            self.supplier_dropdown.addItem(s.name)

        self.populate_supplier_details()

        # Customers
        self.customers = self.session.query(Customer).all()
        self.customer_dropdown.clear()
        for c in self.customers:
            self.customer_dropdown.addItem(c.name)

        # Products
        products = self.session.query(Product).all()
        product_map = {p.name: p for p in products}

        self.products_table.reload_products(product_map)
        self.products_table.clear()
        self.products_table.add_row()

        self.update_grand_total(0.0)

    def populate_supplier_details(self):
        idx = self.supplier_dropdown.currentIndex()
        if 0 <= idx < len(self.suppliers):
            gst = self.suppliers[idx].gst_number or ""
            self.supplier_details.setText(f"GST No: {gst}")
        else:
            self.supplier_details.setText("GST No:")

    def populate_customer_details(self):
        idx = self.customer_dropdown.currentIndex()

        if 0 <= idx < len(self.customers):
            c = self.customers[idx]
            self.customer_phone.setText(c.phone or "")
            self.customer_state.setText(c.state or "")
            self.customer_gst.setText(c.gst_number or "")
            self.customer_address.setText(c.address or "")
        else:
            self.customer_phone.clear()
            self.customer_state.clear()
            self.customer_gst.clear()
            self.customer_address.clear()

    def update_grand_total(self, total):
        self.total_amount.setText(f"₹ {total:.2f}")

    # ───────────────── BILL ─────────────────
    def generate_bill(self):
        rows = self.products_table.get_rows_data()
        if not rows:
            QMessageBox.warning(self, "Error", "No products added.")
            return

        # Supplier
        s_idx = self.supplier_dropdown.currentIndex()
        supplier = self.suppliers[s_idx]

        # Customer data
        name = self.customer_dropdown.currentText().strip()
        phone = self.customer_phone.text().strip()
        state = self.customer_state.text().strip()
        gst = self.customer_gst.text().strip()
        address = self.customer_address.toPlainText().strip()

        if not name:
            QMessageBox.warning(self, "Error", "Customer name required.")
            return

        # Existing or New Customer
        customer = self.session.query(Customer).filter_by(name=name).first()
        if not customer:
            customer = Customer(
                name=name,
                phone=phone,
                state=state,
                gst_number=gst,
                address=address
            )
            self.session.add(customer)
            self.session.commit()

        # Create Invoice
        invoice = Invoice(
            supplier_id=supplier.id,
            customer_id=customer.id
        )
        self.session.add(invoice)
        self.session.commit()

        # Items
        for r in rows:
            product = self.session.query(Product).filter_by(
                name=r["name"]
            ).first()
            if not product:
                continue

            item = InvoiceItem(
                invoice_id=invoice.id,
                product_id=product.id,
                quantity=r["qty"],
                rate=r["rate"]
            )
            self.session.add(item)

        self.session.commit()

        QMessageBox.information(
            self, "Success",
            f"Invoice #{invoice.id} generated successfully!"
        )

        # Reset
        self.products_table.clear()
        self.products_table.add_row()
        self.update_grand_total(0.0)
