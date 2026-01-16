# ui/assets/__init__.py
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QGridLayout, QStackedWidget
)

from ui.assets.products import ProductsPage
from ui.assets.customers import CustomersPage
from ui.assets.bills import BillsPage
from ui.assets.suppliers import SuppliersPage


from ui.components.card import StatCard
from services.stats_service import get_asset_stats
from database import Session as SessionMaker


class AssetsPage(QWidget):
    def __init__(self):
        super().__init__()
        self.session = SessionMaker()

        # Stacked widget to switch between overview and detail pages
        self.stack = QStackedWidget(self)

        # ---------------- OVERVIEW ----------------
        self.overview_page = QWidget()
        self.setup_overview(self.overview_page)
        self.stack.addWidget(self.overview_page)

        # ---------------- DETAIL PAGES ----------------
        self.products_page = ProductsPage(back_callback=self.show_overview)
        self.customers_page = CustomersPage(back_callback=self.show_overview)
        self.bills_page = BillsPage(back_callback=self.show_overview)
        self.suppliers_page = SuppliersPage(back_callback=self.show_overview)

        

        self.stack.addWidget(self.products_page)
        self.stack.addWidget(self.customers_page)
        self.stack.addWidget(self.bills_page)
        self.stack.addWidget(self.suppliers_page)
        # ---------------- LAYOUT ----------------
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.addWidget(self.stack)

        # Show overview initially
        self.stack.setCurrentWidget(self.overview_page)

    # ---------------- OVERVIEW CARDS ----------------
    def setup_overview(self, page):
        main_layout = QVBoxLayout(page)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)

        # Grid wrapper
        grid_widget = QWidget()
        grid = QGridLayout(grid_widget)
        grid.setSpacing(20)
        grid.setContentsMargins(0, 0, 0, 0)

        stats = get_asset_stats(self.session)

        # Cards
        self.products_card = StatCard("Products", stats["products"])
        self.customers_card = StatCard("Customers", stats["customers"])
        self.bills_card = StatCard("Bills (This Month)", stats["bills_month"])
        self.suppliers_card = StatCard("Suppliers", stats["suppliers"])

        # 🔹 Make cards proper rectangles
        for card in (
            self.products_card,
            self.customers_card,
            self.bills_card,
            self.suppliers_card,
        ):
            card.setMinimumHeight(140)
            card.setMaximumHeight(160)
            card.setSizePolicy(
                card.sizePolicy().horizontalPolicy(),
                card.sizePolicy().verticalPolicy()
            )

        # Connect cards
        self.products_card.clicked.connect(self.goto_products)
        self.customers_card.clicked.connect(self.goto_customers)
        self.bills_card.clicked.connect(self.goto_bills)
        self.suppliers_card.clicked.connect(self.goto_suppliers)

        # 🔹 3 cards per row
        grid.addWidget(self.products_card, 0, 0)
        grid.addWidget(self.customers_card, 0, 1)
        grid.addWidget(self.bills_card, 0, 2)
        grid.addWidget(self.suppliers_card, 1, 0)

        # Equal column stretch (important)
        for col in range(3):
            grid.setColumnStretch(col, 1)

        main_layout.addWidget(grid_widget)
        main_layout.addStretch()


    # ---------------- NAVIGATION ----------------
    def goto_products(self):
        self.products_page.reload_products()  # refresh table
        self.stack.setCurrentWidget(self.products_page)

    def goto_customers(self):
        self.customers_page.load_customers()
        self.stack.setCurrentWidget(self.customers_page)

    def goto_bills(self):
        self.bills_page.load_bills()
        self.stack.setCurrentWidget(self.bills_page)
         
    def goto_suppliers(self):
        self.suppliers_page.load_suppliers()
        self.stack.setCurrentWidget(self.suppliers_page)


    def show_overview(self):
        self.stack.setCurrentWidget(self.overview_page)
        # Refresh stats every time we return
        stats = get_asset_stats(self.session)
        self.products_card.set_value(stats["products"])
        self.customers_card.set_value(stats["customers"])
        self.bills_card.set_value(stats["bills_month"])
        self.suppliers_card.set_value(stats["suppliers"])

