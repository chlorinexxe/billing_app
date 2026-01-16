from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QMessageBox,
    QScrollArea, QFrame
)
from PySide6.QtCore import Qt,QEvent,QTimer
from database import Session as SessionMaker

from .supplier_section import SupplierSection
from .customer_section import CustomerSection
from .totals_section import TotalsSection
from .product_table import ProductTable
from .bill_service import BillService


class GenerateBillPage(QWidget):
    def __init__(self, back_callback=None):
        super().__init__()

        self.session = SessionMaker()
        self.back_callback = back_callback
        self.bill_service = BillService(self.session)

        self.init_ui()
        self.load_master_data()

    # ───────────────── UI ─────────────────
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(6)
        layout.setContentsMargins(6, 6, 6, 6)

        # SUPPLIER
        self.supplier_section = SupplierSection(self.session)
        layout.addWidget(self.supplier_section)

        # CUSTOMER
        self.customer_section = CustomerSection(self.session)
        layout.addWidget(self.customer_section)

        # ✅ CREATE TOTALS FIRST
        self.totals_section = TotalsSection()

        # PRODUCT TABLE
    # Update connection
        self.products_table = ProductTable(
            on_total_change=self.totals_section.set_totals
        )

        # Sync widths whenever columns are resized
        self.products_table.horizontalHeader().sectionResized.connect(
            lambda: self.totals_section.sync_widths(self.products_table)
        )
        
        # Initial sync (delayed slightly to allow UI to render)

        QTimer.singleShot(100, lambda: self.totals_section.sync_widths(self.products_table))
        self.product_scroll = QScrollArea()
        self.product_scroll.setWidgetResizable(True)
        self.product_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.product_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.product_scroll.setWidget(self.products_table)

        # Main expanding widget
        layout.addWidget(self.product_scroll, 1)

        # SEPARATOR
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setFrameShadow(QFrame.Sunken)
        line.setStyleSheet("color: #444;")
        layout.addWidget(line)

        # TOTALS (now safe)
        layout.addWidget(self.totals_section)

        # BUTTONS
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        self.generate_btn = QPushButton("Generate Bill")
        self.back_btn = QPushButton("Back")

        btn_layout.addWidget(self.generate_btn)
        btn_layout.addWidget(self.back_btn)
        layout.addLayout(btn_layout)

        self.generate_btn.clicked.connect(self.generate_bill)
        if self.back_callback:
            self.back_btn.clicked.connect(self.back_callback)

        self.products_table.installEventFilter(self)
    def eventFilter(self, source, event):
        if source == self.products_table and event.type() == QEvent.Resize:
            # Only sync if the window is actually visible to avoid start-up crashes
            if self.isVisible():
                self.totals_section.sync_widths(self.products_table)
        return super().eventFilter(source, event)

    def showEvent(self, event):
        super().showEvent(event)
        # Initial sync once window appears
        self.totals_section.sync_widths(self.products_table)

    # Needed because totals_section is created later
    def totals_section_setter(self, value):
        self.totals_section.set_total(value)

    # ───────────────── DATA ─────────────────
    def load_master_data(self):
        self.supplier_section.load()
        self.customer_section.load()

        products = self.bill_service.get_products()
        self.products_table.reload_products(products)
        
        self.products_table.setRowCount(0) 
        self.products_table.add_row()
        
        # FORCE A REFRESH of the totals after the row is added
        self.products_table.update_total() 
        # FORCE A RESYNC of the footer layout
        QTimer.singleShot(50, lambda: self.totals_section.sync_widths(self.products_table))
    # ───────────────── ACTIONS ─────────────────
    def generate_bill(self):
        rows = self.products_table.get_rows_data()
        if not rows:
            QMessageBox.warning(self, "Error", "No products added.")
            return

        try:
            invoice_id = self.bill_service.create_invoice(
                supplier=self.supplier_section.get_selected(),
                customer_data=self.customer_section.get_data(),
                items=rows
            )
        except ValueError as e:
            QMessageBox.warning(self, "Error", str(e))
            return

        QMessageBox.information(
            self, "Success",
            f"Invoice #{invoice_id} generated successfully!"
        )

        self.products_table.clear()
        self.products_table.add_row()
        self.totals_section.reset()
