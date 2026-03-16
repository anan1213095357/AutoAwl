# AutoAwl - 自动 PLC 梯形图/AWL 生成器

## 项目介绍

AutoAwl 是一个基于 Web 的自动化 PLC 编程工具，用户可以通过浏览器自然语言描述控制逻辑，系统自动生成符合标准的 AWL（语句表）文件。

## 功能特点

- 🌐 浏览器直接访问，无需安装客户端
- 💬 自然语言输入控制逻辑
- 📝 自动生成 AWL 文件
- 🔄 支持下载生成的程序文件
- 🎨 简洁友好的用户界面

## 技术栈

- **后端**: Python + Flask
- **前端**: HTML5 + CSS3 + JavaScript
- **PLC 语言**: AWL (Statement List)

## 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/anan1213095357/AutoAwl.git
cd AutoAwl
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 启动服务

```bash
python app.py
```

### 4. 访问应用

打开浏览器访问 `http://localhost:5000`

## 使用示例

### 输入示例
```
当按钮1按下时，启动电机1
当温度超过50度时，关闭电机1
当急停按钮按下时，立即停止所有电机
```

### 输出示例 (AWL)
```awl
// AutoAwl Generated Program
// Date: 2026-03-16

NETWORK 1: 电机1启动控制
A     I0.0    // 按钮1
=     Q0.0    // 电机1

NETWORK 2: 温度保护
L     IW2     // 温度传感器
L     50
>I
=     M0.0    // 温度超限标志
A     M0.0
R     Q0.0    // 关闭电机1

NETWORK 3: 急停控制
A     I0.1    // 急停按钮
R     Q0.0    // 停止电机1
```

## 项目结构

```
autoawl/
├── app.py              # Flask 主应用
├── awl_generator.py    # AWL 生成逻辑
├── requirements.txt    # Python 依赖
├── templates/
│   └── index.html      # 前端页面
├── static/
│   ├── css/
│   │   └── style.css   # 样式文件
│   └── js/
│       └── main.js     # 前端脚本
└── README.md           # 项目说明
```

## 许可证

MIT License

## 作者

GitHub: https://github.com/anan1213095357
