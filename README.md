# VRChatOSC-Relay

![GitHub release (latest by date)](https://img.shields.io/github/v/release/Elia-Nya/VRChatOSC-Relay)
![GitHub Actions Workflow Status](https://img.shields.io/github/actions/workflow/status/Elia-Nya/VRChatOSC-Relay/release.yml)
![GitHub license](https://img.shields.io/github/license/Elia-Nya/VRChatOSC-Relay)

一个用于VRChat的OSC参数监听和转发工具。

An OSC parameter monitoring and forwarding tool for VRChat.

---

## 功能特性 | Features

- 📡 **参数监听**: 实时监听VRChat发送的Avatar参数 | Monitor VRChat Avatar parameters in real-time
- 🔄 **规则转发**: 将接收的参数转发到其他OSC地址，支持多种变换模式 | Forward parameters to other OSC addresses with transform modes
- 🎮 **手动发送**: 自定义OSC地址和值发送到VRChat | Send custom OSC messages manually
- 💬 **Chatbox**: 发送聊天消息和控制打字状态 | Send chat messages and control typing status
- ⚡ **控制按钮**: 完整的VRChat控制功能（移动、跳跃、跑步等） | Complete VRChat control functions (movement, jump, run, etc.)
- 💾 **配置管理**: 支持保存/加载配置文件和规则预设 | Save/load configuration files and rule presets

## 技术栈 | Tech Stack

- Python 3.9+
- PySide6 (GUI)
- python-osc (OSC Communication)
- PyInstaller (Packaging)

## 安装 | Installation

```bash
pip install -r requirements.txt
```

## 运行 | Run

```bash
python main.py
```

## 使用说明 | Usage

1. 启动VRChat并启用OSC功能 | Start VRChat and enable OSC
2. 运行程序，点击"连接"按钮建立OSC连接 | Run the program and click "Connect" to establish OSC connection
3. 在左侧面板查看VRChat发送的参数 | View VRChat parameters in the left panel
4. 在中间面板配置转发规则（源参数→目标地址） | Configure forwarding rules in the middle panel
5. 在右侧面板手动发送OSC消息 | Send OSC messages manually in the right panel

## OSC端口配置 | OSC Port Configuration

| 端口 | 用途 |
|------|------|
| 9000 | 控制器 → VRChat（发送） |
| 9001 | VRChat → 控制器（接收） |

## 转发规则变换模式 | Transform Modes

- **直通/Passthrough**: 直接转发原始值 | Forward original value directly
- **反相/Invert**: 反转数值（布尔取反，数值取负） | Invert value (negate for numbers, not for booleans)
- **缩放/Scale**: 乘以缩放系数 | Multiply by scale factor
- **阈值/Threshold**: 超过阈值输出1，否则输出0 | Output 1 if above threshold, 0 otherwise
- **钳位/Clamp**: 将值限制在指定范围内 | Clamp value between min and max
- **映射/Map**: 将输入范围映射到输出范围 | Map input range to output range

## 打包 | Build

```bash
pyinstaller --onefile --windowed --name "VRChatOSC-Relay" --icon=NONE main.py
```

## 贡献 | Contributing

请阅读 [CONTRIBUTING.md](CONTRIBUTING.md) 了解如何贡献。

Please read [CONTRIBUTING.md](CONTRIBUTING.md) for details on our code of conduct, and the process for submitting pull requests.

## 许可证 | License

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.