"""
催收提醒引擎
"""
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Dict, Any, List, Optional
import logging
from enum import Enum

from ...models.reconciliation_models import ReconciliationRecord, CustomerAccount, ReconciliationStatement
from ...models.order_models import PaymentSchedule
from .ai_analyzer import AIReconciliationAnalyzer

logger = logging.getLogger(__name__)


class ReminderType(Enum):
    """提醒类型"""
    GENTLE = "gentle"  # 温和提醒
    FORMAL = "formal"  # 正式提醒
    URGENT = "urgent"  # 紧急提醒
    ESCALATED = "escalated"  # 升级提醒


class ReminderChannel(Enum):
    """提醒渠道"""
    EMAIL = "email"
    SMS = "sms"
    PHONE = "phone"
    WECHAT = "wechat"


class ReminderEngine:
    """催收提醒引擎"""
    
    def __init__(self, ai_analyzer: AIReconciliationAnalyzer):
        self.ai_analyzer = ai_analyzer
        
        # 提醒策略配置
        self.reminder_config = {
            "gentle_days": 3,  # 温和提醒：逾期3天
            "formal_days": 7,  # 正式提醒：逾期7天
            "urgent_days": 15,  # 紧急提醒：逾期15天
            "escalated_days": 30,  # 升级提醒：逾期30天
            "max_reminders_per_day": 3,  # 每天最大提醒次数
            "reminder_interval_hours": 4  # 提醒间隔小时
        }
    
    async def process_payment_reminders(self, overdue_schedules: List[PaymentSchedule]) -> Dict[str, Any]:
        """
        处理付款提醒
        """
        try:
            results = []
            total_processed = 0
            success_count = 0
            failed_count = 0
            
            for schedule in overdue_schedules:
                try:
                    # 检查是否需要发送提醒
                    if not await self._should_send_reminder(schedule):
                        continue
                    
                    # 分析提醒策略
                    strategy = await self.ai_analyzer.recommend_reminder_strategy(
                        schedule.order_guid, schedule.customer_code
                    )
                    
                    # 生成提醒内容
                    reminder_content = await self._generate_reminder_content(
                        schedule, strategy
                    )
                    
                    # 发送提醒
                    send_result = await self._send_reminder(
                        schedule, reminder_content, strategy
                    )
                    
                    total_processed += 1
                    
                    if send_result["success"]:
                        success_count += 1
                        # 记录提醒历史
                        await self._record_reminder_history(schedule, send_result)
                    else:
                        failed_count += 1
                    
                    results.append({
                        "schedule_id": schedule.id,
                        "customer_code": schedule.customer_code,
                        "order_guid": schedule.order_guid,
                        "reminder_type": strategy.get("reminder_type"),
                        "status": "success" if send_result["success"] else "failed",
                        "message": send_result.get("message", ""),
                        "error": send_result.get("error", "")
                    })
                    
                except Exception as e:
                    failed_count += 1
                    logger.error(f"处理付款提醒失败 - 订单: {schedule.order_guid}, 错误: {str(e)}")
                    results.append({
                        "schedule_id": schedule.id,
                        "customer_code": schedule.customer_code,
                        "order_guid": schedule.order_guid,
                        "status": "failed",
                        "error": str(e)
                    })
            
            return {
                "success": True,
                "total_processed": total_processed,
                "success_count": success_count,
                "failed_count": failed_count,
                "results": results
            }
            
        except Exception as e:
            logger.error(f"处理付款提醒失败: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _should_send_reminder(self, schedule: PaymentSchedule) -> bool:
        """
        判断是否应该发送提醒
        """
        try:
            # 检查是否已逾期
            if schedule.payment_status != "overdue":
                return False
            
            # 检查今日提醒次数
            today_reminders = await self._get_today_reminder_count(schedule.id)
            if today_reminders >= self.reminder_config["max_reminders_per_day"]:
                return False
            
            # 检查最后提醒时间间隔
            last_reminder = await self._get_last_reminder_time(schedule.id)
            if last_reminder:
                hours_since_last = (datetime.now() - last_reminder).total_seconds() / 3600
                if hours_since_last < self.reminder_config["reminder_interval_hours"]:
                    return False
            
            return True
            
        except Exception as e:
            logger.error(f"检查提醒条件失败: {str(e)}")
            return False
    
    async def _generate_reminder_content(self, schedule: PaymentSchedule, 
                                       strategy: Dict[str, Any]) -> Dict[str, Any]:
        """
        生成提醒内容
        """
        try:
            reminder_type = strategy.get("reminder_type", "formal")
            overdue_days = (datetime.now().date() - schedule.due_date).days
            
            # 基础信息
            content_data = {
                "customer_name": schedule.customer_name,
                "order_no": schedule.order_no,
                "due_date": schedule.due_date.strftime("%Y-%m-%d"),
                "amount": float(schedule.amount),
                "overdue_days": overdue_days,
                "reminder_type": reminder_type
            }
            
            # 根据提醒类型生成不同内容
            if reminder_type == ReminderType.GENTLE.value:
                content = await self._generate_gentle_reminder(content_data)
            elif reminder_type == ReminderType.FORMAL.value:
                content = await self._generate_formal_reminder(content_data)
            elif reminder_type == ReminderType.URGENT.value:
                content = await self._generate_urgent_reminder(content_data)
            elif reminder_type == ReminderType.ESCALATED.value:
                content = await self._generate_escalated_reminder(content_data)
            else:
                content = await self._generate_formal_reminder(content_data)
            
            return content
            
        except Exception as e:
            logger.error(f"生成提醒内容失败: {str(e)}")
            return {
                "subject": "付款提醒",
                "content": "请及时处理逾期付款。",
                "channels": ["email"]
            }
    
    async def _generate_gentle_reminder(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """生成温和提醒内容"""
        subject = f"友情提醒：订单 {data['order_no']} 付款事宜"
        
        content_parts = []
        content_parts.append(f"尊敬的{data['customer_name']}，")
        content_parts.append("\n\n希望您一切安好！")
        content_parts.append(f"\n\n我们注意到您的订单 {data['order_no']} 付款已逾期 {data['overdue_days']} 天。")
        content_parts.append(f"应付金额：¥{data['amount']:,.2f}")
        content_parts.append(f"原定付款日期：{data['due_date']}")
        content_parts.append("\n\n如果您已经安排付款，请忽略此提醒。")
        content_parts.append("如有任何疑问或需要协助，请随时联系我们。")
        content_parts.append("\n\n谢谢您的配合！")
        content_parts.append("\n\n此致")
        content_parts.append("\n敬礼！")
        
        return {
            "subject": subject,
            "content": "".join(content_parts),
            "channels": ["email"],
            "priority": "low"
        }
    
    async def _generate_formal_reminder(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """生成正式提醒内容"""
        subject = f"付款提醒：订单 {data['order_no']} 逾期通知"
        
        content_parts = []
        content_parts.append(f"尊敬的{data['customer_name']}，")
        content_parts.append(f"\n\n根据我们的记录，您的订单 {data['order_no']} 付款已逾期 {data['overdue_days']} 天。")
        content_parts.append(f"\n订单详情：")
        content_parts.append(f"- 订单号：{data['order_no']}")
        content_parts.append(f"- 应付金额：¥{data['amount']:,.2f}")
        content_parts.append(f"- 原定付款日期：{data['due_date']}")
        content_parts.append(f"- 逾期天数：{data['overdue_days']} 天")
        content_parts.append("\n\n请您尽快安排付款，以避免影响后续合作。")
        content_parts.append("如有疑问，请及时与我们联系。")
        content_parts.append("\n\n谢谢您的理解与配合！")
        content_parts.append("\n\n此致")
        content_parts.append("\n敬礼！")
        
        return {
            "subject": subject,
            "content": "".join(content_parts),
            "channels": ["email", "sms"],
            "priority": "medium"
        }
    
    async def _generate_urgent_reminder(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """生成紧急提醒内容"""
        subject = f"紧急付款通知：订单 {data['order_no']} 严重逾期"
        
        content_parts = []
        content_parts.append(f"尊敬的{data['customer_name']}，")
        content_parts.append(f"\n\n您的订单 {data['order_no']} 付款已严重逾期 {data['overdue_days']} 天。")
        content_parts.append(f"\n订单详情：")
        content_parts.append(f"- 订单号：{data['order_no']}")
        content_parts.append(f"- 应付金额：¥{data['amount']:,.2f}")
        content_parts.append(f"- 原定付款日期：{data['due_date']}")
        content_parts.append(f"- 逾期天数：{data['overdue_days']} 天")
        content_parts.append("\n\n⚠️ 重要提醒：")
        content_parts.append("长期逾期可能影响您的信用记录和后续合作。")
        content_parts.append("请您立即安排付款或与我们联系说明情况。")
        content_parts.append("\n\n我们期待您的及时回复。")
        content_parts.append("\n\n此致")
        content_parts.append("\n敬礼！")
        
        return {
            "subject": subject,
            "content": "".join(content_parts),
            "channels": ["email", "sms", "phone"],
            "priority": "high"
        }
    
    async def _generate_escalated_reminder(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """生成升级提醒内容"""
        subject = f"最终通知：订单 {data['order_no']} 付款催收"
        
        content_parts = []
        content_parts.append(f"尊敬的{data['customer_name']}，")
        content_parts.append(f"\n\n您的订单 {data['order_no']} 付款已逾期 {data['overdue_days']} 天。")
        content_parts.append("这是我们的最终付款通知。")
        content_parts.append(f"\n订单详情：")
        content_parts.append(f"- 订单号：{data['order_no']}")
        content_parts.append(f"- 应付金额：¥{data['amount']:,.2f}")
        content_parts.append(f"- 原定付款日期：{data['due_date']}")
        content_parts.append(f"- 逾期天数：{data['overdue_days']} 天")
        content_parts.append("\n\n🚨 严重警告：")
        content_parts.append("如果在收到此通知后7个工作日内仍未收到付款，")
        content_parts.append("我们将采取进一步的法律行动来追收欠款。")
        content_parts.append("\n\n请立即联系我们安排付款事宜。")
        content_parts.append("\n\n此致")
        content_parts.append("\n敬礼！")
        
        return {
            "subject": subject,
            "content": "".join(content_parts),
            "channels": ["email", "sms", "phone"],
            "priority": "critical"
        }
    
    async def _send_reminder(self, schedule: PaymentSchedule, 
                           content: Dict[str, Any], strategy: Dict[str, Any]) -> Dict[str, Any]:
        """
        发送提醒
        """
        try:
            channels = content.get("channels", ["email"])
            results = []
            
            for channel in channels:
                if channel == "email":
                    result = await self._send_email_reminder(schedule, content)
                elif channel == "sms":
                    result = await self._send_sms_reminder(schedule, content)
                elif channel == "phone":
                    result = await self._send_phone_reminder(schedule, content)
                elif channel == "wechat":
                    result = await self._send_wechat_reminder(schedule, content)
                else:
                    result = {"success": False, "error": f"不支持的提醒渠道: {channel}"}
                
                results.append({
                    "channel": channel,
                    "success": result["success"],
                    "message": result.get("message", ""),
                    "error": result.get("error", "")
                })
            
            # 判断整体发送结果
            success_channels = [r for r in results if r["success"]]
            
            return {
                "success": len(success_channels) > 0,
                "channels_sent": len(success_channels),
                "total_channels": len(channels),
                "results": results,
                "message": f"成功发送到 {len(success_channels)}/{len(channels)} 个渠道"
            }
            
        except Exception as e:
            logger.error(f"发送提醒失败: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _send_email_reminder(self, schedule: PaymentSchedule, 
                                 content: Dict[str, Any]) -> Dict[str, Any]:
        """发送邮件提醒"""
        try:
            # 这里应该集成实际的邮件发送服务
            logger.info(f"发送邮件提醒 - 客户: {schedule.customer_code}, 订单: {schedule.order_no}")
            
            # 模拟邮件发送
            return {
                "success": True,
                "message": "邮件提醒发送成功"
            }
            
        except Exception as e:
            logger.error(f"邮件提醒发送失败: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _send_sms_reminder(self, schedule: PaymentSchedule, 
                               content: Dict[str, Any]) -> Dict[str, Any]:
        """发送短信提醒"""
        try:
            # 这里应该集成实际的短信发送服务
            logger.info(f"发送短信提醒 - 客户: {schedule.customer_code}, 订单: {schedule.order_no}")
            
            # 模拟短信发送
            return {
                "success": True,
                "message": "短信提醒发送成功"
            }
            
        except Exception as e:
            logger.error(f"短信提醒发送失败: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _send_phone_reminder(self, schedule: PaymentSchedule, 
                                 content: Dict[str, Any]) -> Dict[str, Any]:
        """发送电话提醒"""
        try:
            # 这里应该集成实际的电话提醒服务
            logger.info(f"安排电话提醒 - 客户: {schedule.customer_code}, 订单: {schedule.order_no}")
            
            # 模拟电话提醒安排
            return {
                "success": True,
                "message": "电话提醒已安排"
            }
            
        except Exception as e:
            logger.error(f"电话提醒安排失败: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _send_wechat_reminder(self, schedule: PaymentSchedule, 
                                  content: Dict[str, Any]) -> Dict[str, Any]:
        """发送微信提醒"""
        try:
            # 这里应该集成微信企业号或其他微信API
            logger.info(f"发送微信提醒 - 客户: {schedule.customer_code}, 订单: {schedule.order_no}")
            
            # 模拟微信提醒发送
            return {
                "success": True,
                "message": "微信提醒发送成功"
            }
            
        except Exception as e:
            logger.error(f"微信提醒发送失败: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _record_reminder_history(self, schedule: PaymentSchedule, 
                                     send_result: Dict[str, Any]) -> None:
        """记录提醒历史"""
        try:
            # 这里应该将提醒记录保存到数据库
            logger.info(f"记录提醒历史 - 订单: {schedule.order_no}")
            
        except Exception as e:
            logger.error(f"记录提醒历史失败: {str(e)}")
    
    async def _get_today_reminder_count(self, schedule_id: int) -> int:
        """获取今日提醒次数"""
        try:
            # 这里应该从数据库查询今日提醒次数
            return 0
            
        except Exception as e:
            logger.error(f"获取今日提醒次数失败: {str(e)}")
            return 0
    
    async def _get_last_reminder_time(self, schedule_id: int) -> Optional[datetime]:
        """获取最后提醒时间"""
        try:
            # 这里应该从数据库查询最后提醒时间
            return None
            
        except Exception as e:
            logger.error(f"获取最后提醒时间失败: {str(e)}")
            return None
    
    async def generate_reminder_report(self, date_range: Dict[str, Any]) -> Dict[str, Any]:
        """
        生成提醒报告
        """
        try:
            # 这里应该从数据库统计提醒数据
            report_data = {
                "period": {
                    "start_date": date_range.get("start_date"),
                    "end_date": date_range.get("end_date")
                },
                "summary": {
                    "total_reminders": 0,
                    "successful_reminders": 0,
                    "failed_reminders": 0,
                    "response_rate": 0.0,
                    "payment_rate": 0.0
                },
                "by_type": {
                    "gentle": {"count": 0, "success_rate": 0.0},
                    "formal": {"count": 0, "success_rate": 0.0},
                    "urgent": {"count": 0, "success_rate": 0.0},
                    "escalated": {"count": 0, "success_rate": 0.0}
                },
                "by_channel": {
                    "email": {"count": 0, "success_rate": 0.0},
                    "sms": {"count": 0, "success_rate": 0.0},
                    "phone": {"count": 0, "success_rate": 0.0},
                    "wechat": {"count": 0, "success_rate": 0.0}
                },
                "top_customers": [],  # 提醒次数最多的客户
                "effectiveness": {
                    "avg_response_time": 0.0,  # 平均响应时间（小时）
                    "payment_conversion": 0.0  # 付款转化率
                }
            }
            
            return {
                "success": True,
                "report": report_data
            }
            
        except Exception as e:
            logger.error(f"生成提醒报告失败: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }