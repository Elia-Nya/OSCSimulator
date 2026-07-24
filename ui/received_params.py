from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QHeaderView, QMenu
)
from PySide6.QtGui import QAction, QColor
from PySide6.QtCore import Qt, Signal

class ReceivedParamsPanel(QWidget):
    param_double_clicked = Signal(str, object)
    param_add_to_rule = Signal(str)
    
    def __init__(self):
        super().__init__()
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        header_layout = QHBoxLayout()
        self.title_label = header_layout.addWidget(
            QPushButton("接收参数 (VRChat)", checkable=True, checked=True)
        )
        self.refresh_btn = QPushButton("刷新")
        self.clear_btn = QPushButton("清空")
        header_layout.addWidget(self.refresh_btn)
        header_layout.addWidget(self.clear_btn)
        layout.addLayout(header_layout)
        
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["参数名", "类型", "当前值"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self.show_context_menu)
        self.table.itemDoubleClicked.connect(self.on_double_click)
        layout.addWidget(self.table)
        
        self.refresh_btn.clicked.connect(self.clear_all)
        self.clear_btn.clicked.connect(self.clear_all)
    
    def update_param(self, name, param_type, value):
        for row in range(self.table.rowCount()):
            if self.table.item(row, 0).text() == name:
                self.table.item(row, 1).setText(param_type)
                self.table.item(row, 2).setText(str(value))
                self._update_row_color(row, param_type)
                return
        
        row = self.table.rowCount()
        self.table.insertRow(row)
        self.table.setItem(row, 0, QTableWidgetItem(name))
        self.table.setItem(row, 1, QTableWidgetItem(param_type))
        self.table.setItem(row, 2, QTableWidgetItem(str(value)))
        self._update_row_color(row, param_type)
    
    def _update_row_color(self, row, param_type):
        color_map = {
            "bool": ("#155724", "#d4edda"),
            "int": ("#856404", "#fff3cd"),
            "float": ("#0c5460", "#d1ecf1"),
            "string": ("#721c24", "#f8d7da"),
        }
        bg_color, text_color = color_map.get(param_type, ("#ffffff", "#000000"))
        for col in range(3):
            item = self.table.item(row, col)
            if item:
                item.setBackground(QColor(bg_color))
                item.setForeground(QColor(text_color))
    
    def clear_all(self):
        self.table.setRowCount(0)
    
    def show_context_menu(self, position):
        item = self.table.itemAt(position)
        if not item:
            return
        
        row = item.row()
        param_name = self.table.item(row, 0).text()
        
        menu = QMenu(self)
        
        add_action = QAction("添加到转发规则", self)
        add_action.triggered.connect(lambda: self.param_add_to_rule.emit(param_name))
        menu.addAction(add_action)
        
        send_action = QAction("发送此参数", self)
        send_action.triggered.connect(lambda: self.param_double_clicked.emit(
            param_name, self.table.item(row, 2).text()
        ))
        menu.addAction(send_action)
        
        menu.exec_(self.table.mapToGlobal(position))
    
    def on_double_click(self, item):
        row = item.row()
        param_name = self.table.item(row, 0).text()
        value = self.table.item(row, 2).text()
        self.param_double_clicked.emit(param_name, value)
    
    def get_param_names(self):
        names = []
        for row in range(self.table.rowCount()):
            names.append(self.table.item(row, 0).text())
        return names
    
    def get_param_value(self, name):
        for row in range(self.table.rowCount()):
            if self.table.item(row, 0).text() == name:
                return self.table.item(row, 2).text()
        return None