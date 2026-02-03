# 快速开始指南

## 📝 前提条件

1. Python 3.8 或更高版本
2. Gmail 账户
3. （可选）NewsAPI 和 Finnhub API Keys

## 🚀 5 分钟快速部署

### 方式一: 本地运行（测试用）

```bash
# 1. 进入项目目录
cd /Users/bytedance/Desktop/ai_trading/fin_news

# 2. 安装依赖
pip install -r requirements.txt

# 3. 配置环境变量
cp .env.example .env
# 编辑 .env 文件，填入你的配置

# 4. 验证配置
python verify_setup.py

# 5. 测试运行
python main.py

# 6. 启动定时任务（每天 8:00 发送）
python scheduler_runner.py
```

### 方式二: GitHub Actions 部署（推荐，免费）

```bash
# 1. 创建 GitHub 仓库
cd /Users/bytedance/Desktop/ai_trading/fin_news
git init
git add .
git commit -m "Initial commit"

# 2. 在 GitHub 上创建仓库，然后推送
git remote add origin https://github.com/YOUR_USERNAME/fin-news.git
git push -u origin main

# 3. 在 GitHub 仓库设置 Secrets
# Settings → Secrets and variables → Actions → New repository secret
# 添加以下 secrets:
#   - NEWSAPI_KEY (可选)
#   - FINNHUB_API_KEY (可选)
#   - SMTP_USERNAME (你的 Gmail)
#   - SMTP_PASSWORD (Gmail 应用专用密码)
#   - EMAIL_RECIPIENTS (james20141606@gmail.com,sm13533@nyu.edu)

# 4. 完成！GitHub Actions 会每天自动运行
# 可以在 Actions 标签页手动触发测试
```

## 🔑 获取 Gmail 应用专用密码

1. 访问 https://myaccount.google.com/security
2. 开启"两步验证"（必须）
3. 搜索"应用专用密码"
4. 选择"邮件"和"Mac"（或其他设备）
5. 复制生成的 16 位密码（格式: xxxx xxxx xxxx xxxx）
6. 将密码（去掉空格）填入 `.env` 的 `SMTP_PASSWORD`

## 🔑 获取 API Keys（可选）

### NewsAPI（免费 100 次/天）
1. 访问 https://newsapi.org/register
2. 注册并获取 API Key
3. 填入 `.env` 的 `NEWSAPI_KEY`

### Finnhub（免费 60 次/分钟）
1. 访问 https://finnhub.io/register
2. 注册并获取 API Key
3. 填入 `.env` 的 `FINNHUB_API_KEY`

**注意**: 即使不配置 API Keys，系统也能正常运行（仅使用 RSS Feeds）

## 📧 .env 配置示例

```env
# API Keys (可选，不配置也能用)
NEWSAPI_KEY=your_newsapi_key_here
FINNHUB_API_KEY=your_finnhub_key_here

# Email Configuration (必须)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=abcd efgh ijkl mnop  # 16位应用专用密码

# Recipients (必须)
EMAIL_RECIPIENTS=james20141606@gmail.com,sm13533@nyu.edu

# Scheduler (可选，默认每天 8:00)
SCHEDULE_CRON=0 8 * * *
```

## ✅ 验证配置

```bash
python verify_setup.py
```

应该看到所有项都打勾 ✓

## 🧪 测试运行

```bash
# 手动触发一次，测试整个流程
python main.py
```

检查:
1. 控制台输出是否正常
2. 两个邮箱是否收到邮件
3. 邮件内容和格式是否正确
4. 检查 `logs/finnews.log` 日志

## 📅 修改推送时间

编辑 `.env` 中的 `SCHEDULE_CRON`:

```env
# 每天早上 7:00
SCHEDULE_CRON=0 7 * * *

# 每天早上 8:30
SCHEDULE_CRON=30 8 * * *

# 每天上午 10:00
SCHEDULE_CRON=0 10 * * *

# 每 6 小时推送一次
SCHEDULE_CRON=0 */6 * * *
```

Cron 格式: `分钟 小时 日 月 星期`

## 🐛 常见问题

### Q: 邮件发送失败？
A:
1. 确认开启了 Gmail 两步验证
2. 确认使用的是应用专用密码（16 位）
3. 检查邮箱地址是否正确
4. 查看日志: `tail -f logs/finnews.log`

### Q: 没有收到新闻？
A:
1. 检查是否有新闻被采集（查看日志）
2. 检查邮件是否在垃圾箱
3. 尝试降低筛选阈值（修改 config/config.yaml）

### Q: 本地运行需要一直开机吗？
A:
- 是的，本地运行需要电脑开机
- 推荐使用 GitHub Actions 部署，完全免费且无需服务器
- 详见 DEPLOYMENT.md

### Q: 想要更多新闻源？
A:
编辑 `config/config.yaml`，在 `rss_feeds` 中添加更多 RSS 源

### Q: 可以自定义邮件模板吗？
A:
可以！编辑 `templates/email_template.html`

## 📚 更多文档

- [完整部署指南](DEPLOYMENT.md) - 云端部署选项
- [README](README.md) - 完整功能介绍
- [配置说明](config/config.yaml) - 详细配置选项

## 💡 下一步

1. ✅ 完成基础配置
2. 🧪 测试运行验证
3. 🚀 选择部署方式（本地或云端）
4. 📧 每天早上收到金融新闻！

祝使用愉快！ 📰✨
