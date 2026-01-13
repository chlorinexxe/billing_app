from PySide6.QtWidgets import QTableWidget, QTableWidgetItem, QComboBox, QPushButton
from PySide6.QtCore import Qt
from functools import partial

MAX_ROWS = 20

class ProductTable(QTableWidget):
    def __init__(self, on_total_change=None, parent=None):
        super().__init__(0, 7, parent)
        self.on_total_change = on_total_change
        self.products_map = {}
        self._building_row = False

        self.setup_table()
        self.itemChanged.connect(self.handle_item_change)

        # Start with 1 empty row
        self.add_row()

    # ───────────── SETUP ─────────────
    def setup_table(self):
        self.setHorizontalHeaderLabels(["", "S.No", "Product", "Rate", "Qty", "HSN", "Taxable Value"])
        self.verticalHeader().setVisible(False)
        self.verticalHeader().setDefaultSectionSize(35)
        self.horizontalHeader().setStretchLastSection(True)

    def reload_products(self, products_map):
        self.products_map = products_map or {}
        # Optionally auto-select first product
        for row in range(self.rowCount()):
            combo = self.cellWidget(row, 2)
            if combo and self.products_map:
                first_product = list(self.products_map.keys())[0]
                combo.setCurrentText(first_product)
                self.populate_product(row, first_product)

    # ───────────── ROW MANAGEMENT ─────────────
    def add_row(self):
        if self.rowCount() >= MAX_ROWS:
            return False  # Don't allow more than MAX_ROWS

        self._building_row = True
        row = self.rowCount()
        self.insertRow(row)

        # Buttons
        btn = QPushButton("➕" if row == self.rowCount() - 1 else "❌")
        btn.clicked.connect(partial(self.handle_row_button, btn))
        self.setCellWidget(row, 0, btn)

        # S.No
        sno = QTableWidgetItem(str(row + 1))
        sno.setFlags(Qt.ItemIsEnabled)
        self.setItem(row, 1, sno)

        # Product Combo
        combo = QComboBox()
        combo.setEditable(True)
        combo.addItems(self.products_map.keys())
        combo.currentTextChanged.connect(partial(self.populate_product, row))
        self.setCellWidget(row, 2, combo)

        # Rate / Qty / HSN / Total
        self.setItem(row, 3, self.editable("0.00"))
        self.setItem(row, 4, self.editable("1"))
        self.setItem(row, 5, self.editable(""))
        self.setItem(row, 6, self.readonly("0.00"))

        # ── AUTO-FILL THE FIRST PRODUCT ──
        if self.products_map:
            first_product_name = list(self.products_map.keys())[0]

            # Set the product name in combo
            combo.setCurrentText(first_product_name)

            # Release the building flag BEFORE populating
            self._building_row = False

            # Populate rate and HSN for the first product
            self.populate_product(row, first_product_name)

        else:
            # If no products, just release the flag
            self._building_row = False

        self.refresh_buttons()
        self.update_total()
        return True

    def handle_row_button(self, btn):
        row = self.indexAt(btn.pos()).row()
        if row == self.rowCount() - 1:
            self.add_row()
        else:
            self.blockSignals(True)
            self.removeRow(row)
            self.blockSignals(False)
            self.reindex()
            self.update_total()

    def reindex(self):
        for r in range(self.rowCount()):
            item = self.item(r, 1)
            if item:
                item.setText(str(r + 1))
            # Update combo callbacks to correct row
            combo = self.cellWidget(r, 2)
            if combo:
                combo.currentTextChanged.disconnect()
                combo.currentTextChanged.connect(partial(self.populate_product, r))
        self.refresh_buttons()

    def refresh_buttons(self):
        for r in range(self.rowCount()):
            btn = self.cellWidget(r, 0)
            if btn:
                btn.setText("➕" if r == self.rowCount() - 1 else "❌")

    def clear(self):
        self.setRowCount(0)
        self.update_total()

    # ───────────── CELLS ─────────────
    def editable(self, text):
        item = QTableWidgetItem(text)
        item.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEditable | Qt.ItemIsEnabled)
        return item

    def readonly(self, text):
        item = QTableWidgetItem(text)
        item.setFlags(Qt.ItemIsEnabled)
        return item

    # ───────────── LOGIC ─────────────
    def populate_product(self, row, name):
        if self._building_row:
            return
        product = self.products_map.get(name)
        rate_item = self.item(row, 3)
        hsn_item = self.item(row, 5)
        if not rate_item or not hsn_item:
            return
        if product:
            rate_item.setText(str(product.price))
            hsn_item.setText(product.hsn or "")
        else:
            rate_item.setText("0.00")
            hsn_item.setText("")
        self.calculate_row(row)

    def handle_item_change(self, item):
        if self._building_row or not item:
            return
        if item.column() in (3, 4):
            self.calculate_row(item.row())

    def calculate_row(self, row):
        rate_item = self.item(row, 3)
        qty_item = self.item(row, 4)
        total_item = self.item(row, 6)
        if not rate_item or not qty_item or not total_item:
            return
        try:
            rate = float(rate_item.text())
            qty = float(qty_item.text())
            total = rate * qty
        except ValueError:
            total = 0.0
        self.blockSignals(True)
        total_item.setText(f"{total:.2f}")
        self.blockSignals(False)
        self.update_total()

    # ───────────── TOTAL ─────────────
    def update_total(self):
        total = 0.0
        for r in range(self.rowCount()):
            item = self.item(r, 6)
            if item:
                try:
                    total += float(item.text())
                except ValueError:
                    pass
        if self.on_total_change:
            self.on_total_change(total)

    def get_rows_data(self):
        rows = []
        for r in range(self.rowCount()):
            combo = self.cellWidget(r, 2)
            if not combo:
                continue
            rows.append({
                "name": combo.currentText().strip(),
                "rate": float(self.item(r, 3).text() or 0),
                "qty": float(self.item(r, 4).text() or 0),
                "hsn": self.item(r, 5).text()
            })
        return rows
