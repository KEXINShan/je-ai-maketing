"""
智能对账模块 - 企业对账函服务
整合文档生成和邮件发送功能，提供完整的对账函处理流程
"""
import os
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime

# 导入文档工具模块的企业对账函生成器
from ..doc_tools.statement_letter_generator import StatementLetterGenerator, StatementLetterService
from .email_service import EmailService, EmailTemplateManager

logger = logging.getLogger(__name__)


class ReconciliationStatementService:
    """对账函服务 - 主要服务类"""
    
    def __init__(self, config=None):
        self.config = config or {}
        
        # 初始化各个服务组件
        self.doc_service = StatementLetterService(config)
        self.email_service = EmailService(config)
        self.template_manager = EmailTemplateManager()
        
        # 存储生成的文件信息
        self.generated_files = {}
    
    def create_statement_from_api(self, api_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        从信阳系统API数据创建企业对账函
        
        Args:
            api_data: 从信阳系统API获取的数据
            
        Returns:
            创建结果，包含Word和PDF文件路径
        """
        try:
            logger.info("开始从API数据创建企业对账函")
            
            # 使用文档工具模块生成对账函
            result = self.doc_service.create_statement_from_api_data(api_data)
            
            if result.get("success"):
                # 存储文件信息供后续使用
                customer_name = result.get("customer_name", "")
                self.generated_files[customer_name] = result
                
                logger.info(f"企业对账函创建成功: {customer_name}")
            else:
                logger.error(f"企业对账函创建失败: {result.get('error', '未知错误')}")
            
            return result
            
        except Exception as e:
            logger.error(f"从API创建对账函失败: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_statement_preview(self, customer_name: str = None, file_path: str = None) -> Dict[str, Any]:
        """
        获取对账函预览数据
        
        Args:
            customer_name: 客户名称（用于查找已生成的文件）
            file_path: 直接指定文件路径
            
        Returns:
            预览数据
        """
        try:
            # 确定要预览的文件路径
            target_file_path = file_path
            
            if not target_file_path and customer_name:
                # 从已生成的文件中查找
                file_info = self.generated_files.get(customer_name)
                if file_info and file_info.get("pdf_available"):
                    target_file_path = file_info.get("pdf_file_path")
                elif file_info:
                    target_file_path = file_info.get("file_path")
            
            if not target_file_path:
                return {
                    "success": False,
                    "error": "未找到要预览的文件"
                }
            
            # 获取预览数据
            preview_data = self.doc_service.get_preview_data(target_file_path)
            
            # 添加额外的预览信息
            if preview_data.get("success"):
                preview_data.update({
                    "can_send_email": True,
                    "file_ready_for_email": target_file_path.endswith('.pdf')
                })
            
            return preview_data
            
        except Exception as e:
            logger.error(f"获取预览数据失败: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def send_statement_email(self, 
                           customer_name: str,
                           recipient_email: str,
                           template_name: str = "default",
                           custom_subject: str = None,
                           custom_body: str = None) -> Dict[str, Any]:
        """
        发送企业对账函邮件
        
        Args:
            customer_name: 客户名称
            recipient_email: 收件人邮箱
            template_name: 邮件模板名称
            custom_subject: 自定义邮件主题
            custom_body: 自定义邮件正文
            
        Returns:
            发送结果
        """
        try:
            logger.info(f"开始发送对账函邮件: {customer_name} -> {recipient_email}")
            
            # 查找对应的PDF文件
            file_info = self.generated_files.get(customer_name)
            if not file_info:
                return {
                    "success": False,
                    "error": f"未找到客户 {customer_name} 的对账函文件"
                }
            
            # 优先使用PDF文件
            pdf_file_path = file_info.get("pdf_file_path")
            if not pdf_file_path or not os.path.exists(pdf_file_path):
                return {
                    "success": False,
                    "error": "PDF文件不存在，请先生成PDF文件"
                }
            
            # 准备邮件内容
            if custom_subject and custom_body:
                subject = custom_subject
                body = custom_body
            else:
                # 使用模板
                template_data = self.template_manager.format_template(
                    template_name, customer_name
                )
                subject = custom_subject or template_data["subject"]
                body = custom_body or template_data["body"]
            
            # 发送邮件
            send_result = self.email_service.send_statement_letter(
                recipient_email=recipient_email,
                customer_name=customer_name,
                pdf_file_path=pdf_file_path,
                subject=subject,
                body=body
            )
            
            # 记录发送结果
            if send_result.get("success"):
                # 更新文件信息，记录发送状态
                file_info["email_sent"] = True
                file_info["email_sent_to"] = recipient_email
                file_info["email_sent_at"] = datetime.now().isoformat()
                
                logger.info(f"对账函邮件发送成功: {customer_name}")
            else:
                logger.error(f"对账函邮件发送失败: {send_result.get('error', '未知错误')}")
            
            return send_result
            
        except Exception as e:
            logger.error(f"发送对账函邮件失败: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_customer_list(self) -> List[Dict[str, Any]]:
        """获取已生成对账函的客户列表"""
        customer_list = []
        
        for customer_name, file_info in self.generated_files.items():
            customer_data = {
                "customer_name": customer_name,
                "generated_at": file_info.get("generated_at", ""),
                "has_pdf": file_info.get("pdf_available", False),
                "email_sent": file_info.get("email_sent", False),
                "email_sent_to": file_info.get("email_sent_to", ""),
                "email_sent_at": file_info.get("email_sent_at", ""),
                "file_path": file_info.get("file_path", ""),
                "pdf_file_path": file_info.get("pdf_file_path", "")
            }
            customer_list.append(customer_data)
        
        # 按生成时间排序
        customer_list.sort(key=lambda x: x["generated_at"], reverse=True)
        
        return customer_list
    
    def validate_system_config(self) -> Dict[str, Any]:
        """验证系统配置"""
        validation_results = {
            "overall_valid": True,
            "issues": []
        }
        
        # 验证邮件配置
        email_validation = self.email_service.validate_email_config()
        if not email_validation.get("valid"):
            validation_results["overall_valid"] = False
            validation_results["issues"].append({
                "component": "email_service",
                "issue": email_validation.get("message", "邮件配置无效")
            })
        
        # 验证文档生成依赖
        try:
            from docx import Document
        except ImportError:
            validation_results["overall_valid"] = False
            validation_results["issues"].append({
                "component": "document_generator",
                "issue": "python-docx库未安装，无法生成Word文档"
            })
        
        # 验证PDF转换能力
        pdf_conversion_available = False
        try:
            from docx2pdf import convert
            pdf_conversion_available = True
        except ImportError:
            try:
                import win32com.client
                pdf_conversion_available = True
            except ImportError:
                pass
        
        if not pdf_conversion_available:
            validation_results["issues"].append({
                "component": "pdf_converter",
                "issue": "PDF转换功能不可用，请安装docx2pdf或确保Windows环境下有Microsoft Word"
            })
        
        return validation_results
    
    def test_email_connection(self) -> Dict[str, Any]:
        """测试邮件连接"""
        return self.email_service.test_email_connection()
    
    def cleanup_old_files(self, days_old: int = 30) -> Dict[str, Any]:
        """清理旧文件"""
        try:
            from datetime import timedelta
            
            cutoff_date = datetime.now() - timedelta(days=days_old)
            cleaned_files = []
            
            for customer_name, file_info in list(self.generated_files.items()):
                generated_at = datetime.fromisoformat(file_info.get("generated_at", ""))
                
                if generated_at < cutoff_date:
                    # 删除文件
                    for file_path in [file_info.get("file_path"), file_info.get("pdf_file_path")]:
                        if file_path and os.path.exists(file_path):
                            os.remove(file_path)
                            cleaned_files.append(file_path)
                    
                    # 从记录中移除
                    del self.generated_files[customer_name]
            
            return {
                "success": True,
                "cleaned_files": cleaned_files,
                "message": f"清理了 {len(cleaned_files)} 个文件"
            }
            
        except Exception as e:
            logger.error(f"清理文件失败: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }