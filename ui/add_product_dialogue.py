from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout,
    QLineEdit, QPushButton, QMessageBox
)


class AddProductDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add Saree Item")
        self.setMinimumWidth(400)

        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)

        form = QFormLayout()

        self.name_input = QLineEdit()
        self.price_input = QLineEdit()
        self.hsn_input = QLineEdit()

        form.addRow("Saree Name", self.name_input)
        form.addRow("Price", self.price_input)
        form.addRow("HSN Code", self.hsn_input)

        layout.addLayout(form)

        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self.validate_and_accept)

        layout.addWidget(save_btn)

    def validate_and_accept(self):
        if not self.name_input.text():
            QMessageBox.warning(self, "Error", "Saree name required")
            return

        if not self.price_input.text().isdigit():
            QMessageBox.warning(self, "Error", "Price must be a number")
            return

        self.accept()

    def get_data(self):
        return {
            "name": self.name_input.text(),
            "price": float(self.price_input.text()),
            "hsn": self.hsn_input.text()
        }
