# 每日金融新闻邮件推送系统

自动采集主流金融媒体的每日头条新闻，并通过邮件推送给订阅者。

## ✨ 功能特性

- 📰 **多源采集**: RSS Feeds、NewsAPI、Finnhub API
- 🤖 **智能分类**: 股市、外汇、商品、宏观经济、加密货币、公司新闻
- 🎯 **智能筛选**: 基于重要性评分的内容筛选
- 🌍 **地区分类**: US、Europe、Asia、Global
- 📧 **邮件推送**: 精美的 HTML 邮件模板
- ⏰ **定时任务**: 每天早上 8 点自动发送

## 📋 系统要求

- Python 3.8+
- Gmail 账户（用于 SMTP 发送）
- API Keys（可选）:
  - NewsAPI Key（免费版 100 次/天）
  - Finnhub API Key（免费版 60 次/分钟）

## 🚀 快速开始

### 1. 安装依赖

```bash
cd /Users/bytedance/Desktop/ai_trading/fin_news
pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env.example` 到 `.env` 并填写配置:

```bash
cp .env.example .env
```

编辑 `.env` 文件，填入你的 API Keys 和邮箱配置。

### 3. 测试运行

```bash
# 手动触发一次新闻采集和邮件发送
python main.py
```

### 4. 启动定时任务

```bash
# 前台运行（用于测试）
python scheduler_runner.py

# 后台运行（生产环境）
nohup python scheduler_runner.py > logs/scheduler.log 2>&1 &
```

## 📁 项目结构

```
fin_news/
├── config/                      # 配置文件
├── src/                         # 源代码
│   ├── collectors/             # 新闻采集器
│   ├── processors/             # 数据处理
│   ├── email_service/          # 邮件服务
│   ├── models/                 # 数据模型
│   └── utils/                  # 工具类
├── templates/                   # 邮件模板
├── logs/                       # 日志目录
├── main.py                     # 主入口
└── scheduler_runner.py         # 定时调度器
```

## 🔧 部署选项

### 本地运行（需要电脑开机）
使用上述的定时任务方式，适合测试和短期使用。

### 云服务器部署（推荐，24/7 运行）
1. **AWS EC2 / Google Cloud / DigitalOcean**: 购买云服务器实例
2. **Heroku**: 免费层可用，添加 `Procfile`
3. **PythonAnywhere**: 专门的 Python 托管服务

### GitHub Actions（完全免费）
使用 GitHub Actions 的定时任务功能，无需服务器。

详见文档中的部署章节。

## 📄 许可

MIT License
