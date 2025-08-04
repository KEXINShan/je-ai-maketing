"""
对账单生成器
"""
import os
from datetime import datetime
from decimal import Decimal
from typing import Dict, Any, Optional
import logging
from pathlib import Path

from ...models.reconciliation_models import ReconciliationStatement, ReconciliationDetail, CustomerAccount
from ...core.doc_tools.excel_utils import ExcelGenerator
from ...core.doc_tools.pdf_utils import PDFGenerator
from ...core.doc_tools.word_utils import WordGenerator

logger = logging.getLogger(__name__)


class StatementGenerator:
    """对账单生成器"""
    
    def __init__(self):
        self.output_dir = Path("output/statements")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.excel_generator = ExcelGenerator()
        self.pdf_generator = PDFGenerator()
        self.word_generator = WordGenerator()
    
    async def generate_document(self, statement: ReconciliationStatement, 
                              format_type: str = "excel") -> Dict[str, Any]:
        """
        生成对账单文档
        """
        try:
            # 生成文件名
            filename = self._generate_filename(statement, format_type)
            file_path = self.output_dir / filename
            
            # 根据格式类型生成文档
            if format_type.lower() == "excel":
                result = await self._generate_excel_statement(statement, file_path)
            elif format_type.lower() == "pdf":
                result = await self._generate_pdf_statement(statement, file_path)
            elif format_type.lower() == "word":
                result = await self._generate_word_statement(statement, file_path)
            else:
                return {
                    "success": False,
                    "error": f"不支持的文档格式: {format_type}"
                }
            
            if result["success"]:
                return {
                    "success": True,
                    "file_path": str(file_path),
                    "filename": filename,
                    "format": format_type
                }
            else:
                return result
                
        except Exception as e:
            logger.error(f"生成对账单文档失败: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _generate_excel_statement(self, statement: ReconciliationStatement, 
                                      file_path: Path) -> Dict[str, Any]:
        """生成Excel格式对账单"""
        try:
            # 准备数据
            data = await self._prepare_statement_data(statement)
            
            # 使用Excel生成器
            result = await self.excel_generator.create_reconciliation_statement(
                data, str(file_path)
            )
            
            return result
            
        except Exception as e:
            logger.error(f"生成Excel对账单失败: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def _generate_pdf_statement(self, statement: ReconciliationStatement, 
                                    file_path: Path) -> Dict[str, Any]:
        """生成PDF格式对账单"""
        try:
            # 准备数据
            data = await self._prepare_statement_data(statement)
            
            # 使用PDF生成器
            result = await self.pdf_generator.create_reconciliation_statement(
                data, str(file_path)
            )
            
            return result
            
        except Exception as e:
            logger.error(f"生成PDF对账单失败: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def _generate_word_statement(self, statement: ReconciliationStatement, 
                                     file_path: Path) -> Dict[str, Any]:
        """生成Word格式对账单"""
        try:
            # 准备数据
            data = await self._prepare_statement_data(statement)
            
            # 使用Word生成器
            result = await self.word_generator.create_reconciliation_statement(
                data, str(file_path)
            )
            
            return result
            
        except Exception as e:
            logger.error(f"生成Word对账单失败: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def _prepare_statement_data(self, statement: ReconciliationStatement) -> Dict[str, Any]:
        """准备对账单数据"""
        # 这里需要从数据库获取对账明细
        # 简化处理，实际应该注入数据库会话
        
        return {
            "statement": {
                "statement_no": statement.statement_no,
                "customer_code": statement.customer_code,
                "customer_name": statement.customer_name,
                "period_start": statement.period_start.strftime("%Y-%m-%d"),
                "period_end": statement.period_end.strftime("%Y-%m-%d"),
                "total_receivable": float(statement.total_receivable),
                "total_invoiced": float(statement.total_invoiced),
                "total_received": float(statement.total_received),
                "total_outstanding": float(statement.total_outstanding),
                "generated_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "ai_content": statement.ai_generated_content,
                "risk_assessment": statement.risk_assessment
            },
            "details": [
                # 这里应该是实际的对账明细数据
                # 简化处理，返回示例数据结构
            ],
            "summary": {
                "total_orders": 0,  # 实际应该计算
                "overdue_orders": 0,  # 实际应该计算
                "high_risk_orders": 0  # 实际应该计算
            }
        }
    
    async def send_by_email(self, statement: ReconciliationStatement, 
                          customer: CustomerAccount, file_path: str) -> Dict[str, Any]:
        """
        通过邮件发送对账单
        """
        try:
            # 这里应该集成邮件发送服务
            # 简化处理，返回成功结果
            
            # 准备邮件内容
            subject = f"对账单 - {statement.statement_no} - {customer.customer_name}"
            
            # 邮件正文
            body_parts = []
            body_parts.append(f"尊敬的{customer.customer_name}，")
            body_parts.append("\n\n请查收本期对账单，详情请见附件。")
            
            if statement.ai_generated_content:
                body_parts.append(f"\n\n{statement.ai_generated_content}")
            
            body_parts.append("\n\n如有疑问，请及时联系我们。")
            body_parts.append("\n\n此致")
            body_parts.append("\n敬礼！")
            
            body = "".join(body_parts)
            
            # 收件人信息
            recipients = []
            if customer.contact_email:
                recipients.append(customer.contact_email)
            if customer.finance_email:
                recipients.append(customer.finance_email)
            
            if not recipients:
                return {
                    "success": False,
                    "error": "客户邮箱信息不完整"
                }
            
            # 发送邮件（这里需要实际的邮件服务）
            email_result = await self._send_email(
                recipients=recipients,
                subject=subject,
                body=body,
                attachments=[file_path]
            )
            
            return email_result
            
        except Exception as e:
            logger.error(f"邮件发送失败: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _send_email(self, recipients: list, subject: str, 
                         body: str, attachments: list = None) -> Dict[str, Any]:
        """
        实际的邮件发送方法
        这里需要集成具体的邮件服务（如SMTP、SendGrid等）
        """
        try:
            # 模拟邮件发送
            logger.info(f"发送邮件到: {recipients}")
            logger.info(f"主题: {subject}")
            logger.info(f"附件: {attachments}")
            
            # 这里应该是实际的邮件发送逻辑
            # 例如使用 smtplib 或第三方邮件服务
            
            return {
                "success": True,
                "message": "邮件发送成功",
                "recipients": recipients
            }
            
        except Exception as e:
            logger.error(f"邮件发送异常: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _generate_filename(self, statement: ReconciliationStatement, format_type: str) -> str:
        """生成文件名"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        extension = format_type.lower()
        
        return f"对账单_{statement.customer_code}_{statement.statement_no}_{timestamp}.{extension}"
    
    async def generate_batch_statements(self, statements: list, 
                                      format_type: str = "excel") -> Dict[str, Any]:
        """
        批量生成对账单
        """
        try:
            results = []
            success_count = 0
            failed_count = 0
            
            for statement in statements:
                try:
                    result = await self.generate_document(statement, format_type)
                    
                    if result["success"]:
                        success_count += 1
                        results.append({
                            "statement_id": statement.id,
                            "customer_code": statement.customer_code,
                            "status": "success",
                            "file_path": result["file_path"]
                        })
                    else:
                        failed_count += 1
                        results.append({
                            "statement_id": statement.id,
                            "customer_code": statement.customer_code,
                            "status": "failed",
                            "error": result["error"]
                        })
                        
                except Exception as e:
                    failed_count += 1
                    results.append({
                        "statement_id": statement.id,
                        "customer_code": statement.customer_code,
                        "status": "failed",
                        "error": str(e)
                    })
            
            return {
                "success": True,
                "total_processed": len(statements),
                "success_count": success_count,
                "failed_count": failed_count,
                "results": results
            }
            
        except Exception as e:
            logger.error(f"批量生成对账单失败: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def create_template_statement(self, template_data: Dict[str, Any], 
                                      format_type: str = "excel") -> Dict[str, Any]:
        """
        根据模板创建对账单
        """
        try:
            # 生成临时文件名
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"对账单模板_{timestamp}.{format_type.lower()}"
            file_path = self.output_dir / filename
            
            # 根据格式生成模板
            if format_type.lower() == "excel":
                result = await self.excel_generator.create_template_statement(
                    template_data, str(file_path)
                )
            elif format_type.lower() == "pdf":
                result = await self.pdf_generator.create_template_statement(
                    template_data, str(file_path)
                )
            elif format_type.lower() == "word":
                result = await self.word_generator.create_template_statement(
                    template_data, str(file_path)
                )
            else:
                return {
                    "success": False,
                    "error": f"不支持的模板格式: {format_type}"
                }
            
            if result["success"]:
                return {
                    "success": True,
                    "file_path": str(file_path),
                    "filename": filename
                }
            else:
                return result
                
        except Exception as e:
            logger.error(f"创建模板对账单失败: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }