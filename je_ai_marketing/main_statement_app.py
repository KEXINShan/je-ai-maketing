"""
企业对账函系统主应用
整合文档处理和智能对账模块功能
"""

import os
import sys
import logging
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from contextlib import asynccontextmanager
import uvicorn

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# 导入核心模块
from core.reconciliation import (
    statement_router,
    init_statement_service,
    setup_logging,
    config
)

# 配置日志
setup_logging()
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动事件
    logger.info("企业对账函系统启动中...")
    
    # 初始化服务
    try:
        init_statement_service()
        logger.info("企业对账函服务初始化成功")
    except Exception as e:
        logger.error(f"服务初始化失败: {e}")
        # 不抛出异常，允许系统继续启动
    
    # 创建必要的目录
    try:
        output_dir = Path("output/reconciliation")
        output_dir.mkdir(parents=True, exist_ok=True)
        logger.info("输出目录创建成功")
    except Exception as e:
        logger.error(f"目录创建失败: {e}")
    
    logger.info("企业对账函系统启动完成")
    
    yield
    
    # 关闭事件
    logger.info("企业对账函系统正在关闭...")

# 创建FastAPI应用
app = FastAPI(
    title="企业对账函管理系统",
    description="智能生成、预览和发送企业对账函",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# 配置模板目录
templates_dir = project_root / "core" / "reconciliation" / "templates"
templates = Jinja2Templates(directory=str(templates_dir))

# 配置静态文件目录（如果需要）
static_dir = project_root / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

# 注册API路由
app.include_router(statement_router, prefix="/api/reconciliation", tags=["企业对账函"])

@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """主页面 - 企业对账函管理界面"""
    return templates.TemplateResponse("statement_interface.html", {"request": request})

@app.get("/health")
async def health_check():
    """健康检查端点"""
    return {
        "status": "healthy",
        "service": "企业对账函管理系统",
        "version": "2.0.0"
    }

@app.get("/system-info")
async def system_info():
    """系统信息端点"""
    return {
        "system": "企业对账函管理系统",
        "version": "2.0.0",
        "features": [
            "企业对账函生成",
            "PDF/Word文档输出",
            "邮件发送功能",
            "预览功能",
            "客户管理"
        ],
        "api_endpoints": [
            "/api/reconciliation/create",
            "/api/reconciliation/preview/{customer_name}",
            "/api/reconciliation/download/{customer_name}",
            "/api/reconciliation/send-email",
            "/api/reconciliation/customers",
            "/api/reconciliation/system-status"
        ]
    }

# 错误处理
@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    """404错误处理"""
    return templates.TemplateResponse(
        "error.html", 
        {"request": request, "error": "页面未找到", "status_code": 404},
        status_code=404
    )

@app.exception_handler(500)
async def internal_error_handler(request: Request, exc):
    """500错误处理"""
    logger.error(f"内部服务器错误: {exc}")
    return templates.TemplateResponse(
        "error.html",
        {"request": request, "error": "内部服务器错误", "status_code": 500},
        status_code=500
    )

def create_error_template():
    """创建错误页面模板"""
    error_template = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>错误 - 企业对账函系统</title>
    <style>
        body {
            font-family: 'Microsoft YaHei', Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            text-align: center;
            padding: 50px;
            margin: 0;
        }
        .error-container {
            max-width: 600px;
            margin: 0 auto;
            background: rgba(255, 255, 255, 0.1);
            padding: 40px;
            border-radius: 10px;
            backdrop-filter: blur(10px);
        }
        h1 { font-size: 3em; margin-bottom: 20px; }
        p { font-size: 1.2em; margin-bottom: 30px; }
        a {
            color: white;
            text-decoration: none;
            background: rgba(255, 255, 255, 0.2);
            padding: 10px 20px;
            border-radius: 5px;
            transition: background 0.3s ease;
        }
        a:hover { background: rgba(255, 255, 255, 0.3); }
    </style>
</head>
<body>
    <div class="error-container">
        <h1>{{ status_code }}</h1>
        <p>{{ error }}</p>
        <a href="/">返回首页</a>
    </div>
</body>
</html>
    """
    
    error_template_path = templates_dir / "error.html"
    with open(error_template_path, 'w', encoding='utf-8') as f:
        f.write(error_template)

def main():
    """主函数"""
    # 确保模板目录存在
    templates_dir.mkdir(parents=True, exist_ok=True)
    
    # 创建错误页面模板
    create_error_template()
    
    # 启动服务器
    logger.info("正在启动企业对账函管理系统...")
    
    uvicorn.run(
        "main_statement_app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
        access_log=True
    )

if __name__ == "__main__":
    main()