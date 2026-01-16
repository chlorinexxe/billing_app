from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel
from PySide6.QtCore import Qt

class TotalsSection(QWidget):
    def __init__(self):
        super().__init__()
        self.setFixedHeight(45)
        self.init_ui()

    def init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.lbl_spacer = QLabel()
        self.lbl_total_qty = QLabel("0")
        self.lbl_hsn_spacer = QLabel()
        self.lbl_total_taxable = QLabel("₹ 0.00")

        self.lbl_total_qty.setAlignment(Qt.AlignCenter)
        self.lbl_total_taxable.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        # Style: Uses a semi-transparent or dark background to avoid white boxes
        theme_style = """
            QLabel {
                font-weight: bold; 
                font-size: 14px;
                color: #e0e0e0; 
                background-color: #121212; 
                border-top: 1px solid #333;
                padding: 5px;
            }
        """
        for lbl in [self.lbl_spacer, self.lbl_total_qty, self.lbl_hsn_spacer, self.lbl_total_taxable]:
            lbl.setStyleSheet(theme_style)

        layout.addWidget(self.lbl_spacer)
        layout.addWidget(self.lbl_total_qty)
        layout.addWidget(self.lbl_hsn_spacer)
        layout.addWidget(self.lbl_total_taxable)

    def set_totals(self, qty, amount):
        qty_str = str(int(qty) if qty.is_integer() else f"{qty:.2f}")
        self.lbl_total_qty.setText(qty_str)
        self.lbl_total_taxable.setText(f"₹ {amount:.2f}")

    def sync_widths(self, table):
        if table.columnCount() < 7: return
        
        # Calculate width of columns 0, 1, 2, 3 combined
        w_spacer = sum(table.columnWidth(i) for i in range(4))
        
        # Use MinimumWidth instead of FixedWidth to stop the Geometry Errors
        self.lbl_spacer.setMinimumWidth(w_spacer)
        self.lbl_spacer.setMaximumWidth(w_spacer)
        
        self.lbl_total_qty.setMinimumWidth(table.columnWidth(4))
        self.lbl_total_qty.setMaximumWidth(table.columnWidth(4))
        
        self.lbl_hsn_spacer.setMinimumWidth(table.columnWidth(5))
        self.lbl_hsn_spacer.setMaximumWidth(table.columnWidth(5))
        
        self.lbl_total_taxable.setMinimumWidth(table.columnWidth(6))
        self.lbl_total_taxable.setMaximumWidth(table.columnWidth(6))
    def reset(self):
        self.set_totals(0, 0.0)