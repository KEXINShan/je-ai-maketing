# 智能对账模块部署指南

## 概述

本指南将帮助您快速部署和配置智能对账模块，实现自动化对账、AI风险分析和智能催款功能。

## 系统要求

### 软件环境
- Python 3.8+
- MySQL 8.0+
- Redis 6.0+（可选，用于缓存）

### Python依赖包
```bash
pip install fastapi uvicorn sqlalchemy pymysql redis
pip install pandas openpyxl python-docx reportlab
pip install requests aiohttp pydantic
pip install python-multipart jinja2
```

## 快速开始

### 1. 数据库配置

#### 创建数据库
```sql
CREATE DATABASE reconciliation_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'reconciliation_user'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON reconciliation_db.* TO 'reconciliation_user'@'localhost';
FLUSH PRIVILEGES;
```

#### 初始化表结构
```python
from je_ai_marketing.core.reconciliation.models import create_tables
from sqlalchemy import create_engine

# 创建数据库连接
engine = create_engine(
    "mysql+pymysql://reconciliation_user:your_password@localhost/reconciliation_db"
)

# 创建所有表
create_tables(engine)
```

### 2. 配置文件设置

创建配置文件 `config.yaml`:

```yaml
# 数据库配置
database:
  url: "mysql+pymysql://reconciliation_user:your_password@localhost/reconciliation_db"
  pool_size: 10
  max_overflow: 20

# API配置
api:
  base_url: "http://124.70.217.98:32708"
  timeout: 30
  max_retries: 3

# 邮件配置
email:
  smtp_server: "smtp.example.com"
  smtp_port: 587
  username: "your_email@example.com"
  password: "your_email_password"
  use_tls: true

# AI配置
ai:
  enabled: true
  model_name: "gpt-3.5-turbo"
  api_key: "your_openai_api_key"

# 文档输出配置
documents:
  output_path: "./output"
  formats: ["excel", "pdf", "word"]
```

### 3. 启动服务

#### 方式一：直接启动
```python
import uvicorn
from fastapi import FastAPI
from je_ai_marketing.core.reconciliation.api import reconciliation_router

app = FastAPI(title="智能对账系统")
app.include_router(reconciliation_router, prefix="/api/reconciliation")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

#### 方式二：使用命令行
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 4. 验证部署

运行测试脚本验证功能：
```python
python -m je_ai_marketing.core.reconciliation.test_reconciliation
```

## 详细配置

### 1. 风险评估配置

```python
from je_ai_marketing.core.reconciliation.config import ReconciliationConfig

config = ReconciliationConfig(
    # 风险阈值设置
    risk_amount_threshold=50000.0,  # 高风险金额阈值
    risk_overdue_days_threshold=30,  # 逾期天数阈值
    risk_payment_ratio_threshold=0.8,  # 付款比例阈值
    
    # 提醒策略
    reminder_strategies=[
        {
            "stage": 1,
            "days_before_due": 3,
            "channels": ["email"],
            "template": "friendly_reminder"
        },
        {
            "stage": 2, 
            "days_after_due": 7,
            "channels": ["email", "sms"],
            "template": "urgent_reminder"
        },
        {
            "stage": 3,
            "days_after_due": 15,
            "channels": ["email", "sms", "wechat"],
            "template": "final_notice"
        }
    ]
)
```

### 2. 对账单模板配置

```python
# Excel模板配置
excel_template = {
    "title": "对账单",
    "company_name": "您的公司名称",
    "logo_path": "./assets/logo.png",
    "styles": {
        "header": {"font_size": 16, "bold": True},
        "title": {"font_size": 14, "bold": True},
        "data": {"font_size": 10}
    }
}

# PDF模板配置  
pdf_template = {
    "page_size": "A4",
    "margins": {"top": 72, "bottom": 72, "left": 72, "right": 72},
    "fonts": {
        "title": {"name": "SimHei", "size": 16},
        "content": {"name": "SimSun", "size": 10}
    }
}
```

### 3. AI分析配置

```python
ai_config = {
    "enabled": True,
    "model_name": "gpt-3.5-turbo",
    "temperature": 0.3,
    "max_tokens": 1000,
    "analysis_prompts": {
        "risk_assessment": "分析客户付款风险...",
        "payment_prediction": "预测客户付款行为...",
        "reminder_strategy": "推荐催款策略..."
    }
}
```

## API使用示例

### 1. 同步订单数据
```python
import requests

