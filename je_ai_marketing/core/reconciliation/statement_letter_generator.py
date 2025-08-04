"""
企业对账函生成器
简化版本，专注于生成和发送企业对账函
"""
import os
import shutil
import logging
from datetime import datetime, date
from decimal import Decimal
from typing import Dict, List, Optional, Any
from pathlib import Path

try:
    from docx import Document
    from docx.shared import Inches, Pt
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False

import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders

logger = logging.getLogger(__name__)


class StatementLetterGenerator:
    """企业对账函生成器"""
    
    def __init__(self, config=None):
        self.config = config or {}
        self.template_path = self._get_template_path()
        self.output_dir = self._get_output_dir()
        
    def _get_template_path(self) -> str:
        """获取模板文件路径"""
        current_dir = Path(__file__).parent.parent
        template_path = current_dir / "企业对账函.docx"
        return str(template_path)
    
    def _get_output_dir(self) -> str:
        """获取输出目录"""
        output_dir = Path(__file__).parent / "output" / "statements"
        output_dir.mkdir(parents=True, exist_ok=True)
        return str(output_dir)
    
    def generate_statement_letter(self, customer_data: Dict[str, Any], 
                                reconciliation_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        生成企业对账函
        
        Args:
            customer_data: 客户信息
            reconciliation_data: 对账数据列表
            
        Returns:
            生成结果，包含文件路径等信息
        """
        try:
            if not DOCX_AVAILABLE:
                raise ImportError("python-docx 库未安装，无法生成Word文档")
            
            # 复制模板文件
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            customer_name = customer_data.get('customer_name', '客户')
            output_filename = f"企业对账函_{customer_name}_{timestamp}.docx"
            output_path = os.path.join(self.output_dir, output_filename)
            
            # 复制模板
            shutil.copy2(self.template_path, output_path)
            
            # 打开文档并填充数据
            doc = Document(output_path)
            
            # 填充客户名称（致：后面的内容）
            self._fill_customer_name(doc, customer_data)
            
            # 填充对账表格
            self._fill_reconciliation_table(doc, reconciliation_data)
            
            # 保存文档
            doc.save(output_path)
            
            result = {
                "success": True,
                "file_path": output_path,
                "filename": output_filename,
                "customer_name": customer_name,
                "generated_at": datetime.now().isoformat(),
                "total_amount": sum(item.get('amount', 0) for item in reconciliation_data)
            }
            
            logger.info(f"企业对账函生成成功: {output_filename}")
            return result
            
        except Exception as e:
            logger.error(f"生成企业对账函失败: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "customer_name": customer_data.get('customer_name', '未知客户')
            }
    
    def _fill_customer_name(self, doc: Document, customer_data: Dict[str, Any]):
        """填充客户名称"""
        customer_name = customer_data.get('customer_name', '客户名称')
        
        # 查找并替换"致：XXXXXXXXXXX"
        for paragraph in doc.paragraphs:
            if "致：" in paragraph.text and "XXXXXXXXXXX" in paragraph.text:
                paragraph.text = paragraph.text.replace("XXXXXXXXXXX", customer_name)
                # 设置字体
                for run in paragraph.runs:
                    run.font.name = 'SimSun'
                    run.font.size = Pt(12)
                break
    
    def _fill_reconciliation_table(self, doc: Document, reconciliation_data: List[Dict[str, Any]]):
        """填充对账表格"""
        if not reconciliation_data:
            return
        
        # 查找表格（通常是文档中的第一个表格）
        if not doc.tables:
            logger.warning("文档中未找到表格")
            return
        
        table = doc.tables[0]  # 假设是第一个表格
        
        # 计算汇总数据
        total_receivable = sum(Decimal(str(item.get('receivable_amount', 0))) for item in reconciliation_data)
        total_received = sum(Decimal(str(item.get('received_amount', 0))) for item in reconciliation_data)
        total_outstanding = total_receivable - total_received
        
        # 填充表格数据
        try:
            # 假设表格结构：款项内容 | 贵公司欠本公司 | 本公司欠贵公司 | 备注
            if len(table.rows) >= 2 and len(table.rows[1].cells) >= 4:
                row = table.rows[1]  # 第二行（第一行是表头）
                
                # 款项内容
                row.cells[0].text = "账款"
                
                # 贵公司欠本公司
                row.cells[1].text = f"{total_outstanding:,.2f}"
                
                # 本公司欠贵公司  
                row.cells[2].text = "0"
                
                # 备注
                row.cells[3].text = ""
                
                # 设置表格字体
                for cell in row.cells:
                    for paragraph in cell.paragraphs:
                        for run in paragraph.runs:
                            run.font.name = 'SimSun'
                            run.font.size = Pt(10)
                        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
                        
        except Exception as e:
            logger.error(f"填充表格数据失败: {str(e)}")
    
    def preview_statement_letter(self, file_path: str) -> Dict[str, Any]:
        """
        预览对账函内容
        
        Args:
            file_path: 文件路径
            
        Returns:
            预览信息
        """
        try:
            if not os.path.exists(file_path):
                return {"success": False, "error": "文件不存在"}
            
            if not DOCX_AVAILABLE:
                return {
                    "success": True,
                    "preview_type": "file_info",
                    "file_path": file_path,
                    "file_size": os.path.getsize(file_path),
                    "message": "文档已生成，请手动打开预览"
                }
            
            # 读取文档内容进行预览
            doc = Document(file_path)
            
            preview_content = {
                "paragraphs": [],
                "tables": []
            }
            
            # 提取段落内容
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    preview_content["paragraphs"].append(paragraph.text)
            
            # 提取表格内容
            for table in doc.tables:
                table_data = []
                for row in table.rows:
                    row_data = [cell.text for cell in row.cells]
                    table_data.append(row_data)
                preview_content["tables"].append(table_data)
            
            return {
                "success": True,
                "preview_type": "content",
                "file_path": file_path,
                "content": preview_content,
                "file_size": os.path.getsize(file_path)
            }
            
        except Exception as e:
            logger.error(f"预览对账函失败: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def send_statement_letter(self, file_path: str, recipient_email: str, 
                            customer_name: str, email_config: Dict[str, Any]) -> Dict[str, Any]:
        """
        发送企业对账函
        
        Args:
            file_path: 文件路径
            recipient_email: 收件人邮箱
            customer_name: 客户名称
            email_config: 邮件配置
            
        Returns:
            发送结果
        """
        try:
            if not os.path.exists(file_path):
                return {"success": False, "error": "文件不存在"}
            
            # 创建邮件
            msg = MIMEMultipart()
            msg['From'] = email_config['sender_email']
            msg['To'] = recipient_email
            msg['Subject'] = f"企业对账函 - {customer_name}"
            
            # 邮件正文
            body = f"""
尊敬的{customer_name}：

您好！

请查收附件中的企业对账函，请核对相关账务信息。

如有疑问，请及时与我们联系。

谢谢合作！

{email_config.get('company_name', '宁波捷创技术股份有限公司')}
{datetime.now().strftime('%Y年%m月%d日')}
            """
            
            msg.attach(MIMEText(body, 'plain', 'utf-8'))
            
            # 添加附件
            filename = os.path.basename(file_path)
            with open(file_path, "rb") as attachment:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(attachment.read())
                encoders.encode_base64(part)
                part.add_header(
                    'Content-Disposition',
                    f'attachment; filename= {filename}'
                )
                msg.attach(part)
            
            # 发送邮件
            server = smtplib.SMTP(email_config['smtp_server'], email_config['smtp_port'])
            if email_config.get('use_tls', True):
                server.starttls()
            
            server.login(email_config['sender_email'], email_config['sender_password'])
            server.send_message(msg)
            server.quit()
            
            result = {
                "success": True,
                "recipient": recipient_email,
                "customer_name": customer_name,
                "sent_at": datetime.now().isoformat(),
                "file_name": filename
            }
            
            logger.info(f"企业对账函发送成功: {recipient_email}")
            return result
            
        except Exception as e:
            logger.error(f"发送企业对账函失败: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def get_customer_reconciliation_data(self, customer_code: str, 
                                       period_start: str, period_end: str) -> Dict[str, Any]:
        """
        从API获取客户对账数据
        
        Args:
            customer_code: 客户编码
            period_start: 开始日期
            period_end: 结束日期
            
        Returns:
            客户对账数据
        """
        try:
            # 这里应该调用实际的API获取数据
            # 现在返回模拟数据
            mock_data = {
                "customer_info": {
                    "customer_code": customer_code,
                    "customer_name": "测试客户有限公司",
                    "contact_email": "customer@example.com",
                    "contact_person": "张经理",
                    "contact_phone": "13800138000"
                },
                "reconciliation_data": [
                    {
                        "order_no": "ORD20240101001",
                        "product_name": "产品A",
                        "order_date": "2024-01-15",
                        "receivable_amount": 50000.00,
                        "received_amount": 30000.00,
                        "outstanding_amount": 20000.00,
                        "due_date": "2024-02-15",
                        "overdue_days": 10
                    },
                    {
                        "order_no": "ORD20240102001", 
                        "product_name": "产品B",
                        "order_date": "2024-01-20",
                        "receivable_amount": 30000.00,
                        "received_amount": 0.00,
                        "outstanding_amount": 30000.00,
                        "due_date": "2024-02-20",
                        "overdue_days": 5
                    }
                ],
                "summary": {
                    "total_receivable": 80000.00,
                    "total_received": 30000.00,
                    "total_outstanding": 50000.00,
                    "period_start": period_start,
                    "period_end": period_end
                }
            }
            
            return {"success": True, "data": mock_data}
            
        except Exception as e:
            logger.error(f"获取客户对账数据失败: {str(e)}")
            return {"success": False, "error": str(e)}


class StatementLetterService:
    """企业对账函服务"""
    
    def __init__(self, config=None):
        self.generator = StatementLetterGenerator(config)
        self.config = config or {}
    
    def create_and_preview_statement(self, customer_code: str, 
                                   period_start: str, period_end: str) -> Dict[str, Any]:
        """
        创建并预览对账函
        
        Args:
            customer_code: 客户编码
            period_start: 开始日期
            period_end: 结束日期
            
        Returns:
            创建和预览结果
        """
        try:
            # 获取客户数据
            data_result = self.generator.get_customer_reconciliation_data(
                customer_code, period_start, period_end
            )
            
            if not data_result["success"]:
                return data_result
            
            customer_data = data_result["data"]["customer_info"]
            reconciliation_data = data_result["data"]["reconciliation_data"]
            
            # 生成对账函
            generate_result = self.generator.generate_statement_letter(
                customer_data, reconciliation_data
            )
            
            if not generate_result["success"]:
                return generate_result
            
            # 预览对账函
            preview_result = self.generator.preview_statement_letter(
                generate_result["file_path"]
            )
            
            return {
                "success": True,
                "generate_result": generate_result,
                "preview_result": preview_result,
                "customer_data": customer_data,
                "summary": data_result["data"]["summary"]
            }
            
        except Exception as e:
            logger.error(f"创建和预览对账函失败: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def send_statement_letter(self, file_path: str, customer_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        发送对账函
        
        Args:
            file_path: 文件路径
            customer_data: 客户数据
            
        Returns:
            发送结果
        """
        try:
            email_config = self.config.get('email', {
                'smtp_server': 'smtp.example.com',
                'smtp_port': 587,
                'sender_email': 'finance@company.com',
                'sender_password': 'password',
                'use_tls': True,
                'company_name': '宁波捷创技术股份有限公司'
            })
            
            recipient_email = customer_data.get('contact_email')
            if not recipient_email:
                return {"success": False, "error": "客户邮箱地址不存在"}
            
            customer_name = customer_data.get('customer_name', '客户')
            
            return self.generator.send_statement_letter(
                file_path, recipient_email, customer_name, email_config
            )
            
        except Exception as e:
            logger.error(f"发送对账函失败: {str(e)}")
            return {"success": False, "error": str(e)}