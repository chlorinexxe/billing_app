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
        self.lbl_qty_desc = QLabel("Total Qty:")
        self.lbl_total_qty = QLabel("0")
        
        # This is the one causing the error:
        self.lbl_amt_desc = QLabel("Total Amount:") 
        
        self.lbl_total_taxable = QLabel("₹ 0.00")

        # ... (keep your alignment and style code here) ...

        layout.addWidget(self.lbl_spacer)
        layout.addWidget(self.lbl_qty_desc)
        layout.addWidget(self.lbl_total_qty)
        
        # ✅ FIX: Change this line from lbl_hsn_spacer to lbl_amt_desc
        layout.addWidget(self.lbl_amt_desc) 
        
        layout.addWidget(self.lbl_total_taxable)

    def sync_widths(self, table):
        if table.columnCount() < 7: return
        
        self.setUpdatesEnabled(False)
        try:
            w_left = sum(table.columnWidth(i) for i in range(3))
            w_rate = table.columnWidth(3)
            w_qty = table.columnWidth(4)
            w_hsn = table.columnWidth(5)
            w_taxable = table.columnWidth(6)

            self.lbl_spacer.setFixedWidth(w_left)
            self.lbl_qty_desc.setFixedWidth(w_rate)
            self.lbl_total_qty.setFixedWidth(w_qty)
            
            # ✅ FIX: Ensure this matches the name in init_ui
            self.lbl_amt_desc.setFixedWidth(w_hsn) 
            
            self.lbl_total_taxable.setFixedWidth(w_taxable)
        finally:
            self.setUpdatesEnabled(True)

    def set_totals(self, qty, amount):
        qty_str = str(int(qty) if qty.is_integer() else f"{qty:.2f}")
        self.lbl_total_qty.setText(qty_str)
        # Just show the amount in the final label to keep it clean
        self.lbl_total_taxable.setText(f"₹ {amount:.2f}")

    def reset(self):
        self.set_totals(0, 0.0)