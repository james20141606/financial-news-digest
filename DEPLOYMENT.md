# 云端部署指南

本文档介绍如何将金融新闻推送系统部署到云端，实现 24/7 运行，无需本地电脑开机。

## 部署选项对比

| 方案 | 费用 | 难度 | 推荐度 | 说明 |
|------|------|------|--------|------|
| **GitHub Actions** | 免费 | ⭐ 简单 | ⭐⭐⭐⭐⭐ | 最推荐，完全免费，配置简单 |
| **PythonAnywhere** | 免费/$5/月 | ⭐⭐ 简单 | ⭐⭐⭐⭐ | 专为 Python 设计，易用 |
| **Heroku** | $7/月 | ⭐⭐ 中等 | ⭐⭐⭐ | 功能强大，需付费 |
| **AWS EC2** | $5-10/月 | ⭐⭐⭐ 复杂 | ⭐⭐ | 灵活但配置复杂 |
| **DigitalOcean** | $5/月 | ⭐⭐⭐ 复杂 | ⭐⭐ | 性价比高，需要 Linux 知识 |

---

## 方案一: GitHub Actions（推荐，完全免费）

### 优点
- ✅ 完全免费
- ✅ 无需服务器
- ✅ 配置简单
- ✅ 自动运行

### 步骤

#### 1. 创建 GitHub 仓库

```bash
cd /Users/bytedance/Desktop/ai_trading/fin_news
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/your-username/fin-news.git
git push -u origin main
```

#### 2. 配置 GitHub Secrets

在 GitHub 仓库页面：
1. Settings → Secrets and variables → Actions
2. 添加以下 secrets:
   - `NEWSAPI_KEY`
   - `FINNHUB_API_KEY`
   - `SMTP_USERNAME`
   - `SMTP_PASSWORD`
   - `EMAIL_RECIPIENTS`

#### 3. 创建 GitHub Actions 工作流

创建文件 `.github/workflows/daily-news.yml`:

```yaml
name: Daily Financial News

on:
  schedule:
    # 每天 8:00 AM EST (13:00 UTC)
    - cron: '0 13 * * *'
  workflow_dispatch:  # 允许手动触发

jobs:
  send-news:
    runs-on: ubuntu-latest

    steps:
    - name: Checkout code
      uses: actions/checkout@v3

    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.9'

    - name: Install dependencies
      run: |
        pip install -r requirements.txt

    - name: Create .env file
      run: |
        echo "NEWSAPI_KEY=${{ secrets.NEWSAPI_KEY }}" >> .env
        echo "FINNHUB_API_KEY=${{ secrets.FINNHUB_API_KEY }}" >> .env
        echo "SMTP_SERVER=smtp.gmail.com" >> .env
        echo "SMTP_PORT=587" >> .env
        echo "SMTP_USERNAME=${{ secrets.SMTP_USERNAME }}" >> .env
        echo "SMTP_PASSWORD=${{ secrets.SMTP_PASSWORD }}" >> .env
        echo "EMAIL_RECIPIENTS=${{ secrets.EMAIL_RECIPIENTS }}" >> .env
        echo "SCHEDULE_CRON=0 8 * * *" >> .env

    - name: Run news collection and email
      run: python main.py
```

#### 4. 推送并测试

```bash
git add .github/workflows/daily-news.yml
git commit -m "Add GitHub Actions workflow"
git push

# 手动触发测试
# 在 GitHub 页面: Actions → Daily Financial News → Run workflow
```

---

## 方案二: PythonAnywhere

### 优点
- ✅ 免费层可用
- ✅ 专为 Python 设计
- ✅ 简单易用

### 步骤

#### 1. 注册账户
访问 https://www.pythonanywhere.com 注册免费账户

#### 2. 上传代码

```bash
# 在本地打包
cd /Users/bytedance/Desktop/ai_trading
tar -czf fin_news.tar.gz fin_news/

# 上传到 PythonAnywhere Files 页面
```

#### 3. 解压并安装依赖

在 PythonAnywhere 的 Bash console:

