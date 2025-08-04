# 企业对账函管理系统

## 📋 系统概述

企业对账函管理系统是一个智能化的文档处理和邮件发送平台，专门用于生成、预览和发送企业对账函。系统集成了文档处理工具模块和智能对账模块，提供完整的对账函管理解决方案。

## ✨ 主要功能

### 🏢 核心功能
- **企业对账函生成**: 基于信阳系统API数据自动生成对账函
- **多格式输出**: 支持Word文档和PDF文件格式
- **实时预览**: 在发送前预览对账函内容
- **邮件发送**: 自动发送对账函到指定邮箱
- **客户管理**: 管理客户信息和联系方式

### 📊 技术特性
- **模板化生成**: 使用可配置的文档模板
- **中文支持**: 完整的中文字体和格式支持
- **错误处理**: 完善的错误处理和日志记录
- **API集成**: 与信阳系统API无缝集成
- **Web界面**: 现代化的Web管理界面

## 🚀 快速开始

### 1. 系统要求
- Python 3.8 或更高版本
- Windows 操作系统（推荐）
- 至少 2GB 可用内存
- 网络连接（用于API调用和邮件发送）

### 2. 安装和启动

#### 方法一：使用启动脚本（推荐）
```bash
# 运行启动脚本
python start_statement_system.py
```

#### 方法二：手动安装
```bash
# 1. 安装依赖
pip install -r requirements_statement.txt

# 2. 启动系统
python main_statement_app.py
```

### 3. 访问系统
启动成功后，在浏览器中访问：
- **主界面**: http://localhost:8000
- **API文档**: http://localhost:8000/docs
- **系统状态**: http://localhost:8000/health

## 📖 使用指南

### 🎯 基本操作流程

1. **选择客户**
   - 在客户信息卡片中选择或输入客户名称
   - 填写客户邮箱地址
   - 选择对账期间

2. **加载数据**
   - 点击"加载对账数据"按钮
   - 系统将从信阳系统API获取对账数据

3. **生成预览**
   - 点击"生成预览"按钮
   - 在预览区域查看对账函内容

4. **下载文件**
   - 选择输出格式（PDF或Word）
   - 点击"下载文件"按钮

5. **发送邮件**
   - 选择邮件模板
   - 点击"发送邮件"按钮

### 🔧 配置说明

#### 邮件配置
在 `core/reconciliation/config.py` 中配置SMTP设置：
```python
SMTP_SERVER = "your-smtp-server.com"
SMTP_PORT = 587
SMTP_USERNAME = "your-email@company.com"
SMTP_PASSWORD = "your-password"
SMTP_USE_TLS = True
```

#### API配置
配置信阳系统API地址：
```python
ORDER_API_URL = "http://124.70.217.98:32708/api/orderprocess/query"
```

## 🏗️ 系统架构

### 📁 项目结构
```
je_ai_marketing/
├── core/
│   ├── doc_tools/                 # 文档处理工具模块
│   │   ├── __init__.py
│   │   ├── statement_letter_generator.py  # 对账函生成器
│   │   ├── word_utils.py
│   │   └── pdf_utils.py
│   └── reconciliation/           # 智能对账模块
│       ├── __init__.py
│       ├── statement_service.py  # 核心服务
│       ├── email_service.py      # 邮件服务
│       ├── statement_api_new.py  # API接口
│       ├── config.py             # 配置管理
│       └── templates/            # 前端模板
├── main_statement_app.py         # 主应用
├── start_statement_system.py     # 启动脚本
├── requirements_statement.txt    # 依赖包
└── README_STATEMENT_SYSTEM.md    # 说明文档
```

### 🔄 数据流程
1. **前端界面** → 用户操作
2. **API接口** → 处理HTTP请求
3. **服务层** → 业务逻辑处理
4. **文档工具** → 生成Word/PDF文档
5. **邮件服务** → 发送邮件
6. **外部API** → 获取对账数据

## 🔌 API接口

### 核心接口

#### 创建对账函
```http
POST /api/reconciliation/create
Content-Type: application/json

{
    "customer_name": "客户名称",
    "period": "current_month"
}
```

#### 预览对账函
```http
GET /api/reconciliation/preview/{customer_name}
```

#### 下载对账函
```http
GET /api/reconciliation/download/{customer_name}?format=pdf
```

#### 发送邮件
```http
POST /api/reconciliation/send-email
Content-Type: application/json

{
    "customer_data": {...},
    "reconciliation_data": [...],
    "email_config": {
        "to_email": "customer@company.com",
        "template": "default"
    }
}
```

### 管理接口

#### 获取客户列表
```http
GET /api/reconciliation/customers
```

#### 系统状态
```http
GET /api/reconciliation/system-status
```

#### 清理文件
```http
POST /api/reconciliation/cleanup
```

## 🛠️ 开发指南

### 添加新功能

1. **扩展文档模板**
   - 修改 `statement_letter_generator.py` 中的模板
   - 添加新的字段和格式

2. **自定义邮件模板**
   - 在 `email_service.py` 中添加新模板
   - 配置模板选择器

3. **集成新的API**
   - 修改 `statement_service.py` 中的数据获取逻辑
   - 添加新的数据源支持

### 调试和日志

系统使用完善的日志记录：
- 日志文件位置: `logs/reconciliation.log`
- 日志级别: INFO, DEBUG, ERROR
- 实时日志查看: 控制台输出

## 🔒 安全考虑

- **敏感信息**: 邮箱密码等敏感信息应使用环境变量
- **文件权限**: 生成的文档文件具有适当的访问权限
- **API安全**: 建议在生产环境中添加认证机制
- **数据验证**: 所有输入数据都经过验证和清理

## 🐛 故障排除

### 常见问题

1. **依赖包安装失败**
   ```bash
   # 升级pip
   python -m pip install --upgrade pip
   
   # 使用国内镜像
   pip install -r requirements_statement.txt -i https://pypi.tuna.tsinghua.edu.cn/simple/
   ```

2. **Word文档生成失败**
   - 检查 python-docx 是否正确安装
   - 确认模板文件路径正确

3. **PDF转换失败**
   - 安装 Microsoft Word（用于docx2pdf）
   - 或使用 win32com 作为备选方案

4. **邮件发送失败**
   - 检查SMTP配置
   - 确认网络连接
   - 验证邮箱密码

5. **API调用失败**
   - 检查信阳系统API地址
   - 确认网络连接
   - 查看API响应日志

### 日志分析
```bash
# 查看最新日志
tail -f logs/reconciliation.log

# 搜索错误信息
grep "ERROR" logs/reconciliation.log
```

## 📞 技术支持

如遇到问题，请：
1. 查看日志文件获取详细错误信息
2. 检查系统配置是否正确
3. 确认所有依赖包已正确安装
4. 联系技术支持团队

## 📄 许可证

本项目为内部使用系统，版权归JE AI Marketing团队所有。

---

**版本**: 2.0.0  
**更新日期**: 2024年12月  
**维护团队**: JE AI Marketing Team