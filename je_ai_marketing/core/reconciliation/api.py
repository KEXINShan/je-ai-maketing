"""
智能对账模块API接口
"""
from datetime import datetime, date
from typing import Dict, Any, List, Optional
from decimal import Decimal
import logging
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from pydantic import BaseModel, Field

from .reconciliation_service import ReconciliationService
from .ai_analyzer import AIReconciliationAnalyzer
from .statement_generator import StatementGenerator
from .reminder_engine import ReminderEngine

logger = logging.getLogger(__name__)

# 创建路由器
router = APIRouter(prefix="/api/reconciliation", tags=["智能对账"])


# 请求模型
class SyncOrderDataRequest(BaseModel):
    """同步订单数据请求"""
    start_date: Optional[date] = Field(None, description="开始日期")
    end_date: Optional[date] = Field(None, description="结束日期")
    customer_codes: Optional[List[str]] = Field(None, description="客户编码列表")
    force_update: bool = Field(False, description="是否强制更新")


class GenerateStatementRequest(BaseModel):
    """生成对账单请求"""
    customer_code: str = Field(..., description="客户编码")
    period_start: date = Field(..., description="对账期间开始")
    period_end: date = Field(..., description="对账期间结束")
    statement_type: str = Field("monthly", description="对账单类型")
    auto_send: bool = Field(False, description="是否自动发送")


class SendStatementRequest(BaseModel):
    """发送对账单请求"""
    statement_id: int = Field(..., description="对账单ID")
    recipients: List[str] = Field(..., description="收件人邮箱列表")
    send_method: str = Field("email", description="发送方式")
    custom_message: Optional[str] = Field(None, description="自定义消息")


class ProcessRemindersRequest(BaseModel):
    """处理提醒请求"""
    customer_codes: Optional[List[str]] = Field(None, description="客户编码列表")
    reminder_types: Optional[List[str]] = Field(None, description="提醒类型列表")
    force_send: bool = Field(False, description="是否强制发送")


class AnalyzeRiskRequest(BaseModel):
    """风险分析请求"""
    customer_code: str = Field(..., description="客户编码")
    analysis_type: str = Field("comprehensive", description="分析类型")


# 响应模型
class ApiResponse(BaseModel):
    """API响应基础模型"""
    success: bool = Field(..., description="是否成功")
    message: str = Field(..., description="响应消息")
    data: Optional[Dict[str, Any]] = Field(None, description="响应数据")
    error: Optional[str] = Field(None, description="错误信息")


# 依赖注入
async def get_reconciliation_service() -> ReconciliationService:
    """获取对账服务实例"""
    return ReconciliationService()


async def get_ai_analyzer() -> AIReconciliationAnalyzer:
    """获取AI分析器实例"""
    return AIReconciliationAnalyzer()


async def get_statement_generator() -> StatementGenerator:
    """获取对账单生成器实例"""
    return StatementGenerator()


async def get_reminder_engine() -> ReminderEngine:
    """获取提醒引擎实例"""
    return ReminderEngine()


# API端点
@router.post("/sync-orders", response_model=ApiResponse)
async def sync_order_data(
    request: SyncOrderDataRequest,
    background_tasks: BackgroundTasks,
    service: ReconciliationService = Depends(get_reconciliation_service)
):
    """
    同步订单数据
    """
    try:
        # 后台任务执行同步
        background_tasks.add_task(
            service.sync_order_data,
            start_date=request.start_date,
            end_date=request.end_date,
            customer_codes=request.customer_codes,
            force_update=request.force_update
        )
        
        return ApiResponse(
            success=True,
            message="订单数据同步任务已启动",
            data={"task_status": "started"}
        )
        
    except Exception as e:
        logger.error(f"同步订单数据失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/generate-statement", response_model=ApiResponse)
async def generate_statement(
    request: GenerateStatementRequest,
    service: ReconciliationService = Depends(get_reconciliation_service)
):
    """
    生成对账单
    """
    try:
        result = await service.generate_reconciliation_statement(
            customer_code=request.customer_code,
            period_start=request.period_start,
            period_end=request.period_end,
            statement_type=request.statement_type,
            auto_send=request.auto_send
        )
        
        if result["success"]:
            return ApiResponse(
                success=True,
                message="对账单生成成功",
                data=result
            )
        else:
            return ApiResponse(
                success=False,
                message="对账单生成失败",
                error=result.get("error")
            )
            
    except Exception as e:
        logger.error(f"生成对账单失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/send-statement", response_model=ApiResponse)
