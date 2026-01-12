# ui/assets/products.py
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem, QPushButton,
    QHeaderView, QMessageBox, QTabWidget, QInputDialog, QLineEdit, QHBoxLayout
)
from PySide6.QtCore import Qt
from database import Session as SessionMaker
from models import Product


class ProductsPage(QWidget):
    def __init__(self, back_callback):
        super().__init__()
        self.back_callback = back_callback
        self.session = SessionMaker()
        self.active_edit_row = None  # Track the currently edited row
        self.init_ui()
        self.reload_products()

    def init_ui(self):
        main_layout = QVBoxLayout(self)

        # ─── TOP BAR ─────────────────────────
        top_bar = QHBoxLayout()
        back_btn = QPushButton("← Back")
        back_btn.clicked.connect(self.back_callback)
        add_cat_btn = QPushButton("Add Category")
        add_cat_btn.clicked.connect(self.add_category)

        top_bar.addWidget(back_btn)
        top_bar.addStretch()
        top_bar.addWidget(add_cat_btn)
        main_layout.addLayout(top_bar)

        # ─── TABS ────────────────────────────
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)

    # ─────────────────────────────────────────────
    def reload_products(self):
        """Reload all categories and their products into tabs."""
        self.tabs.clear()
        categories = set(
            p.category for p in self.session.query(Product).all() if p.category
        )
        for cat in categories:
            self.create_category_tab(cat)

    def create_category_tab(self, category_name):
        tab = QWidget()
        main_layout = QVBoxLayout(tab)

        # Top row: Add Product button aligned to right
        top_row = QHBoxLayout()
        top_row.addStretch()
        add_btn = QPushButton("Add Product")
        top_row.addWidget(add_btn)
        main_layout.addLayout(top_row)

        # Table
        table = QTableWidget()
        table.setColumnCount(5)
        table.setHorizontalHeaderLabels(["ID", "Name", "Price", "HSN", "Actions"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.verticalHeader().setVisible(False)
        table.verticalHeader().setDefaultSectionSize(40)
        main_layout.addWidget(table)

        # Connect Add button
        add_btn.clicked.connect(lambda _, t=table, c=category_name: self.add_product(t, c))

        self.tabs.addTab(tab, category_name)
        self.load_products_by_category(table, category_name)

    def load_products_by_category(self, table, category):
        """Load products for a given category into the table."""
        table.blockSignals(True)
        table.setRowCount(0)

        products = self.session.query(Product).filter_by(category=category).all()
        for p in products:
            row = table.rowCount()
            table.insertRow(row)

            # ID column (read-only)
            id_item = QTableWidgetItem(str(p.id))
            id_item.setFlags(id_item.flags() & ~Qt.ItemIsEditable)
            table.setItem(row, 0, id_item)

            table.setItem(row, 1, QTableWidgetItem(p.name))
            table.setItem(row, 2, QTableWidgetItem(str(p.price)))
            table.setItem(row, 3, QTableWidgetItem(p.hsn or ""))

            # Actions: Delete button
            del_btn = QPushButton("Delete")
            del_btn.clicked.connect(lambda _, prod=p: self.delete_product(prod))
            table.setCellWidget(row, 4, del_btn)

        table.blockSignals(False)

    # ───────────────────── ADD / SAVE ─────────────────────
    def add_product(self, table, category):
        if self.active_edit_row is not None:
            QMessageBox.warning(self, "Edit in progress", "Please save the current row before editing another.")
            return

        # Insert a new row at the bottom
        row = table.rowCount()
        table.insertRow(row)

        # Editable cells
        table.setItem(row, 1, QTableWidgetItem(""))
        table.setItem(row, 2, QTableWidgetItem(""))
        table.setItem(row, 3, QTableWidgetItem(""))

        # Actions: Save button
        save_btn = QPushButton("Save")
        save_btn.clicked.connect(lambda _, r=row, t=table, c=category: self.save_new_row(r, t, c))
        table.setCellWidget(row, 4, save_btn)

        # Focus first editable cell
        table.setCurrentCell(row, 1)
        table.editItem(table.item(row, 1))

        # Set this row as the active edit row
        self.active_edit_row = row
        self.set_rows_editable(table, row)

    def save_new_row(self, row, table, category):
        """Save the new product row to the database."""
        name_item = table.item(row, 1)
        price_item = table.item(row, 2)
        hsn_item = table.item(row, 3)

        if not name_item or not price_item:
            return

        name = name_item.text().strip()
        price_text = price_item.text().strip()
        hsn = hsn_item.text().strip() if hsn_item else ""

        if not name or not price_text:
            QMessageBox.warning(self, "Incomplete Data", "Name and Price are required!")
            return

        try:
            price = float(price_text)
        except ValueError:
            QMessageBox.warning(self, "Invalid Input", "Price must be a number!")
            return

        # Save to DB
        product = Product(name=name, price=price, hsn=hsn, category=category)
        self.session.add(product)
        self.session.commit()

        # Clear active edit
        self.active_edit_row = None

        # Refresh table and unlock all rows
        self.load_products_by_category(table, category)
        self.set_rows_editable(table, None)

    # ───────────────────── UPDATE ─────────────────────
    def update_product(self, item, table, category):
        row = item.row()
        if self.active_edit_row is not None and self.active_edit_row != row:
            # Ignore edits on other rows
            return

        id_item = table.item(row, 0)
        if not id_item or not id_item.text():
            return  # skip new row (should use Save button)

        try:
            product_id = int(id_item.text())
        except ValueError:
            return

        product = self.session.get(Product, product_id)
        if not product:
            return

        table.blockSignals(True)
        if item.column() == 1:
            product.name = item.text()
        elif item.column() == 2:
            try:
                product.price = float(item.text())
            except ValueError:
                QMessageBox.warning(self, "Invalid Input", "Price must be a number.")
                item.setText(str(product.price))
                table.blockSignals(False)
                return
        elif item.column() == 3:
            product.hsn = item.text()
        self.session.commit()
        table.blockSignals(False)

    # ───────────────────── DELETE ─────────────────────
    def delete_product(self, product):
        reply = QMessageBox.question(self, "Confirm Delete", f"Delete product '{product.name}'?")
        if reply != QMessageBox.Yes:
            return

        self.session.delete(product)
        self.session.commit()
        self.reload_products()

    # ───────────────────── CATEGORY ─────────────────────
    def add_category(self):
        new_cat, ok = QInputDialog.getText(self, "New Category", "Category Name:")
        if ok and new_cat:
            self.create_category_tab(new_cat)

    # ───────────────────── HELPER ─────────────────────
    def set_rows_editable(self, table, active_row):
        """
        Make only the active_row editable; lock all others.
        Users can still select/copy text in other rows.
        """
        for row in range(table.rowCount()):
            for col in range(1, 4):  # editable columns: Name, Price, HSN
                item = table.item(row, col)
                if item:
                    flags = item.flags()
                    if row == active_row:
                        # Allow editing
                        item.setFlags(flags | Qt.ItemIsEditable)
                    else:
                        # Remove editable flag but keep selectable
                        item.setFlags((flags | Qt.ItemIsSelectable | Qt.ItemIsEnabled) & ~Qt.ItemIsEditable)
