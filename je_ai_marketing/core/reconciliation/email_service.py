"""
智能对账模块 - 邮件发送服务
负责发送企业对账函PDF文件到客户邮箱
"""
import os
import smtplib
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from typing import Dict, List, Optional, Any
from datetime import datetime

logger = logging.getLogger(__name__)


class EmailService:
    """邮件发送服务"""
    
    def __init__(self, config=None):
        self.config = config or {}
        self.smtp_config = self.config.get('email', {})
        
    def send_statement_letter(self, 
                            recipient_email: str,
                            customer_name: str,
                            pdf_file_path: str,
                            subject: str = None,
                            body: str = None) -> Dict[str, Any]:
        """
        发送企业对账函PDF到客户邮箱
        
        Args:
            recipient_email: 收件人邮箱
            customer_name: 客户名称
            pdf_file_path: PDF文件路径
            subject: 邮件主题（可选）
            body: 邮件正文（可选）
            
        Returns:
            发送结果
        """
        try:
            # 验证文件是否存在
            if not os.path.exists(pdf_file_path):
                return {
                    "success": False,
                    "error": "PDF文件不存在"
                }
            
            # 创建邮件对象
            msg = MIMEMultipart()
            
            # 设置邮件头信息
            msg['From'] = self.smtp_config.get('username', '')
            msg['To'] = recipient_email
            msg['Subject'] = subject or f"企业对账函 - {customer_name}"
            
            # 设置邮件正文
            email_body = body or self._get_default_email_body(customer_name)
            msg.attach(MIMEText(email_body, 'html', 'utf-8'))
            
            # 添加PDF附件
            attachment_result = self._add_pdf_attachment(msg, pdf_file_path, customer_name)
            if not attachment_result["success"]:
                return attachment_result
            
            # 发送邮件
            send_result = self._send_email(msg)
            
            if send_result["success"]:
                # 记录发送日志
                self._log_email_sent(recipient_email, customer_name, pdf_file_path)
            
            return send_result
            
        except Exception as e:
            logger.error(f"发送邮件失败: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _add_pdf_attachment(self, msg: MIMEMultipart, pdf_file_path: str, customer_name: str) -> Dict[str, Any]:
        """添加PDF附件"""
        try:
            with open(pdf_file_path, "rb") as attachment:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(attachment.read())
            
            # 编码附件
            encoders.encode_base64(part)
            
            # 设置附件头信息
            filename = f"企业对账函_{customer_name}_{datetime.now().strftime('%Y%m%d')}.pdf"
            part.add_header(
                'Content-Disposition',
                f'attachment; filename= {filename}'
            )
            
            # 添加到邮件
            msg.attach(part)
            
            return {"success": True}
            
        except Exception as e:
            logger.error(f"添加PDF附件失败: {str(e)}")
            return {
                "success": False,
                "error": f"添加PDF附件失败: {str(e)}"
            }
    
    def _send_email(self, msg: MIMEMultipart) -> Dict[str, Any]:
        """发送邮件"""
        try:
            # 获取SMTP配置
            smtp_server = self.smtp_config.get('smtp_server', '')
            smtp_port = self.smtp_config.get('smtp_port', 587)
            username = self.smtp_config.get('username', '')
            password = self.smtp_config.get('password', '')
            use_tls = self.smtp_config.get('use_tls', True)
            
            if not all([smtp_server, username, password]):
                return {
                    "success": False,
                    "error": "邮件配置不完整，请检查SMTP设置"
                }
            
            # 连接SMTP服务器
            server = smtplib.SMTP(smtp_server, smtp_port)
            
            if use_tls:
                server.starttls()
            
            # 登录
            server.login(username, password)
            
            # 发送邮件
            text = msg.as_string()
            server.sendmail(username, msg['To'], text)
            server.quit()
            
            logger.info(f"邮件发送成功: {msg['To']}")
            return {
                "success": True,
                "message": "邮件发送成功",
                "sent_to": msg['To'],
                "sent_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"SMTP发送失败: {str(e)}")
            return {
                "success": False,
                "error": f"邮件发送失败: {str(e)}"
            }
    
    def _get_default_email_body(self, customer_name: str) -> str:
        """获取默认邮件正文"""
        return f"""
        <html>
        <body>
            <p>尊敬的{customer_name}：</p>
            
            <p>您好！</p>
            
            <p>请查收附件中的企业对账函，请核对相关账务信息。如有疑问，请及时与我们联系。</p>
            
            <p>感谢您的配合！</p>
            
            <br>
            <p>此致</p>
            <p>敬礼！</p>
            
            <br>
            <p>宁波捷创技术股份有限公司</p>
            <p>{datetime.now().strftime('%Y年%m月%d日')}</p>
        </body>
        </html>
        """
    
    def _log_email_sent(self, recipient_email: str, customer_name: str, pdf_file_path: str):
        """记录邮件发送日志"""
        log_info = {
            "action": "email_sent",
            "recipient": recipient_email,
            "customer_name": customer_name,
            "file_path": pdf_file_path,
            "sent_at": datetime.now().isoformat()
        }
        logger.info(f"邮件发送记录: {log_info}")
    
    def validate_email_config(self) -> Dict[str, Any]:
        """验证邮件配置"""
        required_fields = ['smtp_server', 'smtp_port', 'username', 'password']
        missing_fields = []
        
        for field in required_fields:
            if not self.smtp_config.get(field):
                missing_fields.append(field)
        
        if missing_fields:
            return {
                "valid": False,
                "missing_fields": missing_fields,
                "message": f"缺少邮件配置: {', '.join(missing_fields)}"
            }
        
        return {
            "valid": True,
            "message": "邮件配置验证通过"
        }
    
    def test_email_connection(self) -> Dict[str, Any]:
        """测试邮件连接"""
        try:
            smtp_server = self.smtp_config.get('smtp_server', '')
            smtp_port = self.smtp_config.get('smtp_port', 587)
            username = self.smtp_config.get('username', '')
            password = self.smtp_config.get('password', '')
            use_tls = self.smtp_config.get('use_tls', True)
            
            # 连接测试
            server = smtplib.SMTP(smtp_server, smtp_port)
            
            if use_tls:
                server.starttls()
            
            server.login(username, password)
            server.quit()
            
            return {
                "success": True,
                "message": "邮件服务器连接测试成功"
            }
            
        except Exception as e:
            logger.error(f"邮件连接测试失败: {str(e)}")
            return {
                "success": False,
                "error": f"邮件连接测试失败: {str(e)}"
            }


class EmailTemplateManager:
    """邮件模板管理器"""
    
    def __init__(self):
        self.templates = {
            "default": {
                "subject": "企业对账函 - {customer_name}",
                "body": """
                <html>
                <body>
                    <p>尊敬的{customer_name}：</p>
                    
                    <p>您好！</p>
                    
                    <p>请查收附件中的企业对账函，请核对相关账务信息。如有疑问，请及时与我们联系。</p>
                    
                    <p>感谢您的配合！</p>
                    
                    <br>
                    <p>此致</p>
                    <p>敬礼！</p>
                    
                    <br>
                    <p>宁波捷创技术股份有限公司</p>
                    <p>{current_date}</p>
                </body>
                </html>
                """
            },
            "urgent": {
                "subject": "【紧急】企业对账函 - {customer_name}",
                "body": """
                <html>
                <body>
                    <p>尊敬的{customer_name}：</p>
                    
                    <p>您好！</p>
                    
                    <p><strong>请您尽快查收附件中的企业对账函</strong>，并核对相关账务信息。</p>
                    
                    <p>如有疑问，请及时与我们联系。</p>
                    
                    <p>感谢您的配合！</p>
                    
                    <br>
                    <p>此致</p>
                    <p>敬礼！</p>
                    
                    <br>
                    <p>宁波捷创技术股份有限公司</p>
                    <p>{current_date}</p>
                </body>
                </html>
                """
            }
        }
    
    def get_template(self, template_name: str = "default") -> Dict[str, str]:
        """获取邮件模板"""
        return self.templates.get(template_name, self.templates["default"])
    
    def format_template(self, template_name: str, customer_name: str, **kwargs) -> Dict[str, str]:
        """格式化邮件模板"""
        template = self.get_template(template_name)
        
        format_data = {
            "customer_name": customer_name,
            "current_date": datetime.now().strftime('%Y年%m月%d日'),
            **kwargs
        }
        
        return {
            "subject": template["subject"].format(**format_data),
            "body": template["body"].format(**format_data)
        }