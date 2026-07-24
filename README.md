# VRChatOSC-Relay

一个用于VRChat的OSC参数监听和转发工具。

## 功能特性

- 📡 **参数监听**: 实时监听VRChat发送的Avatar参数
- 🔄 **规则转发**: 将接收的参数转发到其他OSC地址，支持多种变换模式
- 🎮 **手动发送**: 自定义OSC地址和值发送到VRChat
- 💬 **Chatbox**: 发送聊天消息和控制打字状态
- ⚡ **控制按钮**: 完整的VRChat控制功能（移动、跳跃、跑步等）
- 💾 **配置管理**: 支持保存/加载配置文件和规则预设

## 技术栈

- Python 3.9+
- PySide6 (GUI)
- python-osc (OSC通信)
- PyInstaller (打包)

## 安装

```bash
pip install -r requirements.txt
```

## 运行

```bash
python main.py
```

## 使用说明

1. 启动VRChat并启用OSC功能
2. 运行程序，点击"连接"按钮建立OSC连接
3. 在左侧面板查看VRChat发送的参数
4. 在中间面板配置转发规则（源参数→目标地址）
5. 在右侧面板手动发送OSC消息

## OSC端口配置

| 端口 | 用途 |
|------|------|
| 9000 | 控制器 → VRChat（发送） |
| 9001 | VRChat → 控制器（接收） |

## 转发规则变换模式

- **直通**: 直接转发原始值
- **反相**: 反转数值（布尔取反，数值取负）
- **缩放**: 乘以缩放系数
- **阈值**: 超过阈值输出1，否则输出0
- **钳位**: 将值限制在指定范围内
- **映射**: 将输入范围映射到输出范围

## 打包

```bash
pyinstaller --onefile --windowed --name "VRChatOSC-Relay" --icon=NONE main.py
```

## 许可证

MIT License