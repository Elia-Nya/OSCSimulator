import json
import os
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QSplitter,
    QStatusBar, QMenuBar, QMenu, QPushButton, QLabel,
    QMessageBox, QFileDialog
)
from PySide6.QtGui import QAction
from PySide6.QtCore import Qt, QTimer
from osc.manager import OSCManager
from osc.forward_engine import ForwardRuleEngine
from ui.received_params import ReceivedParamsPanel
from ui.forward_rules import ForwardRulesPanel
from ui.manual_send import ManualSendPanel
from ui.chatbox_panel import ChatboxPanel
from config.settings import SettingsManager

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.settings = SettingsManager()
        self.osc_manager = None
        self.rule_engine = None
        self.forward_timer = None
        self.update_timer = None
        self.last_param_names = set()
        
        self.init_osc()
        self.init_ui()
        self.init_menu()
        self.init_timer()
        self.load_last_settings()
    
    def init_osc(self):
        osc_settings = self.settings.get_osc_settings()
        self.osc_manager = OSCManager(
            ip=osc_settings["ip"],
            port_out=osc_settings["port_out"],
            port_in=osc_settings["port_in"]
        )
        self.rule_engine = ForwardRuleEngine(self.osc_manager)
    
    def init_ui(self):
        self.setWindowTitle("VRChatOSC-Relay")
        self.setMinimumSize(1000, 600)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        
        splitter = QSplitter(Qt.Horizontal)
        
        self.received_panel = ReceivedParamsPanel()
        splitter.addWidget(self.received_panel)
        
        self.forward_panel = ForwardRulesPanel(self.osc_manager, self.rule_engine)
        splitter.addWidget(self.forward_panel)
        
        self.manual_panel = ManualSendPanel(self.osc_manager)
        splitter.addWidget(self.manual_panel)
        
        splitter.setSizes([250, 400, 350])
        main_layout.addWidget(splitter)
        
        self.chatbox_panel = ChatboxPanel(self.osc_manager, self.settings)
        main_layout.addWidget(self.chatbox_panel)
        
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("未连接")
        
        self.connect_btn = QPushButton("连接")
        self.connect_btn.clicked.connect(self.toggle_connection)
        self.status_bar.addPermanentWidget(self.connect_btn)
        
        self.param_count_label = QLabel("接收参数: 0")
        self.status_bar.addPermanentWidget(self.param_count_label)
        
        self.rule_count_label = QLabel("转发规则: 0")
        self.status_bar.addPermanentWidget(self.rule_count_label)
        
        self.received_panel.param_add_to_rule.connect(
            self.on_param_add_to_rule
        )
        self.received_panel.param_double_clicked.connect(
            self.on_param_double_clicked
        )
    
    def init_menu(self):
        menu_bar = self.menuBar()
        
        file_menu = QMenu("文件", self)
        
        save_as_action = QAction("另存为配置文件", self)
        save_as_action.triggered.connect(self.save_as_preset)
        file_menu.addAction(save_as_action)
        
        load_action = QAction("加载配置文件", self)
        load_action.triggered.connect(self.load_preset)
        file_menu.addAction(load_action)
        
        file_menu.addSeparator()
        
        import_rules_action = QAction("导入规则", self)
        import_rules_action.triggered.connect(self.import_rules)
        file_menu.addAction(import_rules_action)
        
        export_rules_action = QAction("导出规则", self)
        export_rules_action.triggered.connect(self.export_rules)
        file_menu.addAction(export_rules_action)
        
        menu_bar.addMenu(file_menu)
        
        view_menu = QMenu("视图", self)
        menu_bar.addMenu(view_menu)
        
        help_menu = QMenu("帮助", self)
        about_action = QAction("关于", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
        menu_bar.addMenu(help_menu)
    
    def init_timer(self):
        self.forward_timer = QTimer(self)
        self.forward_timer.timeout.connect(self.process_forward_rules)
        self.forward_timer.start(50)
        
        self.update_timer = QTimer(self)
        self.update_timer.timeout.connect(self.poll_and_update_ui)
        self.update_timer.start(200)
    
    def load_last_settings(self):
        rules_data = self.settings.get_forward_rules()
        if rules_data:
            self.rule_engine.load_rules_from_dict(rules_data)
            self.forward_panel.update_rules_list()
            self.status_bar.showMessage(f"已加载上次配置 ({len(rules_data)} 条规则)")
    
    def toggle_connection(self):
        if self.osc_manager.is_connected():
            self.osc_manager.disconnect()
            self.connect_btn.setText("连接")
            self.status_bar.showMessage("已断开连接")
        else:
            osc_settings = self.settings.get_osc_settings()
            self.osc_manager.ip = osc_settings["ip"]
            self.osc_manager.port_out = osc_settings["port_out"]
            self.osc_manager.port_in = osc_settings["port_in"]
            
            if self.osc_manager.connect():
                self.connect_btn.setText("断开")
                self.status_bar.showMessage(f"已连接到 {osc_settings['ip']}:{osc_settings['port_out']}")
            else:
                QMessageBox.critical(self, "连接失败", "无法连接到VRChat OSC服务")
    
    def poll_and_update_ui(self):
        if not self.osc_manager.is_connected():
            return
        
        params = self.osc_manager.poll_updates()
        if params is None:
            return
        
        new_param_names = set()
        for name, param in params.items():
            self.received_panel.update_param(name, param.type, param.value)
            new_param_names.add(name)
        
        if new_param_names != self.last_param_names:
            self.forward_panel.update_source_params(list(new_param_names))
            self.last_param_names = new_param_names
        
        self.param_count_label.setText(f"接收参数: {len(params)}")
    
    def on_param_add_to_rule(self, param_name):
        self.forward_panel.source_combo.setCurrentText(param_name)
    
    def on_param_double_clicked(self, param_name, value):
        address = f"/avatar/parameters/{param_name}"
        self.manual_panel.address_edit.setText(address)
        self.manual_panel.type_combo.setCurrentText("float")
        try:
            self.manual_panel.value_double.setValue(float(value))
        except (ValueError, TypeError):
            self.manual_panel.value_double.setValue(0.0)
    
    def process_forward_rules(self):
        if self.osc_manager.is_connected():
            self.rule_engine.process_rules()
            self.rule_count_label.setText(f"转发规则: {len(self.rule_engine.get_rules())}")
    
    def save_as_preset(self):
        rules = self.rule_engine.rules_to_dict()
        self.settings.save_forward_rules(rules)
        
        file_path, _ = QFileDialog.getSaveFileName(
            self, "另存为配置文件",
            os.path.dirname(self.settings.get_config_path()),
            "JSON文件 (*.json);;所有文件 (*)"
        )
        
        if file_path:
            self.settings.save_as(file_path)
            QMessageBox.information(self, "保存成功", f"配置已保存到:\n{file_path}")
    
    def load_preset(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "加载配置文件",
            os.path.dirname(self.settings.get_config_path()),
            "JSON文件 (*.json);;所有文件 (*)"
        )
        
        if file_path:
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    config_data = json.load(f)
                
                rules_data = config_data.get("forward_rules", [])
                self.rule_engine.load_rules_from_dict(rules_data)
                self.forward_panel.update_rules_list()
                
                if "osc" in config_data:
                    self.settings.config["osc"] = config_data["osc"]
                    self.settings.save()
                
                self.status_bar.showMessage(f"已加载配置: {os.path.basename(file_path)}")
                QMessageBox.information(self, "加载成功", f"配置已从:\n{file_path}\n加载")
            except Exception as e:
                QMessageBox.critical(self, "加载失败", f"无法加载配置文件:\n{str(e)}")
    
    def import_rules(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "导入规则",
            os.path.dirname(self.settings.get_config_path()),
            "JSON文件 (*.json);;所有文件 (*)"
        )
        
        if file_path:
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    rules_data = json.load(f)
                
                if isinstance(rules_data, list):
                    existing_count = len(self.rule_engine.get_rules())
                    self.rule_engine.load_rules_from_dict(rules_data)
                    self.forward_panel.update_rules_list()
                    imported_count = len(self.rule_engine.get_rules()) - existing_count
                    QMessageBox.information(self, "导入成功", f"成功导入 {imported_count} 条规则")
                else:
                    QMessageBox.warning(self, "格式错误", "文件格式不正确，应为规则数组")
            except Exception as e:
                QMessageBox.critical(self, "导入失败", f"无法导入规则:\n{str(e)}")
    
    def export_rules(self):
        rules = self.rule_engine.rules_to_dict()
        
        file_path, _ = QFileDialog.getSaveFileName(
            self, "导出规则",
            os.path.dirname(self.settings.get_config_path()),
            "JSON文件 (*.json);;所有文件 (*)"
        )
        
        if file_path:
            try:
                with open(file_path, "w", encoding="utf-8") as f:
                    json.dump(rules, f, indent=2, ensure_ascii=False)
                QMessageBox.information(self, "导出成功", f"规则已导出到:\n{file_path}")
            except Exception as e:
                QMessageBox.critical(self, "导出失败", f"无法导出规则:\n{str(e)}")
    
    def show_about(self):
        QMessageBox.about(self, "关于", "OSC模拟控制器\n\n用于监听和转发VRChat OSC参数")
    
    def closeEvent(self, event):
        rules = self.rule_engine.rules_to_dict()
        self.settings.save_forward_rules(rules)
        
        if self.osc_manager.is_connected():
            self.osc_manager.disconnect()
        event.accept()