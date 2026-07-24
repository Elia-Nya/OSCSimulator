from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QLineEdit, QPushButton, QCheckBox, QLabel
)

class ChatboxPanel(QWidget):
    def __init__(self, osc_manager, settings):
        super().__init__()
        self.osc_manager = osc_manager
        self.settings = settings
        self.init_ui()
    
    def init_ui(self):
        layout = QHBoxLayout(self)
        
        layout.addWidget(QLabel("Chatbox:"))
        
        self.message_edit = QLineEdit()
        self.message_edit.setPlaceholderText("输入消息...")
        self.message_edit.returnPressed.connect(self.send_message)
        layout.addWidget(self.message_edit, 1)
        
        self.send_btn = QPushButton("发送")
        self.send_btn.clicked.connect(self.send_message)
        layout.addWidget(self.send_btn)
        
        self.bypass_check = QCheckBox("绕过键盘")
        self.bypass_check.setChecked(self.settings.get_chatbox_settings().get("bypass_keyboard", True))
        layout.addWidget(self.bypass_check)
        
        self.typing_btn = QPushButton("打字状态")
        self.typing_btn.setCheckable(True)
        self.typing_btn.clicked.connect(self.toggle_typing)
        layout.addWidget(self.typing_btn)
        
        self.voice_btn = QPushButton("语音开关")
        self.voice_btn.setCheckable(True)
        self.voice_btn.clicked.connect(self.toggle_voice)
        layout.addWidget(self.voice_btn)
    
    def send_message(self):
        text = self.message_edit.text().strip()
        if not text:
            return
        
        bypass = self.bypass_check.isChecked()
        notify = True
        
        self.osc_manager.send_chatbox_message(text, bypass, notify)
        self.message_edit.clear()
    
    def toggle_typing(self, checked):
        self.osc_manager.send_chatbox_typing(checked)
    
    def toggle_voice(self, checked):
        value = 1 if checked else 0
        self.osc_manager.send("/input/Voice", value, "int")