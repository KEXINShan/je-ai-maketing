"""
智能对账模块 - 企业对账函API接口
提供预览和发送企业对账函的Web API
"""
import os
import logging
from typing import Dict, Any, Optional
from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, EmailStr

from .statement_service import ReconciliationStatementService

logger = logging.getLogger(__name__)

# 创建API路由
router = APIRouter(tags=["企业对账函"])

# 全局服务实例
statement_service = None


def init_statement_service(config=None):
    """初始化对账函服务"""
    global statement_service
    statement_service = ReconciliationStatementService(config)


# 请求模型
class CreateStatementRequest(BaseModel):
    """创建对账函请求"""
    customer_name: str
    customer_code: str
    customer_email: Optional[str] = None
    reconciliation_items: list
    
    class Config:
        schema_extra = {
            "example": {
                "customer_name": "测试客户",
                "customer_code": "CUST001",
                "customer_email": "customer@example.com",
                "reconciliation_items": [
                    {
                        "order_no": "ORD001",
                        "order_date": "2024-01-01",
                        "receivable_amount": 10000.00,
                        "received_amount": 5000.00,
                        "outstanding_amount": 5000.00,
                        "description": "订单描述"
                    }
                ]
            }
        }


class SendEmailRequest(BaseModel):
    """发送邮件请求"""
    customer_name: str
    recipient_email: EmailStr
    template_name: Optional[str] = "default"
    custom_subject: Optional[str] = None
    custom_body: Optional[str] = None
    
    class Config:
        schema_extra = {
            "example": {
                "customer_name": "测试客户",
                "recipient_email": "customer@example.com",
                "template_name": "default"
            }
        }


# API端点
@router.post("/create")
async def create_statement(request: CreateStatementRequest):
    """
    创建企业对账函
    根据提供的客户信息和对账数据生成Word和PDF格式的对账函
    """
    try:
        if not statement_service:
            raise HTTPException(status_code=500, detail="对账函服务未初始化")
        
        # 构造API数据格式
        api_data = {
            "customer_name": request.customer_name,
            "customer_code": request.customer_code,
            "email": request.customer_email,
            "reconciliation_items": request.reconciliation_items
        }
        
        # 创建对账函
        result = statement_service.create_statement_from_api(api_data)
        
        if result.get("success"):
            return {
                "success": True,
                "message": "企业对账函创建成功",
                "data": {
                    "customer_name": result.get("customer_name"),
                    "filename": result.get("filename"),
                    "generated_at": result.get("generated_at"),
                    "has_pdf": result.get("pdf_available", False),
                    "total_amount": result.get("total_amount", 0)
                }
            }
        else:
            raise HTTPException(status_code=400, detail=result.get("error", "创建失败"))
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"创建对账函API错误: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/preview/{customer_name}")
async def preview_statement(customer_name: str):
    """
    预览企业对账函
    返回指定客户的对账函预览数据，包括文件信息和内容摘要
    """
    try:
        if not statement_service:
            raise HTTPException(status_code=500, detail="对账函服务未初始化")
        
        # 获取预览数据
        preview_data = statement_service.get_statement_preview(customer_name=customer_name)
        
        if preview_data.get("success"):
            return {
                "success": True,
                "message": "预览数据获取成功",
                "data": preview_data
            }
        else:
            raise HTTPException(status_code=404, detail=preview_data.get("error", "预览数据获取失败"))
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"预览对账函API错误: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/download/{customer_name}")
async def download_statement(customer_name: str, file_type: str = "pdf"):
    """
    下载企业对账函文件
    支持下载PDF或Word格式的对账函文件
    """
    try:
        if not statement_service:
            raise HTTPException(status_code=500, detail="对账函服务未初始化")
        
        # 查找文件
        customer_list = statement_service.get_customer_list()
        customer_data = next((c for c in customer_list if c["customer_name"] == customer_name), None)
        
        if not customer_data:
            raise HTTPException(status_code=404, detail="未找到指定客户的对账函")
        
        # 确定文件路径
        if file_type.lower() == "pdf":
            file_path = customer_data.get("pdf_file_path")
            if not file_path or not os.path.exists(file_path):
                raise HTTPException(status_code=404, detail="PDF文件不存在")
            media_type = "application/pdf"
            filename = f"企业对账函_{customer_name}.pdf"
        else:
            file_path = customer_data.get("file_path")
            if not file_path or not os.path.exists(file_path):
                raise HTTPException(status_code=404, detail="Word文件不存在")
            media_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            filename = f"企业对账函_{customer_name}.docx"
        
        return FileResponse(
            path=file_path,
            media_type=media_type,
            filename=filename
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"下载对账函API错误: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/send-email")
async def send_statement_email(request: SendEmailRequest):
    """
    发送企业对账函邮件
    将指定客户的对账函PDF文件发送到指定邮箱
    """
    try:
        if not statement_service:
            raise HTTPException(status_code=500, detail="对账函服务未初始化")
        
        # 发送邮件
        result = statement_service.send_statement_email(
            customer_name=request.customer_name,
            recipient_email=str(request.recipient_email),
            template_name=request.template_name or "default",
            custom_subject=request.custom_subject,
            custom_body=request.custom_body
        )
        
        if result.get("success"):
            return {
                "success": True,
                "message": "邮件发送成功",
                "data": {
                    "sent_to": result.get("sent_to"),
                    "sent_at": result.get("sent_at")
                }
            }
        else:
            raise HTTPException(status_code=400, detail=result.get("error", "邮件发送失败"))
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"发送邮件API错误: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/customers")
async def get_customer_list():
    """
    获取客户列表
    返回所有已生成对账函的客户信息
    """
    try:
        if not statement_service:
            raise HTTPException(status_code=500, detail="对账函服务未初始化")
        
        customer_list = statement_service.get_customer_list()
        
        return {
            "success": True,
            "message": "客户列表获取成功",
            "data": customer_list
        }
        
    except Exception as e:
        logger.error(f"获取客户列表API错误: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/email-templates")