response = requests.post(
    "http://localhost:8000/api/reconciliation/sync-orders",
    json={
        "start_date": "2024-01-01",
        "end_date": "2024-01-31",
        "customer_codes": ["C001", "C002"]
    }
)
```

### 2. 生成对账单
```python
response = requests.post(
    "http://localhost:8000/api/reconciliation/generate-statement",
    json={
        "customer_code": "C001",
        "period_start": "2024-01-01", 
        "period_end": "2024-01-31",
        "statement_type": "monthly",
        "output_formats": ["excel", "pdf"],
        "auto_send": True
    }
)
```

### 3. 风险分析
```python
response = requests.post(
    "http://localhost:8000/api/reconciliation/analyze-risk",
    json={
        "customer_code": "C001",
        "analysis_type": "payment_behavior"
    }
)
```

## 定时任务配置

### 使用Celery配置定时任务

```python
from celery import Celery
from celery.schedules import crontab

app = Celery('reconciliation_tasks')

# 配置定时任务
app.conf.beat_schedule = {
    # 每日数据同步
    'daily-sync': {
        'task': 'reconciliation.tasks.sync_daily_data',
        'schedule': crontab(hour=1, minute=0),  # 每天凌晨1点
    },
    # 每周生成对账单
    'weekly-statements': {
        'task': 'reconciliation.tasks.generate_weekly_statements', 
        'schedule': crontab(day_of_week=1, hour=9, minute=0),  # 每周一上午9点
    },
    # 每日催款提醒
    'daily-reminders': {
        'task': 'reconciliation.tasks.process_daily_reminders',
        'schedule': crontab(hour=10, minute=0),  # 每天上午10点
    }
}
```

## 监控和日志

### 1. 日志配置
```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('reconciliation.log'),
        logging.StreamHandler()
    ]
)
```

### 2. 性能监控
```python
# 添加性能监控中间件
from fastapi import Request
import time

@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response
```

## 安全配置

### 1. API认证
```python
from fastapi.security import HTTPBearer
from fastapi import Depends, HTTPException

security = HTTPBearer()

async def verify_token(token: str = Depends(security)):
    # 验证JWT token
    if not verify_jwt_token(token.credentials):
        raise HTTPException(status_code=401, detail="Invalid token")
    return token
```

### 2. 数据加密
```python
from cryptography.fernet import Fernet

# 敏感数据加密
def encrypt_sensitive_data(data: str) -> str:
    key = Fernet.generate_key()
    f = Fernet(key)
    encrypted_data = f.encrypt(data.encode())
    return encrypted_data.decode()
```

## 故障排除

### 常见问题

1. **数据库连接失败**
   - 检查数据库服务是否启动
   - 验证连接字符串和凭据
   - 确认防火墙设置

2. **API调用超时**
   - 增加timeout设置
   - 检查网络连接
   - 验证API服务状态

3. **文档生成失败**
   - 检查输出目录权限
   - 验证模板文件存在
   - 确认字体文件可用

4. **邮件发送失败**
   - 验证SMTP配置
   - 检查邮箱认证
   - 确认网络连接

### 日志分析
```bash
# 查看错误日志
grep "ERROR" reconciliation.log

# 查看性能日志
grep "Process-Time" reconciliation.log

# 实时监控
tail -f reconciliation.log
```

## 扩展功能

### 1. 自定义分析规则
```python
class CustomRiskAnalyzer:
    def analyze_customer_risk(self, customer_data):
        # 自定义风险分析逻辑
        pass
```

### 2. 多语言支持
```python
# 添加国际化支持
from babel import Locale
from babel.dates import format_date

def format_statement_date(date_obj, locale='zh_CN'):
    return format_date(date_obj, locale=locale)
```

### 3. 移动端集成
```python
# 添加移动端API
@app.get("/api/mobile/dashboard")
async def mobile_dashboard():
    return {"status": "success", "data": dashboard_data}
```

## 维护和更新

### 1. 数据备份
```bash
# 数据库备份
mysqldump -u reconciliation_user -p reconciliation_db > backup.sql

# 恢复数据
mysql -u reconciliation_user -p reconciliation_db < backup.sql
```

### 2. 版本更新
```bash
# 更新代码
git pull origin main

# 更新依赖
pip install -r requirements.txt --upgrade

# 数据库迁移
python migrate.py
```

### 3. 性能优化
- 定期清理历史数据
- 优化数据库索引
- 调整缓存策略
- 监控系统资源

## 技术支持

如有问题，请联系技术支持团队或查看详细文档：
- 邮箱：support@example.com
- 文档：https://docs.example.com/reconciliation
- 问题反馈：https://github.com/example/reconciliation/issues