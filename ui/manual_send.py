from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton,
    QComboBox, QLabel, QDoubleSpinBox, QSpinBox, QCheckBox,
    QGroupBox, QGridLayout, QMessageBox
)
from PySide6.QtCore import QTimer

INSTANT_BUTTONS = [
    ("/input/Jump", "跳跃", "红色 - 按一下触发"),
    ("/input/LookLeft", "向左看", "红色 - 按一下触发"),
    ("/input/LookRight", "向右看", "红色 - 按一下触发"),
    ("/input/ComfortLeft", "左快转", "红色 - 按一下触发"),
    ("/input/ComfortRight", "右快转", "红色 - 按一下触发"),
    ("/input/GrabRight", "右手抓取", "红色 - 按一下触发"),
    ("/input/GrabLeft", "左手抓取", "红色 - 按一下触发"),
    ("/input/UseRight", "右手使用", "红色 - 按一下触发"),
    ("/input/UseLeft", "左手使用", "红色 - 按一下触发"),
    ("/input/DropRight", "右手丢弃", "红色 - 按一下触发"),
    ("/input/DropLeft", "左手丢弃", "红色 - 按一下触发"),
    ("/input/PanicButton", "安全模式", "红色 - 按一下触发"),
]

TOGGLE_BUTTONS = [
    ("/input/Run", "跑步", "绿色 - 按下持续，再按停止"),
    ("/input/MoveForward", "向前移动", "绿色 - 按下持续，再按停止"),
    ("/input/MoveBackward", "向后移动", "绿色 - 按下持续，再按停止"),
    ("/input/MoveLeft", "向左移动", "绿色 - 按下持续，再按停止"),
    ("/input/MoveRight", "向右移动", "绿色 - 按下持续，再按停止"),
    ("/input/Voice", "语音开关", "绿色 - 按下持续，再按停止"),
]

PRESET_ADDRESSES = [
    "/input/Jump",
    "/input/Run",
    "/input/LookLeft",
    "/input/LookRight",
    "/input/ComfortLeft",
    "/input/ComfortRight",
    "/input/GrabRight",
    "/input/GrabLeft",
    "/input/UseRight",
    "/input/UseLeft",
    "/input/DropRight",
    "/input/DropLeft",
    "/input/MoveForward",
    "/input/MoveBackward",
    "/input/MoveLeft",
    "/input/MoveRight",
    "/input/Voice",
    "/input/PanicButton",
    "/input/Vertical",
    "/input/Horizontal",
    "/input/LookHorizontal",
    "/input/MoveHoldFB",
    "/input/SpinHoldCwCcw",
    "/input/SpinHoldUD",
    "/input/SpinHoldLR",
    "/chatbox/input",
    "/chatbox/typing",
]

