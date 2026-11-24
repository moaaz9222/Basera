"""Patient records tab (reads the CSV database)."""

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QFont
from PyQt6.QtWidgets import (QHBoxLayout, QHeaderView, QLabel, QPushButton,
                             QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)

from ..database import HEADER, PatientDatabase
from . import theme


class RecordsTab(QWidget):
    def __init__(self, db: PatientDatabase):
        super().__init__()
        self.db = db
        self.setObjectName("root")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        head = QHBoxLayout()
        title = QLabel("PATIENT RECORDS DATABASE")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {theme.ACCENT};")
        head.addWidget(title)
        head.addStretch()

        self.lbl_path = QLabel(str(db.path))
        self.lbl_path.setStyleSheet(f"color: {theme.TEXT_DIM}; font-size: 11px;")
        head.addWidget(self.lbl_path)

        btn_refresh = QPushButton("⟳  REFRESH")
        btn_refresh.setObjectName("primary")
        btn_refresh.clicked.connect(self.refresh)
        head.addWidget(btn_refresh)
        layout.addLayout(head)

        self.table = QTableWidget()
        self.table.setColumnCount(len(HEADER))
        self.table.setHorizontalHeaderLabels(HEADER)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(False)
        layout.addWidget(self.table)

        self.refresh()

    def refresh(self) -> None:
        records = self.db.all_records()
        self.table.setRowCount(len(records))
        for i, row in enumerate(records):
            for j, val in enumerate(row[: len(HEADER)]):
                item = QTableWidgetItem(str(val))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if j == len(HEADER) - 1:
                    item.setForeground(QColor(theme.DANGER if val == "CRITICAL" else theme.SUCCESS))
                self.table.setItem(i, j, item)
