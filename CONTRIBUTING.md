# 贡献指南 | Contributing Guide

欢迎贡献代码！以下是参与本项目的指南。

Welcome to contribute! Here are the guidelines for participating in this project.

## 行为准则 | Code of Conduct

本项目采用贡献者契约（Contributor Covenant），请阅读 [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) 了解详情。

This project adheres to the Contributor Covenant. Please read [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) for details.

## 如何贡献 | How to Contribute

### 提交问题 | Reporting Issues

1. 在提交问题前，请先搜索现有issues
2. 提供清晰的问题描述和复现步骤
3. 包含必要的日志和截图

### 提交代码 | Submitting Code

1. Fork本仓库
2. 创建新分支：`git checkout -b feature/your-feature`
3. 提交更改：`git commit -m "Add your feature"`
4. 推送到你的fork：`git push origin feature/your-feature`
5. 创建Pull Request

### 代码风格 | Code Style

- 遵循PEP 8编码规范
- 使用4个空格进行缩进
- 使用有意义的变量和函数名
- 添加适当的注释

## 开发环境 | Development Environment

```bash
# 克隆仓库
git clone https://github.com/Elia-Nya/OSCSimulator.git

# 安装依赖
pip install -r requirements.txt

# 运行
python main.py

# 打包
pyinstaller --onefile --windowed --name "VRChatOSC-Relay" --icon=NONE main.py
```

## 许可证 | License

所有贡献的代码将采用MIT许可证。