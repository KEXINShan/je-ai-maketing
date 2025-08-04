# 企业对账函生成系统

简化版智能对账系统，专注于企业对账函的生成、预览和发送功能。

## 功能特性

### 核心功能
- **模板化生成**: 基于Word模板自动生成企业对账函
- **数据填充**: 自动填充客户名称和对账数据表格
- **文档预览**: 生成前预览功能，确保内容准确
- **邮件发送**: 一键发送对账函到客户邮箱
- **批量处理**: 支持多客户批量生成和发送

### 技术特点
- **简化架构**: 专注核心功能，减少复杂性
- **模块化设计**: 清晰的代码结构，易于维护
- **配置驱动**: 灵活的配置管理
- **错误处理**: 完善的异常处理机制
- **日志记录**: 详细的操作日志

## 文件结构

```
reconciliation/
├── statement_letter_generator.py  # 核心生成器
├── statement_api.py              # API接口
├── statement_config.py           # 配置管理
├── statement_example.py          # 使用示例
├── STATEMENT_README.md           # 文档说明
└── output/                       # 输出目录
    ├── statements/               # 生成的对账函
    └── backup/                   # 备份文件
```

## 快速开始

### 1. 安装依赖

```bash
pip install python-docx flask
```

### 2. 配置环境变量

```bash
# 邮件配置
export SMTP_SERVER="smtp.example.com"
export SMTP_PORT="587"
export SENDER_EMAIL="finance@company.com"
export SENDER_PASSWORD="your_password"
export COMPANY_NAME="宁波捷创技术股份有限公司"

# API配置
export API_BASE_URL="http://localhost:8000"
export API_TIMEOUT="30"
```

### 3. 准备模板文件

确保项目根目录下有 `企业对账函.docx` 模板文件。

### 4. 基本使用

```python
from statement_letter_generator import StatementLetterService

# 初始化服务
service = StatementLetterService()

# 生成对账函
result = service.create_and_preview_statement(
    customer_code="CUST001",
    period_start="2024-01-01", 
    period_end="2024-01-31"
)

if result["success"]:
    print(f"对账函生成成功: {result['generate_result']['filename']}")
    
    # 发送对账函
    send_result = service.send_statement_letter(
        result['generate_result']['file_path'],
        result['customer_data']
    )
    
    if send_result["success"]:
        print("对账函发送成功")
```

## API接口

### 启动API服务

```python
from flask import Flask
from statement_api import statement_bp

app = Flask(__name__)
app.register_blueprint(statement_bp)

if __name__ == "__main__":
    app.run(debug=True, port=5000)
```

### 主要接口

#### 1. 生成对账函
```http
POST /api/statement/generate
Content-Type: application/json

{
    "customer_code": "CUST001",
    "period_start": "2024-01-01",
    "period_end": "2024-01-31"
}
```

#### 2. 预览对账函
```http
POST /api/statement/preview
Content-Type: application/json

{
    "file_path": "/path/to/statement.docx"
}
```

#### 3. 发送对账函
```http
POST /api/statement/send
Content-Type: application/json

{
    "file_path": "/path/to/statement.docx",
    "customer_code": "CUST001",
    "recipient_email": "customer@example.com"
}
```

#### 4. 下载对账函
```http
GET /api/statement/download?file_path=/path/to/statement.docx
```

#### 5. 获取客户列表
```http
GET /api/statement/customers?search=关键词
```

## 配置说明

### 模板配置
- `template_name`: 模板文件名
- `template_path`: 模板文件路径
- `output_dir`: 输出目录
- `font_name`: 字体名称
- `font_size`: 字体大小

### 邮件配置
- `smtp_server`: SMTP服务器
- `smtp_port`: SMTP端口
- `sender_email`: 发件人邮箱
- `sender_password`: 发件人密码
- `use_tls`: 是否使用TLS
- `company_name`: 公司名称

### 安全配置
- `max_file_size`: 最大文件大小
- `allowed_file_types`: 允许的文件类型
- `max_email_recipients`: 最大收件人数量
- `rate_limit`: 请求频率限制

## 使用示例

### 基本生成
```python
# 运行示例
python statement_example.py
```

### 批量处理
```python
from statement_letter_generator import StatementLetterService

service = StatementLetterService()
customers = ["CUST001", "CUST002", "CUST003"]

for customer_code in customers:
    result = service.create_and_preview_statement(
        customer_code, "2024-01-01", "2024-01-31"
    )
    if result["success"]:
        print(f"✓ {customer_code} 生成成功")
```

### 自定义配置
```python
from statement_config import config

# 获取自定义配置
custom_config = config.get_all_config()
custom_config['template']['font_name'] = 'Microsoft YaHei'

service = StatementLetterService(custom_config)
```

## 模板要求

### Word模板结构
1. **客户名称占位符**: 文档中包含 `致：XXXXXXXXXXX`，系统会自动替换为实际客户名称
2. **对账表格**: 文档中包含表格，系统会自动填充对账数据
3. **表格列结构**: 
   - 款项内容
   - 贵公司欠本公司
   - 本公司欠贵公司  
   - 备注

### 数据填充规则
- 客户名称：替换模板中的占位符
- 对账金额：计算总应收、已收、未收金额
- 表格格式：保持原有样式，居中对齐
- 字体设置：使用配置中指定的字体

## 错误处理

### 常见错误
1. **模板文件不存在**: 检查模板路径配置
2. **python-docx未安装**: 安装必需依赖
3. **邮件发送失败**: 检查SMTP配置
4. **文件权限错误**: 检查输出目录权限
5. **客户数据不存在**: 检查客户编码有效性

### 日志查看
```bash
# 查看服务日志
tail -f logs/statement_service.log

# 查看错误日志  
tail -f logs/statement_errors.log
```

## 部署说明

### 开发环境
```bash
# 安装依赖
pip install -r requirements.txt

# 运行示例
python statement_example.py

# 启动API服务
python -c "
from flask import Flask
from statement_api import statement_bp
app = Flask(__name__)
app.register_blueprint(statement_bp)
app.run(debug=True, port=5000)
"
```

### 生产环境
```bash
# 使用gunicorn部署
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

## 扩展功能

### 自定义数据源
```python
class CustomStatementLetterGenerator(StatementLetterGenerator):
    def get_customer_reconciliation_data(self, customer_code, period_start, period_end):
        # 实现自定义数据获取逻辑
        return custom_api_call(customer_code, period_start, period_end)
```

### 自定义模板处理
```python
def custom_fill_template(self, doc, customer_data, reconciliation_data):
    # 实现自定义模板填充逻辑
    pass
```

## 注意事项

1. **模板兼容性**: 确保Word模板格式正确
2. **邮件安全**: 使用应用专用密码，不要使用账户密码
3. **文件管理**: 定期清理生成的文件，避免磁盘空间不足
4. **数据安全**: 敏感信息不要记录在日志中
5. **性能优化**: 批量处理时注意内存使用

## 技术支持

如有问题，请查看：
1. 日志文件：`logs/statement_service.log`
2. 错误日志：`logs/statement_errors.log`
3. 配置验证：运行 `python statement_config.py`
4. 功能测试：运行 `python statement_example.py`

## 更新日志

### v1.0.0 (2024-01-01)
- 初始版本发布
- 基本的对账函生成功能
- Word模板支持
- 邮件发送功能
- API接口
- 配置管理
- 使用示例和文档