```bash
tar -xzf fin_news.tar.gz
cd fin_news
pip install --user -r requirements.txt
```

#### 4. 配置环境变量

编辑 `.env` 文件，填入配置。

#### 5. 设置定时任务

在 PythonAnywhere 的 Tasks 页面:
- 时间: 08:00 (UTC)
- 命令: `cd /home/your-username/fin_news && python main.py`

---

## 方案三: Heroku

### 优点
- ✅ 部署简单
- ✅ 功能强大
- ❌ 需付费 ($7/月)

### 步骤

#### 1. 安装 Heroku CLI

```bash
brew install heroku/brew/heroku
heroku login
```

#### 2. 创建 Heroku 应用

```bash
cd /Users/bytedance/Desktop/ai_trading/fin_news
heroku create your-app-name
```

#### 3. 添加配置文件

创建 `Procfile`:

```
worker: python scheduler_runner.py
```

创建 `runtime.txt`:

```
python-3.9.18
```

#### 4. 配置环境变量

```bash
heroku config:set NEWSAPI_KEY=your_key
heroku config:set FINNHUB_API_KEY=your_key
heroku config:set SMTP_USERNAME=your_email
heroku config:set SMTP_PASSWORD=your_password
heroku config:set EMAIL_RECIPIENTS=email1@example.com,email2@example.com
heroku config:set SCHEDULE_CRON="0 8 * * *"
```

#### 5. 部署

```bash
git add .
git commit -m "Deploy to Heroku"
git push heroku main

# 启动 worker
heroku ps:scale worker=1
```

---

## 方案四: AWS EC2（适合技术用户）

### 步骤概要

1. **启动 EC2 实例**: Ubuntu 22.04 LTS, t2.micro（免费层）
2. **连接服务器**: `ssh -i your-key.pem ubuntu@your-ip`
3. **安装 Python**:
   ```bash
   sudo apt update
   sudo apt install python3-pip python3-venv -y
   ```
4. **上传代码**: 使用 `scp` 或 `git clone`
5. **安装依赖**: `pip install -r requirements.txt`
6. **配置 systemd 服务**:

创建 `/etc/systemd/system/finnews.service`:

```ini
[Unit]
Description=Financial News Scheduler
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/fin_news
ExecStart=/usr/bin/python3 /home/ubuntu/fin_news/scheduler_runner.py
Restart=always

[Install]
WantedBy=multi-user.target
```

7. **启动服务**:
   ```bash
   sudo systemctl enable finnews
   sudo systemctl start finnews
   sudo systemctl status finnews
   ```

---

## 方案五: DigitalOcean Droplet

步骤与 AWS EC2 类似:

1. 创建 Droplet（$5/月）
2. 选择 Ubuntu 22.04
3. SSH 连接并安装依赖
4. 配置 systemd 服务
5. 启动服务

---

## 定时任务时区说明

### GitHub Actions
使用 UTC 时间，需要转换:
- 美东 8:00 AM = UTC 13:00
- 中国 8:00 AM = UTC 00:00

### PythonAnywhere
使用 UTC 时间

### Heroku/AWS/DigitalOcean
可以设置服务器时区:
```bash
sudo timedatectl set-timezone America/New_York
```

---

## 监控和日志

### GitHub Actions
- 在 Actions 页面查看运行日志
- 可以配置失败通知

### 其他平台
查看日志:
```bash
tail -f logs/finnews.log
```

---

## 故障排查

### 邮件未收到
1. 检查日志确认是否执行
2. 检查垃圾邮件文件夹
3. 验证 SMTP 配置

### 定时任务未触发
1. 检查时区设置
2. 检查 cron 表达式
3. 查看平台日志

---

## 成本估算

| 方案 | 月费用 |
|------|--------|
| GitHub Actions | $0 |
| PythonAnywhere 免费层 | $0 |
| PythonAnywhere 付费 | $5 |
| Heroku | $7 |
| AWS EC2 t2.micro | $0（首年免费）/$5 |
| DigitalOcean | $5 |

**推荐**: 优先使用 GitHub Actions，完全免费且稳定可靠！
