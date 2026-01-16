from PySide6.QtWidgets import QTableWidget, QTableWidgetItem, QComboBox, QPushButton, QHeaderView, QSizePolicy
from PySide6.QtCore import Qt
from functools import partial

class ProductTable(QTableWidget):
    def __init__(self, on_total_change=None, parent=None):
        # 0:Btn, 1:S.No, 2:Product, 3:Rate, 4:Qty, 5:HSN, 6:Taxable Value
        super().__init__(0, 7, parent)
        self.on_total_change = on_total_change
        self.products_map = {}
        self._building_row = False
        
        self.setup_table()
        self.itemChanged.connect(self.handle_item_change)
        # add_row() is usually called by the parent page's load_master_data

    def setup_table(self):
        headers = ["", "S.No", "Product", "Rate", "Qty", "HSN", "Taxable Value"]
        self.setHorizontalHeaderLabels(headers)
        
        # Prevent the table from asking for more space than the window has
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setSizeAdjustPolicy(QTableWidget.AdjustToContentsOnFirstShow)
        self.verticalHeader().setDefaultSectionSize(35)
        header = self.horizontalHeader()
        header.setStretchLastSection(False) 
        self.verticalHeader().setSectionResizeMode(QHeaderView.Fixed)
        # Fixed sizes for small columns
        header.setSectionResizeMode(0, QHeaderView.Fixed)
        self.setColumnWidth(0, 50)
        header.setSectionResizeMode(1, QHeaderView.Fixed)
        self.setColumnWidth(1, 40)
        self.setColumnWidth(3, 100) # Rate
        self.setColumnWidth(4, 60)  # Qty
        self.setColumnWidth(5, 80)  # HSN
        self.setColumnWidth(6, 150) # Taxable Value (Increased significantly)
        self.verticalHeader().setVisible(False)

        # Ensure only the Product column stretches
        header = self.horizontalHeader()
        header.setSectionResizeMode(2, QHeaderView.Stretch)
        for i in [0, 1, 3, 4, 5, 6]:
            header.setSectionResizeMode(i, QHeaderView.Interactive)
        header.setStretchLastSection(False)
    def add_row(self):

        if self.rowCount() >= 20:
            return
        if self._building_row: return 
        self._building_row = True
        
        row = self.rowCount()
        self.insertRow(row)
        
        btn = QPushButton("➕")
        btn.clicked.connect(partial(self.handle_row_button, btn))
        self.setCellWidget(row, 0, btn)
        self.setItem(row, 1, self.readonly(str(row + 1)))
        
        combo = QComboBox()
        combo.setEditable(True)
        product_names = list(self.products_map.keys())
        combo.addItems(product_names)
        self.setCellWidget(row, 2, combo)
        
        self.setItem(row, 3, QTableWidgetItem("0.00"))
        self.setItem(row, 4, QTableWidgetItem("1")) # Default Qty 1
        self.setItem(row, 5, QTableWidgetItem(""))
        self.setItem(row, 6, self.readonly("0.00"))
        
        combo.currentTextChanged.connect(partial(self.populate_product, row))
        
        # ✅ FIX: Unlock BEFORE populating so calculations work immediately
        self._building_row = False 
        
        if product_names:
            combo.setCurrentIndex(0)
            self.populate_product(row, combo.currentText())
        
        self.refresh_ui_elements()
        self.update_total()
    def readonly(self, text):
        """Helper to create non-editable table items"""
        item = QTableWidgetItem(text)
        # Setting flags without 'ItemIsEditable' makes it read-only
        item.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable)
        item.setTextAlignment(Qt.AlignCenter)
        return item

    def populate_product(self, row, name):
        if self._building_row: return
        product = self.products_map.get(name)
        
        rate_item = self.item(row, 3)
        hsn_item = self.item(row, 5)
        
        if product and rate_item and hsn_item:
            # Block signals so setting the text doesn't trigger handle_item_change
            self.blockSignals(True)
            rate_item.setText(f"{product.price:.2f}")
            hsn_item.setText(str(product.hsn or ""))
            self.blockSignals(False)
            
        self.calculate_row(row)

    def handle_item_change(self, item):
        if not self._building_row and item.column() in (3, 4):
            self.calculate_row(item.row())

    def calculate_row(self, row):
        try:
            rate = float(self.item(row, 3).text() or 0)
            qty = float(self.item(row, 4).text() or 0)
            total = rate * qty
        except (ValueError, AttributeError):
            total = 0.0
        
        self.blockSignals(True)
        tax_item = self.item(row, 6)
        if tax_item:
            tax_item.setText(f"{total:.2f}")
        self.blockSignals(False)
        self.update_total()

    def handle_row_button(self, btn):
        row = self.indexAt(btn.pos()).row()
        if row == self.rowCount() - 1:
            self.add_row()
        else:
            self.removeRow(row)
            self.refresh_ui_elements()
            self.update_total()

    def refresh_ui_elements(self):
        self._building_row = True
        total_rows = self.rowCount()
        
        for r in range(total_rows):
            if self.item(r, 1):
                self.item(r, 1).setText(str(r + 1))
            
            btn = self.cellWidget(r, 0)
            if btn:
                is_last = (r == total_rows - 1)
                
                # If we hit 20, the last row should NOT show a plus
                if total_rows >= 20 and is_last:
                    btn.setText("❌") # Change last button to Delete if limit reached
                    btn.setStyleSheet("color: #ff5555; background: #2d2d2d;")
                elif is_last:
                    btn.setText("➕")
                    btn.setStyleSheet("color: white; background: #2d2d2d;")
                else:
                    btn.setText("❌")
                    btn.setStyleSheet("color: #ff5555; background: #2d2d2d;")
        self._building_row = False

    def update_total(self):
        t_qty, t_amt = 0.0, 0.0
        for r in range(self.rowCount()):
            try:
                t_qty += float(self.item(r, 4).text() or 0)
                t_amt += float(self.item(r, 6).text() or 0)
            except (ValueError, AttributeError):
                continue
        
        if self.on_total_change:
            self.on_total_change(t_qty, t_amt)

    def reload_products(self, products_map):
        self.products_map = products_map or {}

    def get_rows_data(self):
        data = []
        for r in range(self.rowCount()):
            combo = self.cellWidget(r, 2)
            if combo and combo.currentText().strip():
                data.append({
                    "name": combo.currentText(),
                    "rate": float(self.item(r, 3).text() or 0),
                    "qty": float(self.item(r, 4).text() or 0),
                    "hsn": self.item(r, 5).text()
                })
        return data

    def clear(self):
        self.setRowCount(0)
        self.add_row()