"""
智能对账核心服务
"""
from datetime import datetime, timedelta
from decimal import Decimal
from typing import List, Optional, Dict, Any
from sqlmodel import Session, select
import logging

from ...models.order_models import OrderProcess, ReconciliationRecord, PaymentSchedule
from ...models.reconciliation_models import (
    CustomerAccount, ReconciliationStatement, ReconciliationDetail
)
from ...core.http.client import ExternalAPIClient
from .ai_analyzer import AIReconciliationAnalyzer
from .statement_generator import StatementGenerator
from .reminder_engine import ReminderEngine

logger = logging.getLogger(__name__)


class ReconciliationService:
    """智能对账服务"""
    
    def __init__(self, db_session: Session):
        self.db = db_session
        self.api_client = ExternalAPIClient()
        self.ai_analyzer = AIReconciliationAnalyzer()
        self.statement_generator = StatementGenerator()
        self.reminder_engine = ReminderEngine()
    
    async def sync_order_data(self, customer_code: Optional[str] = None) -> Dict[str, Any]:
        """
        同步订单数据从外部API
        """
        try:
            # 构建查询参数
            params = {
                "EffectStock": 1  # 只获取已审核生效的数据
            }
            if customer_code:
                params["gClient"] = customer_code
            
            # 调用外部API获取数据
            order_data = await self.api_client.get_order_process_data(params)
            
            synced_count = 0
            updated_count = 0
            
            for order_item in order_data:
                # 检查订单是否已存在
                existing_order = self.db.exec(
                    select(OrderProcess).where(OrderProcess.guid == order_item["guid"])
                ).first()
                
                if existing_order:
                    # 更新现有订单
                    self._update_order_from_api_data(existing_order, order_item)
                    updated_count += 1
                else:
                    # 创建新订单
                    new_order = self._create_order_from_api_data(order_item)
                    self.db.add(new_order)
                    synced_count += 1
                
                # 更新或创建付款计划
                await self._update_payment_schedule(order_item)
            
            self.db.commit()
            
            return {
                "success": True,
                "synced_count": synced_count,
                "updated_count": updated_count,
                "total_processed": synced_count + updated_count
            }
            
        except Exception as e:
            logger.error(f"同步订单数据失败: {str(e)}")
            self.db.rollback()
            return {
                "success": False,
                "error": str(e)
            }
    
    async def generate_reconciliation_records(self, customer_code: Optional[str] = None) -> List[ReconciliationRecord]:
        """
        生成对账记录
        """
        try:
            # 获取需要对账的订单
            query = select(OrderProcess).where(OrderProcess.effect_stock == True)
            if customer_code:
                query = query.where(OrderProcess.g_client == customer_code)
            
            orders = self.db.exec(query).all()
            
            reconciliation_records = []
            
            for order in orders:
                # 检查是否已有对账记录
                existing_record = self.db.exec(
                    select(ReconciliationRecord).where(
                        ReconciliationRecord.order_guid == order.guid
                    )
                ).first()
                
                if existing_record:
                    # 更新现有记录
                    await self._update_reconciliation_record(existing_record, order)
                    reconciliation_records.append(existing_record)
                else:
                    # 创建新的对账记录
                    new_record = await self._create_reconciliation_record(order)
                    self.db.add(new_record)
                    reconciliation_records.append(new_record)
            
            self.db.commit()
            return reconciliation_records
            
        except Exception as e:
            logger.error(f"生成对账记录失败: {str(e)}")
            self.db.rollback()
            raise
    
    async def auto_send_statements(self) -> Dict[str, Any]:
        """
        自动发送对账单
        """
        try:
            # 获取启用自动发送的客户
            customers = self.db.exec(
                select(CustomerAccount).where(CustomerAccount.auto_send_statement == True)
            ).all()
            
            sent_count = 0
            failed_count = 0
            results = []
            
            for customer in customers:
                try:
                    # 检查是否需要发送对账单
                    if await self._should_send_statement(customer):
                        statement = await self.generate_statement(customer.customer_code)
                        
                        if statement:
                            # 发送对账单
                            send_result = await self.send_statement(statement.id, auto_send=True)
                            
                            if send_result["success"]:
                                sent_count += 1
                                results.append({
                                    "customer_code": customer.customer_code,
                                    "customer_name": customer.customer_name,
                                    "statement_id": statement.id,
                                    "status": "sent"
                                })
                            else:
                                failed_count += 1
                                results.append({
                                    "customer_code": customer.customer_code,
                                    "customer_name": customer.customer_name,
                                    "status": "failed",
                                    "error": send_result.get("error")
                                })
                
                except Exception as e:
                    failed_count += 1
                    results.append({
                        "customer_code": customer.customer_code,
                        "customer_name": customer.customer_name,
                        "status": "failed",
                        "error": str(e)
                    })
            
            return {
                "success": True,
                "sent_count": sent_count,
                "failed_count": failed_count,
                "results": results
            }
            
        except Exception as e:
            logger.error(f"自动发送对账单失败: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def generate_statement(self, customer_code: str, period_start: Optional[datetime] = None, 
                               period_end: Optional[datetime] = None) -> Optional[ReconciliationStatement]:
        """
        生成对账单
        """
        try:
            # 设置默认对账期间
            if not period_end:
                period_end = datetime.now()
            if not period_start:
                period_start = period_end - timedelta(days=30)  # 默认30天
            
            # 获取客户信息
            customer = self.db.exec(
                select(CustomerAccount).where(CustomerAccount.customer_code == customer_code)
            ).first()
            
            if not customer:
                logger.warning(f"客户不存在: {customer_code}")
                return None
            
            # 获取对账记录
            reconciliation_records = self.db.exec(
                select(ReconciliationRecord).where(
                    ReconciliationRecord.customer_code == customer_code,
                    ReconciliationRecord.created_at >= period_start,
                    ReconciliationRecord.created_at <= period_end
                )
            ).all()
            
            if not reconciliation_records:
                logger.info(f"客户 {customer_code} 在指定期间内无对账记录")
                return None
            
            # 创建对账单
            statement = ReconciliationStatement(
                statement_no=self._generate_statement_no(customer_code),
                customer_code=customer_code,
                customer_name=customer.customer_name,
                period_start=period_start,
                period_end=period_end,
                total_receivable=sum(r.receivable_amount for r in reconciliation_records),
                total_invoiced=sum(r.invoiced_amount for r in reconciliation_records),
                total_received=sum(r.received_amount for r in reconciliation_records),
                total_outstanding=sum(r.outstanding_amount for r in reconciliation_records),
                status="draft"
            )
            
            # AI生成对账说明和风险评估
            ai_content = await self.ai_analyzer.generate_statement_content(
                customer, reconciliation_records
            )
            statement.ai_generated_content = ai_content.get("content")
            statement.risk_assessment = ai_content.get("risk_assessment")
            
            self.db.add(statement)
            self.db.commit()
            self.db.refresh(statement)
            
            # 创建对账明细
            await self._create_statement_details(statement, reconciliation_records)
            
            return statement
            
        except Exception as e:
            logger.error(f"生成对账单失败: {str(e)}")
            self.db.rollback()
            raise
    
    async def send_statement(self, statement_id: int, send_method: str = "email", 
                           sent_by: Optional[str] = None, auto_send: bool = False) -> Dict[str, Any]:
        """
        发送对账单
        """
        try:
            statement = self.db.get(ReconciliationStatement, statement_id)
            if not statement:
                return {"success": False, "error": "对账单不存在"}
            
            # 获取客户信息
            customer = self.db.exec(
                select(CustomerAccount).where(CustomerAccount.customer_code == statement.customer_code)
            ).first()
            
            if not customer:
                return {"success": False, "error": "客户信息不存在"}
            
            # 生成对账单文档
            document_result = await self.statement_generator.generate_document(statement)
            
            if not document_result["success"]:
                return {"success": False, "error": "生成对账单文档失败"}
            
            # 发送对账单
            if send_method == "email":
                send_result = await self.statement_generator.send_by_email(
                    statement, customer, document_result["file_path"]
                )
            else:
                # 手工发送，只标记为已发送
                send_result = {"success": True, "method": "manual"}
            
            if send_result["success"]:
                # 更新对账单状态
                statement.status = "sent"
                statement.send_method = send_method
                statement.sent_by = sent_by or "system"
                statement.sent_at = datetime.now()
                
                self.db.commit()
                
                return {
                    "success": True,
                    "statement_id": statement_id,
                    "send_method": send_method,
                    "file_path": document_result.get("file_path")
                }
            else:
                return {"success": False, "error": send_result.get("error")}
                
        except Exception as e:
            logger.error(f"发送对账单失败: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def process_reminders(self) -> Dict[str, Any]:
        """
        处理催款提醒
        """
        try:
            return await self.reminder_engine.process_all_reminders(self.db)
        except Exception as e:
            logger.error(f"处理催款提醒失败: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def _create_order_from_api_data(self, api_data: Dict[str, Any]) -> OrderProcess:
        """从API数据创建订单对象"""
        return OrderProcess(
            guid=api_data["guid"],
            p_guid=api_data.get("pGuid"),
            iid=api_data["iid"],
            nid=api_data["nid"],
            bid=api_data["bid"],
            p_bid=api_data.get("pBid"),
            cid=api_data["cid"],
            a_user=api_data["aUser"],
            a_dept=api_data["aDept"],
            b_user=api_data["bUser"],
            b_dept=api_data["bDept"],
            g_user=api_data["gUser"],
            g_dept=api_data["gDept"],
            g_client=api_data["gClient"],
            g_c_name=api_data["gCName"],
            b_pid=api_data.get("bPID"),
            v_address=api_data.get("vAddress"),
            v_man=api_data.get("vMan"),
            v_tel=api_data.get("vTel"),
            v_fax=api_data.get("vFax"),
            g_brand=api_data["gBrand"],
            g_idc=api_data.get("gIDC"),
            g_id=api_data["gID"],
            g_model=api_data["gModel"],
            g_name=api_data.get("gName"),
            g_unit=api_data["gUnit"],
            b_numb=Decimal(str(api_data["bNumb"])),
            b_price=Decimal(str(api_data["bPrice"])),
            g_price=Decimal(str(api_data["gPrice"])) if api_data.get("gPrice") else None,
            f_sum_je=Decimal(str(api_data["fSumje"])) if api_data.get("fSumje") else None,
            f_ws_dj=Decimal(str(api_data["fWsDj"])) if api_data.get("fWsDj") else None,
            f_ws_je=Decimal(str(api_data["fWsJe"])) if api_data.get("fWsJe") else None,
            f_se=Decimal(str(api_data["fSe"])),
            v_kh_hth=api_data.get("vKhHth"),
            d_hthq=datetime.fromisoformat(api_data["dHthq"]),
            v_xs_lx=api_data.get("vXsLx"),
            v_fk_fs=api_data.get("vFkFs"),
            f_fk_ts1=api_data.get("fFkTs1"),
            f_fk_bl1=Decimal(str(api_data["fFkBl1"])) if api_data.get("fFkBl1") else None,
            f_fk_ts2=api_data.get("fFkTs2"),
            f_fk_bl2=Decimal(str(api_data["fFkBl2"])) if api_data.get("fFkBl2") else None,
            f_fk_ts3=api_data.get("fFkTs3"),
            f_fk_bl3=Decimal(str(api_data["fFkBl3"])) if api_data.get("fFkBl3") else None,
            f_fk_ts4=api_data.get("fFkTs4"),
            f_fk_bl4=Decimal(str(api_data["fFkBl4"])) if api_data.get("fFkBl4") else None,
            f_fk_ts5=api_data.get("fFkTs5"),
            f_fk_bl5=Decimal(str(api_data["fFkBl5"])) if api_data.get("fFkBl5") else None,
            f_kp_sl=Decimal(str(api_data["fKpSl"])) if api_data.get("fKpSl") else None,
            f_kp_je=Decimal(str(api_data["fKpJe"])) if api_data.get("fKpJe") else None,
            f_dk_je=Decimal(str(api_data["fDkJe"])) if api_data.get("fDkJe") else None,
            f_dk_ce=Decimal(str(api_data["fDkCe"])) if api_data.get("fDkCe") else None,
            f_kp_ce=Decimal(str(api_data["fKpCe"])) if api_data.get("fKpCe") else None,
            create_time=datetime.fromisoformat(api_data["createTime"]),
            update_time=datetime.fromisoformat(api_data["updateTime"]) if api_data.get("updateTime") else None,
            effect_stock=bool(api_data["EffectStock"]),
            v_bz=api_data.get("vBz"),
            v_zdbz=api_data.get("vZdbz")
        )
    
    def _update_order_from_api_data(self, order: OrderProcess, api_data: Dict[str, Any]):
        """更新订单数据"""
        # 更新可能变化的字段
        order.f_kp_sl = Decimal(str(api_data["fKpSl"])) if api_data.get("fKpSl") else None
        order.f_kp_je = Decimal(str(api_data["fKpJe"])) if api_data.get("fKpJe") else None
        order.f_dk_je = Decimal(str(api_data["fDkJe"])) if api_data.get("fDkJe") else None
        order.f_dk_ce = Decimal(str(api_data["fDkCe"])) if api_data.get("fDkCe") else None
        order.f_kp_ce = Decimal(str(api_data["fKpCe"])) if api_data.get("fKpCe") else None
        order.update_time = datetime.fromisoformat(api_data["updateTime"]) if api_data.get("updateTime") else None
        order.effect_stock = bool(api_data["EffectStock"])
    
    async def _update_payment_schedule(self, api_data: Dict[str, Any]):
        """更新付款计划"""
        order_guid = api_data["guid"]
        customer_code = api_data["gClient"]
        
        # 删除现有的付款计划
        existing_schedules = self.db.exec(
            select(PaymentSchedule).where(PaymentSchedule.order_guid == order_guid)
        ).all()
        
        for schedule in existing_schedules:
            self.db.delete(schedule)
        
        # 创建新的付款计划
        base_date = datetime.fromisoformat(api_data["dHthq"])  # 合同交货期作为基准日期
        total_amount = Decimal(str(api_data.get("fSumje", 0)))
        
        for i in range(1, 6):  # 支持5个付款节点
            days_key = f"fFkTs{i}"
            ratio_key = f"fFkBl{i}"
            
            if api_data.get(days_key) and api_data.get(ratio_key):
                payment_days = int(api_data[days_key])
                payment_ratio = Decimal(str(api_data[ratio_key]))
                payment_amount = total_amount * payment_ratio / 100
                
                planned_date = base_date + timedelta(days=payment_days)
                
                schedule = PaymentSchedule(
                    order_guid=order_guid,
                    customer_code=customer_code,
                    payment_stage=i,
                    payment_days=payment_days,
                    payment_ratio=payment_ratio,
                    payment_amount=payment_amount,
                    planned_date=planned_date,
                    status="pending"
                )
                
                # 检查是否逾期
                if planned_date < datetime.now():
                    schedule.status = "overdue"
                    schedule.overdue_days = (datetime.now() - planned_date).days
                
                self.db.add(schedule)
    
    async def _create_reconciliation_record(self, order: OrderProcess) -> ReconciliationRecord:
        """创建对账记录"""
        # 计算应收金额
        receivable_amount = order.f_sum_je or (order.b_numb * order.b_price)
        invoiced_amount = order.f_kp_je or Decimal('0')
        received_amount = order.f_dk_je or Decimal('0')
        outstanding_amount = receivable_amount - received_amount
        
        # AI分析风险等级和推荐操作
        ai_analysis = await self.ai_analyzer.analyze_order_risk(order)
        
        record = ReconciliationRecord(
            order_guid=order.guid,
            customer_code=order.g_client,
            customer_name=order.g_c_name,
            receivable_amount=receivable_amount,
            invoiced_amount=invoiced_amount,
            received_amount=received_amount,
            outstanding_amount=outstanding_amount,
            reconciliation_status="pending",
            risk_level=ai_analysis.get("risk_level", "medium"),
            recommended_action=ai_analysis.get("recommended_action", "monitor"),
            ai_analysis=ai_analysis.get("analysis_text")
        )
        
        return record
    
    async def _update_reconciliation_record(self, record: ReconciliationRecord, order: OrderProcess):
        """更新对账记录"""
        # 重新计算金额
        receivable_amount = order.f_sum_je or (order.b_numb * order.b_price)
        invoiced_amount = order.f_kp_je or Decimal('0')
        received_amount = order.f_dk_je or Decimal('0')
        outstanding_amount = receivable_amount - received_amount
        
        record.receivable_amount = receivable_amount
        record.invoiced_amount = invoiced_amount
        record.received_amount = received_amount
        record.outstanding_amount = outstanding_amount
        record.updated_at = datetime.now()
        
        # 重新进行AI分析
        ai_analysis = await self.ai_analyzer.analyze_order_risk(order)
        record.risk_level = ai_analysis.get("risk_level", "medium")
        record.recommended_action = ai_analysis.get("recommended_action", "monitor")
        record.ai_analysis = ai_analysis.get("analysis_text")
    
    async def _should_send_statement(self, customer: CustomerAccount) -> bool:
        """判断是否应该发送对账单"""
        # 检查上次发送时间
        last_statement = self.db.exec(
            select(ReconciliationStatement)
            .where(ReconciliationStatement.customer_code == customer.customer_code)
            .order_by(ReconciliationStatement.sent_at.desc())
        ).first()
        
        if not last_statement or not last_statement.sent_at:
            return True
        
        # 根据频率判断
        now = datetime.now()
        if customer.statement_frequency == "weekly":
            return (now - last_statement.sent_at).days >= 7
        elif customer.statement_frequency == "monthly":
            return (now - last_statement.sent_at).days >= 30
        elif customer.statement_frequency == "quarterly":
            return (now - last_statement.sent_at).days >= 90
        
        return False
    
    def _generate_statement_no(self, customer_code: str) -> str:
        """生成对账单号"""
        now = datetime.now()
        return f"RC-{customer_code}-{now.strftime('%Y%m%d%H%M%S')}"
    
    async def _create_statement_details(self, statement: ReconciliationStatement, 
                                      reconciliation_records: List[ReconciliationRecord]):
        """创建对账明细"""
        for record in reconciliation_records:
            # 获取订单详情
            order = self.db.exec(
                select(OrderProcess).where(OrderProcess.guid == record.order_guid)
            ).first()
            
            if order:
                detail = ReconciliationDetail(
                    statement_id=statement.id,
                    order_guid=record.order_guid,
                    order_no=order.bid,
                    contract_no=order.v_kh_hth,
                    product_name=order.g_name or order.g_id,
                    product_model=order.g_model,
                    quantity=order.b_numb,
                    unit_price=order.b_price,
                    total_amount=record.receivable_amount,
                    invoiced_amount=record.invoiced_amount,
                    received_amount=record.received_amount,
                    outstanding_amount=record.outstanding_amount,
                    order_date=order.create_time,
                    delivery_date=order.d_hthq,
                    due_date=order.d_hthq,  # 简化处理，实际应根据付款条件计算
                    payment_status="pending" if record.outstanding_amount > 0 else "paid"
                )
                
                self.db.add(detail)
        
        self.db.commit()