async def send_statement(
    request: SendStatementRequest,
    service: ReconciliationService = Depends(get_reconciliation_service)
):
    """
    发送对账单
    """
    try:
        result = await service.send_statement_manual(
            statement_id=request.statement_id,
            recipients=request.recipients,
            send_method=request.send_method,
            custom_message=request.custom_message
        )
        
        if result["success"]:
            return ApiResponse(
                success=True,
                message="对账单发送成功",
                data=result
            )
        else:
            return ApiResponse(
                success=False,
                message="对账单发送失败",
                error=result.get("error")
            )
            
    except Exception as e:
        logger.error(f"发送对账单失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/process-reminders", response_model=ApiResponse)
async def process_reminders(
    request: ProcessRemindersRequest,
    background_tasks: BackgroundTasks,
    service: ReconciliationService = Depends(get_reconciliation_service)
):
    """
    处理付款提醒
    """
    try:
        # 后台任务执行提醒处理
        background_tasks.add_task(
            service.process_payment_reminders,
            customer_codes=request.customer_codes,
            reminder_types=request.reminder_types,
            force_send=request.force_send
        )
        
        return ApiResponse(
            success=True,
            message="付款提醒处理任务已启动",
            data={"task_status": "started"}
        )
        
    except Exception as e:
        logger.error(f"处理付款提醒失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/analyze-risk", response_model=ApiResponse)
async def analyze_risk(
    request: AnalyzeRiskRequest,
    analyzer: AIReconciliationAnalyzer = Depends(get_ai_analyzer)
):
    """
    分析客户风险
    """
    try:
        # 这里需要根据客户编码获取相关数据
        # 简化示例，实际应该从数据库获取
        order_data = {
            "customer_code": request.customer_code,
            "total_amount": Decimal("100000.00"),
            "overdue_days": 30,
            "payment_ratio": Decimal("0.8"),
            "invoice_status": "partial"
        }
        
        result = await analyzer.analyze_order_risk(order_data)
        
        return ApiResponse(
            success=True,
            message="风险分析完成",
            data=result
        )
        
    except Exception as e:
        logger.error(f"风险分析失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/statements", response_model=ApiResponse)
async def get_statements(
    customer_code: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    status: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
    service: ReconciliationService = Depends(get_reconciliation_service)
):
    """
    获取对账单列表
    """
    try:
        # 这里应该实现分页查询逻辑
        # 简化示例
        statements = []
        
        return ApiResponse(
            success=True,
            message="获取对账单列表成功",
            data={
                "statements": statements,
                "total": len(statements),
                "page": page,
                "page_size": page_size
            }
        )
        
    except Exception as e:
        logger.error(f"获取对账单列表失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/payment-schedules", response_model=ApiResponse)
async def get_payment_schedules(
    customer_code: Optional[str] = None,
    overdue_only: bool = False,
    page: int = 1,
    page_size: int = 20,
    service: ReconciliationService = Depends(get_reconciliation_service)
):
    """
    获取付款计划列表
    """
    try:
        # 这里应该实现分页查询逻辑
        # 简化示例
        schedules = []
        
        return ApiResponse(
            success=True,
            message="获取付款计划列表成功",
            data={
                "schedules": schedules,
                "total": len(schedules),
                "page": page,
                "page_size": page_size
            }
        )
        
    except Exception as e:
        logger.error(f"获取付款计划列表失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/dashboard", response_model=ApiResponse)
async def get_dashboard_data(
    service: ReconciliationService = Depends(get_reconciliation_service)
):
    """
    获取对账仪表板数据
    """
    try:
        # 这里应该实现仪表板数据统计
        dashboard_data = {
            "total_receivable": 0,
            "total_outstanding": 0,
            "overdue_count": 0,
            "pending_statements": 0,
            "recent_activities": []
        }
        
        return ApiResponse(
            success=True,
            message="获取仪表板数据成功",
            data=dashboard_data
        )
        
    except Exception as e:
        logger.error(f"获取仪表板数据失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/auto-generate-statements", response_model=ApiResponse)
async def auto_generate_statements(
    background_tasks: BackgroundTasks,
    service: ReconciliationService = Depends(get_reconciliation_service)
):
    """
    自动生成对账单（定时任务触发）
    """
    try:
        # 后台任务执行自动生成
        background_tasks.add_task(service.auto_generate_statements)
        
        return ApiResponse(
            success=True,
            message="自动生成对账单任务已启动",
            data={"task_status": "started"}
        )
        
    except Exception as e:
        logger.error(f"自动生成对账单失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health", response_model=ApiResponse)
async def health_check():
    """
    健康检查
    """
    return ApiResponse(
        success=True,
        message="智能对账模块运行正常",
        data={
            "timestamp": datetime.now().isoformat(),
            "status": "healthy"
        }
    )