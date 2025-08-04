# 智能对账模块

## 概述

智能对账模块是一个完整的自动化对账解决方案，专为有账期的客户设计，提供智能化的对账单生成、风险分析、付款提醒等功能。

## 核心功能

### 1. 自动对账单生成
- 支持按月、按周、按日自动生成对账单
- 多格式输出：Excel、PDF、Word
- 自动发送给客户或手工发送选择
- 模板化设计，支持自定义样式

### 2. AI智能分析
- 订单风险评估（金额、逾期天数、付款比例）
- 客户行为分析（付款习惯、信用评级）
- 智能内容生成（对账说明、风险提示）
- 个性化提醒策略推荐

### 3. 多维度催款策略
- 四级提醒策略：温和→正式→紧急→升级
- 多渠道发送：邮件、短信、电话、微信
- 智能间隔控制，避免过度打扰
- 自动升级机制

### 4. 数据集成
- 支持外部API数据同步
- 财务系统数据导入
- 实时数据更新
- 批量数据处理

## 模块结构

```
reconciliation/
├── __init__.py              # 模块初始化
├── models.py                # 数据模型定义
├── reconciliation_service.py # 核心对账服务
├── ai_analyzer.py           # AI分析器
├── statement_generator.py   # 对账单生成器
├── reminder_engine.py       # 提醒引擎
├── api.py                   # API接口
├── config.py                # 配置管理
├── example.py               # 使用示例
└── README.md                # 说明文档
```

## 数据模型

### OrderProcess（订单流程）
- 订单基本信息（编号、客户、产品等）
- 财务信息（金额、税率、付款方式等）
- 流程状态（开票、付款、交货等）

### ReconciliationRecord（对账记录）
- 对账基础信息
- 金额统计
- 状态跟踪

### PaymentSchedule（付款计划）
- 分期付款安排
- 逾期监控
- 提醒记录

### CustomerAccount（客户账户）
- 客户基本信息
- 信用评级
- 联系方式

### ReconciliationStatement（对账单）
- 对账单头信息
- 汇总数据
- AI分析内容

### ReconciliationDetail（对账明细）
- 订单明细
- 付款状态
- 备注信息

## 核心服务

### ReconciliationService（对账服务）
主要功能：
- `sync_order_data()` - 同步订单数据
- `generate_reconciliation_statement()` - 生成对账单
- `auto_generate_statements()` - 自动生成对账单
- `send_statement_manual()` - 手工发送对账单
- `process_payment_reminders()` - 处理付款提醒

### AIReconciliationAnalyzer（AI分析器）
主要功能：
- `analyze_order_risk()` - 订单风险分析
- `analyze_customer_behavior()` - 客户行为分析
- `generate_statement_content()` - 生成对账内容
- `recommend_reminder_strategy()` - 推荐提醒策略

### StatementGenerator（对账单生成器）
主要功能：
- `generate_statement()` - 生成对账单文档
- `send_statement()` - 发送对账单
- `batch_generate()` - 批量生成

### ReminderEngine（提醒引擎）
主要功能：
- `process_payment_reminders()` - 处理付款提醒
- `send_reminder()` - 发送提醒
- `determine_reminder_strategy()` - 确定提醒策略
- `schedule_reminder()` - 安排提醒

## 配置说明

### 基础配置
```python
# API配置
ORDER_API_URL = "http://124.70.217.98:32708/api/orderprocess/query"
API_TIMEOUT = 30

# 对账单配置
STATEMENT_FREQUENCY = "monthly"  # 生成频率
AUTO_GENERATE_ENABLED = True     # 自动生成
AUTO_SEND_ENABLED = True         # 自动发送

# 文档配置
SUPPORTED_FORMATS = ["excel", "pdf", "word"]
DEFAULT_FORMAT = "excel"
```

### 风险评估配置
```python
RISK_AMOUNT_THRESHOLD = 50000.00      # 金额风险阈值
RISK_OVERDUE_THRESHOLD = 30           # 逾期天数阈值
RISK_PAYMENT_RATIO_THRESHOLD = 0.8    # 付款比例阈值
```

