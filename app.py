# =========================
# DPI FIX (VERY IMPORTANT)
# =========================
import os
os.environ["QT_ENABLE_HIGHDPI_SCALING"] = "1"
os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "1"

import sys
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget,
    QPushButton, QHBoxLayout, QVBoxLayout,
    QStackedWidget
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication

# =========================
# DPI POLICY
# =========================
QGuiApplication.setHighDpiScaleFactorRoundingPolicy(
    Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
)

# =========================
# IMPORT PAGES
# =========================
from ui.dashboard import DashboardPage
from ui.assets import AssetsPage
from ui.generate_bill import GenerateBillPage


# =========================
# GLOBAL DARK THEME
# =========================
DARK_STYLE = """
QWidget {
    background-color: #121212;
    color: #e0e0e0;
    font-size: 13px;
}

QPushButton {
    background-color: #1f1f1f;
    border: none;
    padding: 10px 16px;
    border-radius: 6px;
    text-align: left;
}

QPushButton:hover {
    background-color: #2a2a2a;
}

QPushButton:checked {
    background-color: #333333;
}

QStackedWidget {
    background-color: #121212;
}
"""


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("GST Billing Application")

        self.init_ui()

        # TRUE FULL SCREEN (NO LOGICAL SCALING)
        screen_geometry = QGuiApplication.primaryScreen().availableGeometry()
        self.setGeometry(screen_geometry)
        self.show()

    def init_ui(self):
        central_widget = QWidget()
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # =========================
        # SIDEBAR
        # =========================
        sidebar_layout = QVBoxLayout()
        sidebar_layout.setContentsMargins(12, 12, 12, 12)
        sidebar_layout.setSpacing(10)

        btn_dashboard = QPushButton("Dashboard")
        btn_assets = QPushButton("Assets")
        btn_bill = QPushButton("Generate Bill")

        for btn in (btn_dashboard, btn_assets, btn_bill):
            btn.setMinimumHeight(48)
            btn.setCheckable(True)

        btn_dashboard.setChecked(True)

        sidebar_layout.addWidget(btn_dashboard)
        sidebar_layout.addWidget(btn_assets)
        sidebar_layout.addWidget(btn_bill)
        sidebar_layout.addStretch()

        sidebar_widget = QWidget()
        sidebar_widget.setLayout(sidebar_layout)
        sidebar_widget.setFixedWidth(240)
        sidebar_widget.setStyleSheet("""
            QWidget {
                background-color: #181818;
                border-right: 1px solid #2a2a2a;
            }
        """)

        # =========================
        # PAGES
        # =========================
        self.pages = QStackedWidget()

        self.dashboard_page = DashboardPage()
        self.assets_page = AssetsPage()
        self.bill_page = GenerateBillPage(back_callback=lambda: self.pages.setCurrentWidget(self.assets_page))

        self.pages.addWidget(self.dashboard_page)
        self.pages.addWidget(self.assets_page)
        self.pages.addWidget(self.bill_page)

        # =========================
        # NAVIGATION
        # =========================
        def switch_page(index, button):
            self.pages.setCurrentIndex(index)
            for b in (btn_dashboard, btn_assets, btn_bill):
                b.setChecked(False)
            button.setChecked(True)

        btn_dashboard.clicked.connect(lambda: switch_page(0, btn_dashboard))
        btn_assets.clicked.connect(lambda: switch_page(1, btn_assets))
        btn_bill.clicked.connect(lambda: switch_page(2, btn_bill))

        # =========================
        # FINAL LAYOUT
        # =========================
        main_layout.addWidget(sidebar_widget)
        main_layout.addWidget(self.pages)

        self.setCentralWidget(central_widget)


# =========================
# APP ENTRY POINT
# =========================
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(DARK_STYLE)

    window = MainWindow()
    sys.exit(app.exec())