async def get_email_templates():
    """
    获取邮件模板列表
    返回可用的邮件模板信息
    """
    try:
        templates = {
            "default": {
                "name": "默认模板",
                "description": "标准的企业对账函邮件模板"
            },
            "urgent": {
                "name": "紧急模板", 
                "description": "用于紧急情况的对账函邮件模板"
            }
        }
        
        return {
            "success": True,
            "message": "邮件模板获取成功",
            "data": templates
        }
        
    except Exception as e:
        logger.error(f"获取邮件模板API错误: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/system-status")
async def get_system_status():
    """
    获取系统状态
    检查各个组件的配置和可用性
    """
    try:
        if not statement_service:
            return {
                "success": False,
                "message": "对账函服务未初始化"
            }
        
        # 验证系统配置
        validation_result = statement_service.validate_system_config()
        
        # 测试邮件连接
        email_test_result = statement_service.test_email_connection()
        
        return {
            "success": True,
            "message": "系统状态检查完成",
            "data": {
                "config_validation": validation_result,
                "email_connection": email_test_result
            }
        }
        
    except Exception as e:
        logger.error(f"系统状态检查API错误: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/cleanup")
async def cleanup_old_files(days_old: int = 30):
    """
    清理旧文件
    删除指定天数之前的对账函文件
    """
    try:
        if not statement_service:
            raise HTTPException(status_code=500, detail="对账函服务未初始化")
        
        result = statement_service.cleanup_old_files(days_old)
        
        if result.get("success"):
            return {
                "success": True,
                "message": result.get("message"),
                "data": {
                    "cleaned_files_count": len(result.get("cleaned_files", []))
                }
            }
        else:
            raise HTTPException(status_code=500, detail=result.get("error", "清理失败"))
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"清理文件API错误: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))