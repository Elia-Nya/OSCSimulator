from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QListWidget, QListWidgetItem,
    QPushButton, QComboBox, QLineEdit, QLabel, QGroupBox, QSpinBox,
    QDoubleSpinBox, QCheckBox, QGridLayout, QMessageBox
)
from PySide6.QtCore import Qt
from osc.addresses import TRANSFORM_TYPES, INPUT_AXES, INPUT_BUTTONS

class ForwardRulesPanel(QWidget):
    def __init__(self, osc_manager, rule_engine):
        super().__init__()
        self.osc_manager = osc_manager
        self.rule_engine = rule_engine
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        header_layout = QHBoxLayout()
        header_layout.addWidget(QPushButton("转发规则配置", checkable=True, checked=True))
        self.add_btn = QPushButton("添加规则")
        self.remove_btn = QPushButton("删除规则")
        self.clear_btn = QPushButton("清空规则")
        header_layout.addWidget(self.add_btn)
        header_layout.addWidget(self.remove_btn)
        header_layout.addWidget(self.clear_btn)
        layout.addLayout(header_layout)
        
        self.rules_list = QListWidget()
        self.rules_list.setMinimumHeight(150)
        layout.addWidget(self.rules_list)
        
        config_group = QGroupBox("规则配置")
        config_layout = QGridLayout(config_group)
        
        config_layout.addWidget(QLabel("源参数:"), 0, 0)
        self.source_combo = QComboBox()
        self.source_combo.setEditable(True)
        self.source_combo.setMinimumWidth(200)
        config_layout.addWidget(self.source_combo, 0, 1)
        
        config_layout.addWidget(QLabel("目标地址:"), 1, 0)
        self.target_edit = QLineEdit()
        self.target_edit.setMinimumWidth(200)
        config_layout.addWidget(self.target_edit, 1, 1)
        
        config_layout.addWidget(QLabel("变换模式:"), 2, 0)
        self.transform_combo = QComboBox()
        for value, label in TRANSFORM_TYPES:
            self.transform_combo.addItem(label, value)
        self.transform_combo.currentIndexChanged.connect(self.on_transform_changed)
        config_layout.addWidget(self.transform_combo, 2, 1)
        
        self.transform_params_group = QGroupBox("变换参数")
        self.transform_params_layout = QVBoxLayout(self.transform_params_group)
        config_layout.addWidget(self.transform_params_group, 3, 0, 1, 2)
        
        self.enabled_check = QCheckBox("启用规则")
        self.enabled_check.setChecked(True)
        config_layout.addWidget(self.enabled_check, 4, 0, 1, 2)
        
        layout.addWidget(config_group)
        
        self.add_btn.clicked.connect(self.add_rule)
        self.remove_btn.clicked.connect(self.remove_rule)
        self.clear_btn.clicked.connect(self.clear_rules)
        self.rules_list.currentRowChanged.connect(self.on_rule_selected)
        
        self._init_transform_params()
    
    def _init_transform_params(self):
        self.transform_param_widgets = {
            "scale": [
                ("scale_factor", "缩放系数:", QDoubleSpinBox, {"minimum": -100, "maximum": 100, "value": 1.0})
            ],
            "threshold": [
                ("threshold", "阈值:", QDoubleSpinBox, {"minimum": -1000, "maximum": 1000, "value": 0.0})
            ],
            "clamp": [
                ("min", "最小值:", QDoubleSpinBox, {"minimum": -1000, "maximum": 1000, "value": -1.0}),
                ("max", "最大值:", QDoubleSpinBox, {"minimum": -1000, "maximum": 1000, "value": 1.0})
            ],
            "map": [
                ("in_min", "输入最小值:", QDoubleSpinBox, {"minimum": -1000, "maximum": 1000, "value": 0.0}),
                ("in_max", "输入最大值:", QDoubleSpinBox, {"minimum": -1000, "maximum": 1000, "value": 1.0}),
                ("out_min", "输出最小值:", QDoubleSpinBox, {"minimum": -1000, "maximum": 1000, "value": 0.0}),
                ("out_max", "输出最大值:", QDoubleSpinBox, {"minimum": -1000, "maximum": 1000, "value": 1.0})
            ]
        }
        
        self.current_param_widgets = {}
        self.current_param_layouts = []
    
    def on_transform_changed(self):
        transform_type = self.transform_combo.currentData()
        
        for widget in self.current_param_widgets.values():
            widget.hide()
            widget.deleteLater()
        self.current_param_widgets.clear()
        
        for layout in self.current_param_layouts:
            while layout.count():
                item = layout.takeAt(0)
                widget = item.widget()
                if widget:
                    widget.deleteLater()
            del layout
        self.current_param_layouts.clear()
        
        params = self.transform_param_widgets.get(transform_type, [])
        for name, label, widget_class, kwargs in params:
            row_layout = QHBoxLayout()
            label_widget = QLabel(label)
            row_layout.addWidget(label_widget)
            widget = widget_class()
            widget.setMinimumWidth(100)
            for key, value in kwargs.items():
                setattr(widget, key, value)
            row_layout.addWidget(widget)
            self.transform_params_layout.addLayout(row_layout)
            self.current_param_widgets[name] = widget
            self.current_param_layouts.append(row_layout)
    
    def add_rule(self):
        source_param = self.source_combo.currentText().strip()
        target_address = self.target_edit.text().strip()
        transform_type = self.transform_combo.currentData()
        enabled = self.enabled_check.isChecked()
        
        if not source_param:
            QMessageBox.warning(self, "缺少参数", "请输入源参数")
            return
        
        if not target_address:
            QMessageBox.warning(self, "缺少参数", "请输入目标地址")
            return
        
        params = {}
        for name, widget in self.current_param_widgets.items():
            if isinstance(widget, QDoubleSpinBox):
                params[name] = widget.value()
            elif isinstance(widget, QSpinBox):
                params[name] = widget.value()
        
        self.rule_engine.add_rule(source_param, target_address, transform_type, params)
        self.update_rules_list()
        QMessageBox.information(self, "添加成功", "规则已添加")
    
    def remove_rule(self):
        current_row = self.rules_list.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "未选择规则", "请先选择要删除的规则")
            return
        
        item = self.rules_list.item(current_row)
        rule_id = item.data(Qt.UserRole)
        self.rule_engine.remove_rule(rule_id)
        self.update_rules_list()
    
    def clear_rules(self):
        reply = QMessageBox.question(
            self, "确认清空", "确定要清空所有规则吗？",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.rule_engine.rules = []
            self.update_rules_list()
    
    def on_rule_selected(self, row):
        if row < 0:
            return
        
        item = self.rules_list.item(row)
        rule_id = item.data(Qt.UserRole)
        rule = self.rule_engine.get_rule_by_id(rule_id)
        
        if rule:
            self.source_combo.setCurrentText(rule.source_param)
            self.target_edit.setText(rule.target_address)
            self.transform_combo.blockSignals(True)
            self.transform_combo.setCurrentIndex(
                self.transform_combo.findData(rule.transform_type)
            )
            self.transform_combo.blockSignals(False)
            self.enabled_check.setChecked(rule.enabled)
    
    def update_rules_list(self):
        self.rules_list.clear()
        for rule in self.rule_engine.get_rules():
            status = "✓" if rule.enabled else "✗"
            item = QListWidgetItem(
                f"[{status}] {rule.source_param} → {rule.target_address}"
            )
            item.setData(Qt.UserRole, rule.id)
            item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
            item.setCheckState(Qt.Checked if rule.enabled else Qt.Unchecked)
            self.rules_list.addItem(item)
    
    def update_source_params(self, param_names):
        current_text = self.source_combo.currentText()
        self.source_combo.clear()
        self.source_combo.addItems(param_names)
        if current_text in param_names:
            self.source_combo.setCurrentText(current_text)
    
    def get_rules(self):
        return self.rule_engine.rules_to_dict()
    
    def load_rules(self, rules_data):
        self.rule_engine.load_rules_from_dict(rules_data)
        self.update_rules_list()