### 提醒策略配置
```python
REMINDER_STRATEGIES = {
    "gentle": {
        "overdue_days_min": 1,
        "overdue_days_max": 15,
        "channels": ["email"],
        "priority": "low"
    },
    "formal": {
        "overdue_days_min": 16,
        "overdue_days_max": 30,
        "channels": ["email", "sms"],
        "priority": "medium"
    },
    # ... 更多策略
}
```

## API接口

### 主要端点

#### 1. 同步订单数据
```
POST /api/reconciliation/sync-orders
```

#### 2. 生成对账单
```
POST /api/reconciliation/generate-statement
```

#### 3. 发送对账单
```
POST /api/reconciliation/send-statement
```

#### 4. 处理提醒
```
POST /api/reconciliation/process-reminders
```

#### 5. 风险分析
```
POST /api/reconciliation/analyze-risk
```

#### 6. 获取对账单列表
```
GET /api/reconciliation/statements
```

#### 7. 获取付款计划
```
GET /api/reconciliation/payment-schedules
```

#### 8. 仪表板数据
```
GET /api/reconciliation/dashboard
```

## 使用示例

### 1. 基础使用
```python
from je_ai_marketing.core.reconciliation import ReconciliationService

# 创建服务实例
service = ReconciliationService()

# 同步订单数据
await service.sync_order_data(
    start_date=date(2024, 1, 1),
    end_date=date(2024, 1, 31),
    customer_codes=["CUST001"]
)

# 生成对账单
result = await service.generate_reconciliation_statement(
    customer_code="CUST001",
    period_start=date(2024, 1, 1),
    period_end=date(2024, 1, 31)
)
```

### 2. AI分析
```python
from je_ai_marketing.core.reconciliation import AIReconciliationAnalyzer

analyzer = AIReconciliationAnalyzer()

# 风险分析
risk_result = await analyzer.analyze_order_risk({
    "customer_code": "CUST001",
    "total_amount": 100000.00,
    "overdue_days": 30
})
```

### 3. 文档生成
```python
from je_ai_marketing.core.reconciliation import StatementGenerator

generator = StatementGenerator()

# 生成Excel对账单
result = await generator.generate_statement(
    statement_data=data,
    output_format="excel",
    file_path="statement.xlsx"
)
```

## 部署说明

### 1. 依赖安装
```bash
pip install fastapi uvicorn sqlalchemy pandas openpyxl reportlab python-docx
```

### 2. 数据库初始化
```python
from je_ai_marketing.core.reconciliation.models import create_tables
create_tables()
```

### 3. 启动服务
```python
from fastapi import FastAPI
from je_ai_marketing.core.reconciliation import reconciliation_router

app = FastAPI()
app.include_router(reconciliation_router)
```

### 4. 定时任务配置
```python
# 使用APScheduler配置定时任务
from apscheduler.schedulers.asyncio import AsyncIOScheduler

scheduler = AsyncIOScheduler()
scheduler.add_job(
    service.auto_generate_statements,
    'cron',
    hour=9,  # 每天9点执行
    minute=0
)
scheduler.start()
```

## 最佳实践

### 1. 数据同步
- 建议每日同步订单数据
- 使用增量同步提高效率
- 设置合适的重试机制

### 2. 对账单生成
- 根据业务需求选择生成频率
- 使用模板提高一致性
- 启用AI分析增强内容质量

### 3. 提醒策略
- 根据客户类型调整策略
- 避免过度提醒影响客户关系
- 监控提醒效果并优化

### 4. 性能优化
- 使用批处理提高效率
- 启用缓存减少重复计算
- 合理设置并发数量

## 注意事项

1. **数据安全**：敏感数据需要加密存储
2. **API限制**：注意外部API的调用频率限制
3. **邮件发送**：配置正确的SMTP服务器
4. **日志记录**：启用详细日志便于问题排查
5. **错误处理**：实现完善的异常处理机制

## 扩展功能

### 1. 多语言支持
- 支持中英文对账单
- 国际化提醒内容

### 2. 移动端支持
- 微信小程序查看
- 手机APP推送

### 3. 高级分析
- 客户画像分析
- 预测性风险评估
- 收款趋势预测

### 4. 集成扩展
- ERP系统集成
- 银行接口对接
- 第三方支付集成

## 技术支持

如有问题或建议，请联系开发团队。

---

**版本**: 1.0.0  
**更新日期**: 2024年1月  
**维护团队**: AI营销系统开发组