class ManualSendPanel(QWidget):
    def __init__(self, osc_manager):
        super().__init__()
        self.osc_manager = osc_manager
        self.toggled_states = {}
        self.toggled_buttons = {}
        self.timer = QTimer(self)
        self.timer.setInterval(50)
        self.timer.timeout.connect(self.send_toggled_params)
        self.timer.start()
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        header_layout = QHBoxLayout()
        header_layout.addWidget(QPushButton("手动发送", checkable=True, checked=True))
        layout.addLayout(header_layout)
        
        send_group = QGroupBox("自定义参数发送")
        send_layout = QGridLayout(send_group)
        
        send_layout.addWidget(QLabel("OSC地址:"), 0, 0)
        self.address_combo = QComboBox()
        self.address_combo.setEditable(True)
        self.address_combo.addItems(PRESET_ADDRESSES)
        self.address_combo.currentTextChanged.connect(self.on_address_changed)
        send_layout.addWidget(self.address_combo, 0, 1)
        
        send_layout.addWidget(QLabel("值:"), 1, 0)
        value_layout = QHBoxLayout()
        self.value_double = QDoubleSpinBox()
        self.value_double.setRange(-1000, 1000)
        self.value_double.setDecimals(2)
        self.value_double.setValue(0.0)
        self.value_double.setVisible(True)
        
        self.value_int = QSpinBox()
        self.value_int.setRange(-1000, 1000)
        self.value_int.setValue(0)
        self.value_int.setVisible(False)
        
        self.value_bool = QCheckBox()
        self.value_bool.setVisible(False)
        
        value_layout.addWidget(self.value_double)
        value_layout.addWidget(self.value_int)
        value_layout.addWidget(self.value_bool)
        send_layout.addLayout(value_layout, 1, 1)
        
        send_layout.addWidget(QLabel("类型:"), 2, 0)
        self.type_combo = QComboBox()
        self.type_combo.addItems(["float", "int", "bool"])
        self.type_combo.currentTextChanged.connect(self.on_type_changed)
        send_layout.addWidget(self.type_combo, 2, 1)
        
        button_layout = QHBoxLayout()
        self.send_btn = QPushButton("发送参数")
        self.clear_btn = QPushButton("清空输入")
        button_layout.addWidget(self.send_btn)
        button_layout.addWidget(self.clear_btn)
        send_layout.addLayout(button_layout, 3, 0, 1, 2)
        
        layout.addWidget(send_group)
        
        controls_group = QGroupBox("VRChat控制按钮")
        controls_layout = QVBoxLayout(controls_group)
        
        toggle_group = QGroupBox("切换按钮 - 按下持续，再按停止")
        toggle_layout = QGridLayout(toggle_group)
        for i, (addr, name, desc) in enumerate(TOGGLE_BUTTONS):
            btn = QPushButton(name)
            btn.setToolTip(f"{addr}\n{desc}")
            btn.setStyleSheet("QPushButton { background-color: #28a745; color: white; padding: 8px; }")
            btn.clicked.connect(lambda checked, a=addr, b=btn: self.toggle_param(a, b))
            toggle_layout.addWidget(btn, i // 3, i % 3)
        controls_layout.addWidget(toggle_group)
        
        instant_group = QGroupBox("瞬时按钮 - 按一下触发")
        instant_layout = QGridLayout(instant_group)
        for i, (addr, name, desc) in enumerate(INSTANT_BUTTONS):
            btn = QPushButton(name)
            btn.setToolTip(f"{addr}\n{desc}")
            btn.setStyleSheet("QPushButton { background-color: #dc3545; color: white; padding: 8px; }")
            btn.clicked.connect(lambda checked, a=addr: self.send_instant(a))
            instant_layout.addWidget(btn, i // 4, i % 4)
        controls_layout.addWidget(instant_group)
        
        layout.addWidget(controls_group)
        
        stop_all_btn = QPushButton("停止所有切换按钮")
        stop_all_btn.setStyleSheet("QPushButton { background-color: #6c757d; color: white; font-weight: bold; }")
        stop_all_btn.clicked.connect(self.stop_all_toggles)
        layout.addWidget(stop_all_btn)
        
        self.send_btn.clicked.connect(self.send_parameter)
        self.clear_btn.clicked.connect(self.clear_values)
    
    def on_type_changed(self, type_name):
        self.value_double.setVisible(type_name == "float")
        self.value_int.setVisible(type_name == "int")
        self.value_bool.setVisible(type_name == "bool")
    
    def on_address_changed(self, address):
        if address.startswith("/input/"):
            if address in ["/input/Vertical", "/input/Horizontal", "/input/LookHorizontal",
                          "/input/MoveHoldFB", "/input/SpinHoldCwCcw", "/input/SpinHoldUD", "/input/SpinHoldLR"]:
                self.type_combo.setCurrentText("float")
                self.value_double.setValue(0.0)
            else:
                self.type_combo.setCurrentText("int")
                self.value_int.setValue(0)
        elif address == "/chatbox/input":
            self.type_combo.setCurrentText("string")
            self.value_double.setValue(0.0)
        elif address == "/chatbox/typing":
            self.type_combo.setCurrentText("bool")
            self.value_bool.setChecked(False)
        elif address.startswith("/avatar/parameters/"):
            self.type_combo.setCurrentText("float")
            self.value_double.setValue(0.0)
    
    def get_current_value(self):
        type_name = self.type_combo.currentText()
        if type_name == "float":
            return self.value_double.value()
        elif type_name == "int":
            return self.value_int.value()
        elif type_name == "bool":
            return self.value_bool.isChecked()
        elif type_name == "string":
            return ""
        return 0.0
    
    def send_parameter(self):
        address = self.address_combo.currentText().strip()
        value = self.get_current_value()
        value_type = self.type_combo.currentText()
        
        if not address:
            QMessageBox.warning(self, "缺少参数", "请输入OSC地址")
            return
        
        self.osc_manager.send(address, value, value_type)
    
    def send_instant(self, address):
        self.osc_manager.send(address, 1, "int")
        
        timer = QTimer(self)
        timer.setSingleShot(True)
        timer.setInterval(100)
        timer.timeout.connect(lambda: self.osc_manager.send(address, 0, "int"))
        timer.start()
    
    def toggle_param(self, address, btn):
        current_state = self.toggled_states.get(address, 0)
        new_state = 1 - current_state
        self.toggled_states[address] = new_state
        self.toggled_buttons[address] = btn
        
        if new_state == 1:
            btn.setStyleSheet("QPushButton { background-color: #ffc107; color: black; font-weight: bold; padding: 8px; }")
            btn.setText(f"{btn.text()} ✓")
        else:
            btn.setStyleSheet("QPushButton { background-color: #28a745; color: white; padding: 8px; }")
            btn.setText(btn.text().replace(" ✓", ""))
    
    def send_toggled_params(self):
        for address, state in self.toggled_states.items():
            self.osc_manager.send(address, state, "int")
    
    def stop_all_toggles(self):
        for address in list(self.toggled_states.keys()):
            self.toggled_states[address] = 0
            btn = self.toggled_buttons.get(address)
            if btn:
                btn.setStyleSheet("QPushButton { background-color: #28a745; color: white; padding: 8px; }")
                btn.setText(btn.text().replace(" ✓", ""))
        self.toggled_states.clear()
    
    def clear_values(self):
        self.address_combo.setCurrentIndex(0)
        self.value_double.setValue(0.0)
        self.value_int.setValue(0)
        self.value_bool.setChecked(False)
        self.type_combo.setCurrentText("float")