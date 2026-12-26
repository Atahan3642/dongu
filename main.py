import sys

from PyQt6.QtCore import QLocale
from PyQt6.QtWidgets import QDateEdit

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication

from ana_pencere import AnaPencere

STIL = """
QWidget { background: #F4F7F5; color: #1F2D27; font-size: 14px; }

QListWidget { background: #E6EEE9; border: none; border-radius: 8px;
              padding: 6px; }
QListWidget::item { padding: 12px; border-radius: 6px; }
QListWidget::item:selected { background: #256347; color: white; }

QPushButton { background: #256347; color: white; border: none;
              border-radius: 6px; padding: 8px 18px; }
QPushButton:hover { background: #2F7D59; }

QLineEdit, QComboBox, QDateEdit, QDoubleSpinBox {
    background: white; border: 1px solid #C5D5CC;
    border-radius: 6px; padding: 6px; }

QTableWidget { background: white; border: 1px solid #C5D5CC;
               border-radius: 6px; }
QHeaderView::section { background: #DCE9E2; border: none; padding: 8px;
                       font-weight: bold; }

QProgressBar { background: #E3E8E5; border: none; border-radius: 8px;
               height: 16px; text-align: center; }
QProgressBar::chunk { background: #4A9068; border-radius: 8px; }
"""

uygulama = QApplication(sys.argv)
uygulama.setStyle("Fusion")
uygulama.styleHints().setColorScheme(Qt.ColorScheme.Light)
uygulama.setStyleSheet(STIL)

pencere = AnaPencere()
turkce = QLocale(QLocale.Language.Turkish, QLocale.Country.Turkey)
for kutu in pencere.findChildren(QDateEdit):
    kutu.setCalendarPopup(True)
    kutu.calendarWidget().setLocale(turkce)
    kutu.setDisplayFormat("dd.MM.yyyy")
pencere.show()
sys.exit(uygulama.exec())