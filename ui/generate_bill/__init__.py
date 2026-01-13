from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
    QTableWidget, QTableWidgetItem, QPushButton, QHeaderView,
    QMessageBox
)
from PySide6.QtCore import Qt
from database import Session as SessionMaker
from models import Supplier, Customer, Product, Invoice


class GenerateBillPage(QWidget):
    def __init__(self, back_callback):
        super().__init__()
        self.back_callback = back_callback
        self.session = SessionMaker()

        self.init_ui()

    # ---------------- UI ----------------
    def init_ui(self):
        layout = QVBoxLayout(self)

        # ---------- SUPPLIER ----------
        supplier_layout = QHBoxLayout()
        supplier_layout.addWidget(QLabel("Select Supplier:"))

        self.supplier_dropdown = QComboBox()
        self.supplier_dropdown.currentIndexChanged.connect(self.populate_supplier_details)
        supplier_layout.addWidget(self.supplier_dropdown)

        self.supplier_details = QLabel("GST No:")
        supplier_layout.addWidget(self.supplier_details)

        layout.addLayout(supplier_layout)

        # ---------- CUSTOMER ----------
        customer_layout = QHBoxLayout()
        customer_layout.addWidget(QLabel("Select Customer:"))

        self.customer_dropdown = QComboBox()
        customer_layout.addWidget(self.customer_dropdown)

        layout.addLayout(customer_layout)

        # ---------- PRODUCT TABLE ----------
        self.products_table = QTableWidget()
        self.products_table.setColumnCount(6)
        self.products_table.setHorizontalHeaderLabels(
            ["S.No", "Product", "Rate", "Qty", "HSN", "Taxable Value"]
        )
        self.products_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.products_table.verticalHeader().setVisible(False)
        self.products_table.verticalHeader().setDefaultSectionSize(40)
        layout.addWidget(self.products_table)
        self.products_table.itemChanged.connect(self.recalculate_taxable_value)


        total_layout = QHBoxLayout()

        self.taxable_total_label = QLabel("Total Taxable Value:")
        self.taxable_total_amount = QLabel("₹ 0.00")

        font = self.taxable_total_amount.font()
        font.setBold(True)
        self.taxable_total_amount.setFont(font)

        total_layout.addStretch()
        total_layout.addWidget(self.taxable_total_label)
        total_layout.addWidget(self.taxable_total_amount)

        layout.addLayout(total_layout)


        # ---------- BUTTONS ----------
        add_row_layout = QHBoxLayout()

        add_btn = QPushButton("➕")
        add_btn.setFixedSize(40, 40)
        add_btn.setToolTip("Add Product")
        add_btn.clicked.connect(self.add_product_row)

        add_row_layout.addStretch()
        add_row_layout.addWidget(add_btn)
        add_row_layout.addStretch()

        layout.addLayout(add_row_layout)


        generate_btn = QPushButton("Generate Bill")
        generate_btn.clicked.connect(self.generate_bill)
        layout.addWidget(generate_btn)

        # ---------- LOAD DATA ----------
        self.load_products()
        self.load_suppliers()
        self.load_customers()

    # ---------------- LOADERS ----------------
    def load_products(self):
        products = self.session.query(Product).all()
        self.product_names = [p.name for p in products]
        self.products_map = {p.name: p for p in products}

    def load_suppliers(self):
        self.supplier_dropdown.clear()
        self.suppliers_list = self.session.query(Supplier).all()
        for s in self.suppliers_list:
            self.supplier_dropdown.addItem(s.name)
        self.populate_supplier_details()

    def load_customers(self):
        self.customer_dropdown.clear()
        self.customers_list = self.session.query(Customer).all()
        for c in self.customers_list:
            self.customer_dropdown.addItem(c.name)

    def populate_supplier_details(self):
        idx = self.supplier_dropdown.currentIndex()
        if idx >= 0 and idx < len(self.suppliers_list):
            s = self.suppliers_list[idx]
            self.supplier_details.setText(f"GST No: {s.gst_number or ''}")
        else:
            self.supplier_details.setText("GST No:")

    # ---------------- ADD PRODUCT ROW ----------------
    def add_product_row(self):
        row = self.products_table.rowCount()
        self.products_table.insertRow(row)

        # ---------- S.No ----------
        sno = QTableWidgetItem(str(row + 1))
        sno.setFlags(Qt.ItemIsEnabled)
        self.products_table.setItem(row, 0, sno)

        # ---------- PRODUCT ----------
        product_combo = QComboBox()
        product_combo.setEditable(True)
        product_combo.addItems(self.product_names)

        completer = product_combo.completer()
        completer.setFilterMode(Qt.MatchContains)
        completer.setCaseSensitivity(Qt.CaseInsensitive)

        product_combo.currentTextChanged.connect(
            lambda text, r=row: self.on_product_selected(text, r)
        )

        self.products_table.setCellWidget(row, 1, product_combo)

        # ---------- RATE ----------
        rate_item = QTableWidgetItem("")
        rate_item.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEditable | Qt.ItemIsEnabled)
        self.products_table.setItem(row, 2, rate_item)

        # ---------- QUANTITY ----------
        qty_item = QTableWidgetItem("1")
        qty_item.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEditable | Qt.ItemIsEnabled)
        self.products_table.setItem(row, 3, qty_item)

        # ---------- HSN ----------
        hsn_item = QTableWidgetItem("")
        hsn_item.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEditable | Qt.ItemIsEnabled)
        self.products_table.setItem(row, 4, hsn_item)

        # ---------- TAXABLE VALUE ----------
        taxable_item = QTableWidgetItem("0.00")
        taxable_item.setFlags(Qt.ItemIsEnabled)
        self.products_table.setItem(row, 5, taxable_item)

        # Recalculate when rate or qty changes


    def on_product_selected(self, product_name, row):
        product = self.products_map.get(product_name)

        rate_item = self.products_table.item(row, 2)
        qty_item = self.products_table.item(row, 3)
        hsn_item = self.products_table.item(row, 4)

        if product:
            rate_item.setText(str(product.price))
            hsn_item.setText(product.hsn or "")
        else:
            rate_item.setText("")
            hsn_item.setText("")

        self.update_row_total(row)

    def recalculate_taxable_value(self, item):
        row = item.row()
        if item.column() in (2, 3):  # Rate or Qty changed
            self.update_row_total(row)


    def update_row_total(self, row):
        rate_item = self.products_table.item(row, 2)
        qty_item = self.products_table.item(row, 3)
        taxable_item = self.products_table.item(row, 5)

        # Row not fully ready yet
        if not rate_item or not qty_item or not taxable_item:
            return

        try:
            rate = float(rate_item.text())
            qty = float(qty_item.text())
            total = rate * qty
        except Exception:
            total = 0.0

        self.products_table.blockSignals(True)
        taxable_item.setText(f"{total:.2f}")
        self.products_table.blockSignals(False)
        self.update_grand_total()


    # ---------------- S.NO REFRESH ----------------
    def refresh_sno(self):
        for i in range(self.products_table.rowCount()):
            self.products_table.item(i, 0).setText(str(i + 1))

    # ---------------- GENERATE BILL ----------------
    def generate_bill(self):
        if self.products_table.rowCount() == 0:
            QMessageBox.warning(self, "Empty", "Add at least one product")
            return

        supplier = self.suppliers_list[self.supplier_dropdown.currentIndex()]
        customer = self.customers_list[self.customer_dropdown.currentIndex()]

        invoice = Invoice(
            supplier=supplier,
            customer=customer
        )
        self.session.add(invoice)
        
        for row in range(self.products_table.rowCount()):
            combo = self.products_table.cellWidget(row, 1)
            name = combo.currentText().strip()

            rate = float(self.products_table.item(row, 2).text())
            qty = float(self.products_table.item(row, 3).text())
            hsn = self.products_table.item(row, 4).text()

            product = self.session.query(Product).filter_by(name=name).first()
            if not product:
                product = Product(
                    name=name,
                    price=rate,
                    hsn=hsn,
                    category="Uncategorized"
                )
                self.session.add(product)

        self.session.commit()

        QMessageBox.information(self, "Success", "Invoice generated successfully")

        self.products_table.setRowCount(0)


    def update_grand_total(self):
        total = 0.0
        for row in range(self.products_table.rowCount()):
            item = self.products_table.item(row, 5)
            if item:
                try:
                    total += float(item.text())
                except:
                    pass

        self.taxable_total_amount.setText(f"₹ {total:.2f}")
