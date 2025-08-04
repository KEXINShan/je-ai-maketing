"""
AI智能分析模块
"""
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Dict, Any, List, Optional
import json
import logging

from ...models.order_models import OrderProcess, ReconciliationRecord
from ...models.reconciliation_models import CustomerAccount

logger = logging.getLogger(__name__)


class AIReconciliationAnalyzer:
    """AI对账分析器"""
    
    def __init__(self):
        self.risk_thresholds = {
            "amount_high": Decimal('100000'),  # 高金额阈值
            "amount_medium": Decimal('50000'),  # 中等金额阈值
            "overdue_high": 30,  # 高风险逾期天数
            "overdue_medium": 15,  # 中等风险逾期天数
        }
    
    async def analyze_order_risk(self, order: OrderProcess) -> Dict[str, Any]:
        """
        分析订单风险等级
        """
        try:
            risk_factors = []
            risk_score = 0
            
            # 计算基础信息
            total_amount = order.f_sum_je or (order.b_numb * order.b_price)
            received_amount = order.f_dk_je or Decimal('0')
            outstanding_amount = total_amount - received_amount
            
            # 1. 金额风险评估
            if outstanding_amount >= self.risk_thresholds["amount_high"]:
                risk_score += 30
                risk_factors.append("高额未收款")
            elif outstanding_amount >= self.risk_thresholds["amount_medium"]:
                risk_score += 15
                risk_factors.append("中等金额未收款")
            
            # 2. 逾期风险评估
            if order.d_hthq:
                days_overdue = (datetime.now() - order.d_hthq).days
                if days_overdue > self.risk_thresholds["overdue_high"]:
                    risk_score += 40
                    risk_factors.append(f"严重逾期({days_overdue}天)")
                elif days_overdue > self.risk_thresholds["overdue_medium"]:
                    risk_score += 20
                    risk_factors.append(f"逾期({days_overdue}天)")
                elif days_overdue > 0:
                    risk_score += 10
                    risk_factors.append(f"轻微逾期({days_overdue}天)")
            
            # 3. 付款比例分析
            if total_amount > 0:
                payment_ratio = received_amount / total_amount
                if payment_ratio == 0:
                    risk_score += 25
                    risk_factors.append("未收到任何款项")
                elif payment_ratio < Decimal('0.3'):
                    risk_score += 15
                    risk_factors.append("收款比例过低")
                elif payment_ratio < Decimal('0.6'):
                    risk_score += 10
                    risk_factors.append("收款进度缓慢")
            
            # 4. 开票状态分析
            invoiced_amount = order.f_kp_je or Decimal('0')
            if invoiced_amount == 0 and outstanding_amount > 0:
                risk_score += 20
                risk_factors.append("未开票")
            elif invoiced_amount < outstanding_amount:
                risk_score += 10
                risk_factors.append("开票不完整")
            
            # 确定风险等级
            if risk_score >= 60:
                risk_level = "high"
                recommended_action = "urgent_follow_up"
            elif risk_score >= 30:
                risk_level = "medium"
                recommended_action = "follow_up"
            else:
                risk_level = "low"
                recommended_action = "monitor"
            
            # 生成分析文本
            analysis_text = self._generate_analysis_text(
                order, risk_factors, risk_score, outstanding_amount
            )
            
            return {
                "risk_level": risk_level,
                "risk_score": risk_score,
                "risk_factors": risk_factors,
                "recommended_action": recommended_action,
                "analysis_text": analysis_text,
                "outstanding_amount": float(outstanding_amount),
                "payment_ratio": float(received_amount / total_amount) if total_amount > 0 else 0
            }
            
        except Exception as e:
            logger.error(f"AI风险分析失败: {str(e)}")
            return {
                "risk_level": "medium",
                "risk_score": 50,
                "risk_factors": ["分析异常"],
                "recommended_action": "manual_review",
                "analysis_text": f"风险分析异常: {str(e)}"
            }
    
    async def analyze_customer_behavior(self, customer: CustomerAccount, 
                                      historical_records: List[ReconciliationRecord]) -> Dict[str, Any]:
        """
        分析客户付款行为
        """
        try:
            if not historical_records:
                return {
                    "behavior_score": 100,
                    "payment_pattern": "new_customer",
                    "average_delay": 0,
                    "dispute_rate": 0,
                    "recommendations": ["建立付款历史记录"]
                }
            
            # 计算付款行为指标
            total_orders = len(historical_records)
            on_time_payments = 0
            total_delay_days = 0
            disputes = 0
            
            for record in historical_records:
                if record.reconciliation_status == "confirmed":
                    on_time_payments += 1
                elif record.reconciliation_status == "disputed":
                    disputes += 1
                
                # 计算延迟天数（简化计算）
                if record.last_reminder_date and record.confirmed_date:
                    delay = (record.confirmed_date - record.last_reminder_date).days
                    total_delay_days += max(0, delay)
            
            # 计算指标
            on_time_rate = on_time_payments / total_orders if total_orders > 0 else 0
            average_delay = total_delay_days / total_orders if total_orders > 0 else 0
            dispute_rate = disputes / total_orders if total_orders > 0 else 0
            
            # 计算行为评分
            behavior_score = 100
            behavior_score -= (1 - on_time_rate) * 40  # 按时付款率影响
            behavior_score -= min(average_delay * 2, 30)  # 平均延迟影响
            behavior_score -= dispute_rate * 20  # 争议率影响
            behavior_score = max(0, behavior_score)
            
            # 确定付款模式
            if on_time_rate >= 0.9:
                payment_pattern = "excellent"
            elif on_time_rate >= 0.7:
                payment_pattern = "good"
            elif on_time_rate >= 0.5:
                payment_pattern = "average"
            else:
                payment_pattern = "poor"
            
            # 生成建议
            recommendations = self._generate_behavior_recommendations(
                on_time_rate, average_delay, dispute_rate
            )
            
            return {
                "behavior_score": round(behavior_score, 2),
                "payment_pattern": payment_pattern,
                "on_time_rate": round(on_time_rate, 2),
                "average_delay": round(average_delay, 1),
                "dispute_rate": round(dispute_rate, 2),
                "total_orders": total_orders,
                "recommendations": recommendations
            }
            
        except Exception as e:
            logger.error(f"客户行为分析失败: {str(e)}")
            return {
                "behavior_score": 50,
                "payment_pattern": "unknown",
                "error": str(e)
            }
    
    async def generate_statement_content(self, customer: CustomerAccount, 
                                       reconciliation_records: List[ReconciliationRecord]) -> Dict[str, str]:
        """
        生成AI对账单内容
        """
        try:
            # 计算汇总信息
            total_outstanding = sum(r.outstanding_amount for r in reconciliation_records)
            high_risk_count = len([r for r in reconciliation_records if r.risk_level == "high"])
            overdue_count = len([r for r in reconciliation_records if r.outstanding_amount > 0])
            
            # 生成个性化内容
            content_parts = []
            
            # 开头问候
            content_parts.append(f"尊敬的{customer.customer_name}，")
            content_parts.append("感谢您一直以来对我们的信任与支持。")
            
            # 对账概况
            content_parts.append(f"\n本期对账涉及{len(reconciliation_records)}笔订单，")
            content_parts.append(f"总计未收款金额为{total_outstanding:,.2f}元。")
            
            # 风险提醒
            if high_risk_count > 0:
                content_parts.append(f"\n其中{high_risk_count}笔订单需要您的特别关注，")
                content_parts.append("建议优先处理以维护良好的合作关系。")
            
            if overdue_count > 0:
                content_parts.append(f"\n目前有{overdue_count}笔款项已到付款期，")
                content_parts.append("请您安排及时付款。")
            
            # 结尾
            content_parts.append("\n如有任何疑问，请随时与我们联系。")
            content_parts.append("期待您的及时回复和付款安排。")
            
            content = "".join(content_parts)
            
            # 生成风险评估
            risk_assessment = self._generate_risk_assessment(
                total_outstanding, high_risk_count, overdue_count
            )
            
            return {
                "content": content,
                "risk_assessment": risk_assessment
            }
            
        except Exception as e:
            logger.error(f"生成对账单内容失败: {str(e)}")
            return {
                "content": "系统生成的标准对账单内容",
                "risk_assessment": "风险评估异常"
            }
    
    async def recommend_reminder_strategy(self, customer: CustomerAccount, 
                                        overdue_records: List[ReconciliationRecord]) -> Dict[str, Any]:
        """
        推荐催款策略
        """
        try:
            if not overdue_records:
                return {
                    "strategy": "no_action",
                    "message": "无需催款",
                    "next_action_days": 0
                }
            
            # 分析客户历史行为
            behavior_analysis = await self.analyze_customer_behavior(customer, overdue_records)
            
            # 计算逾期严重程度
            max_overdue_days = 0
            total_overdue_amount = Decimal('0')
            
            for record in overdue_records:
                # 简化计算逾期天数
                if record.created_at:
                    days_overdue = (datetime.now() - record.created_at).days
                    max_overdue_days = max(max_overdue_days, days_overdue)
                total_overdue_amount += record.outstanding_amount
            
            # 确定催款策略
            if behavior_analysis["payment_pattern"] == "excellent":
                if max_overdue_days <= 7:
                    strategy = "gentle_reminder"
                    message = "友好提醒，可能是疏忽"
                    next_action_days = 7
                else:
                    strategy = "formal_reminder"
                    message = "正式提醒，可能遇到特殊情况"
                    next_action_days = 3
            elif behavior_analysis["payment_pattern"] == "good":
                if max_overdue_days <= 15:
                    strategy = "formal_reminder"
                    message = "正式催款提醒"
                    next_action_days = 5
                else:
                    strategy = "urgent_reminder"
                    message = "紧急催款，需要关注"
                    next_action_days = 2
            else:
                if total_overdue_amount >= self.risk_thresholds["amount_high"]:
                    strategy = "escalated_reminder"
                    message = "升级催款，涉及高额款项"
                    next_action_days = 1
                elif max_overdue_days >= 30:
                    strategy = "escalated_reminder"
                    message = "升级催款，严重逾期"
                    next_action_days = 1
                else:
                    strategy = "urgent_reminder"
                    message = "紧急催款提醒"
                    next_action_days = 3
            
            return {
                "strategy": strategy,
                "message": message,
                "next_action_days": next_action_days,
                "max_overdue_days": max_overdue_days,
                "total_overdue_amount": float(total_overdue_amount),
                "behavior_score": behavior_analysis["behavior_score"]
            }
            
        except Exception as e:
            logger.error(f"推荐催款策略失败: {str(e)}")
            return {
                "strategy": "manual_review",
                "message": "需要人工审核",
                "next_action_days": 1
            }
    
    def _generate_analysis_text(self, order: OrderProcess, risk_factors: List[str], 
                              risk_score: int, outstanding_amount: Decimal) -> str:
        """生成分析文本"""
        parts = []
        
        parts.append(f"订单{order.bid}风险分析：")
        parts.append(f"未收金额{outstanding_amount:,.2f}元，")
        parts.append(f"风险评分{risk_score}分。")
        
        if risk_factors:
            parts.append(f"主要风险因素：{', '.join(risk_factors)}。")
        
        if risk_score >= 60:
            parts.append("建议立即跟进处理。")
        elif risk_score >= 30:
            parts.append("建议及时关注跟进。")
        else:
            parts.append("风险可控，持续监控。")
        
        return "".join(parts)
    
    def _generate_behavior_recommendations(self, on_time_rate: float, 
                                         average_delay: float, dispute_rate: float) -> List[str]:
        """生成行为建议"""
        recommendations = []
        
        if on_time_rate < 0.7:
            recommendations.append("建议缩短信用账期")
            recommendations.append("增加催款频率")
        
        if average_delay > 15:
            recommendations.append("提前发送付款提醒")
            recommendations.append("考虑要求预付款")
        
        if dispute_rate > 0.1:
            recommendations.append("加强合同条款沟通")
            recommendations.append("完善对账流程")
        
        if on_time_rate >= 0.9:
            recommendations.append("可考虑延长信用账期")
            recommendations.append("优质客户，维护关系")
        
        return recommendations
    
    def _generate_risk_assessment(self, total_outstanding: Decimal, 
                                high_risk_count: int, overdue_count: int) -> str:
        """生成风险评估"""
        parts = []
        
        if total_outstanding >= self.risk_thresholds["amount_high"]:
            parts.append("高金额风险")
        elif total_outstanding >= self.risk_thresholds["amount_medium"]:
            parts.append("中等金额风险")
        else:
            parts.append("低金额风险")
        
        if high_risk_count > 0:
            parts.append(f"包含{high_risk_count}笔高风险订单")
        
        if overdue_count > 0:
            parts.append(f"{overdue_count}笔款项需要跟进")
        
        return "，".join(parts)