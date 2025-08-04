"""
企业对账函文档生成器
属于文档处理工具模块，提供企业对账函的Word和PDF生成功能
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

try:
    from docx2pdf import convert
    DOCX2PDF_AVAILABLE = True
except ImportError:
    DOCX2PDF_AVAILABLE = False

try:
    import win32com.client
    WIN32_AVAILABLE = True
except ImportError:
    WIN32_AVAILABLE = False

logger = logging.getLogger(__name__)


class StatementLetterGenerator:
    """企业对账函生成器"""
    
    def __init__(self, config=None):
        self.config = config or {}
        self.template_path = self._get_template_path()
        self.output_dir = self._get_output_dir()
        
    def _get_template_path(self) -> str:
        """获取模板文件路径"""
        # 模板文件在项目根目录
        current_dir = Path(__file__).parent.parent.parent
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
        生成企业对账函Word文档
        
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
                "total_amount": sum(item.get('amount', 0) for item in reconciliation_data),
                "file_type": "docx"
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
    
    def convert_to_pdf(self, word_file_path: str) -> Dict[str, Any]:
        """
        将Word文档转换为PDF
        
        Args:
            word_file_path: Word文件路径
            
        Returns:
            转换结果
        """
        try:
            if not os.path.exists(word_file_path):
                return {"success": False, "error": "Word文件不存在"}
            
            # 生成PDF文件路径
            pdf_file_path = word_file_path.replace('.docx', '.pdf')
            
            # 尝试使用不同的转换方法
            conversion_success = False
            
            # 方法1: 使用docx2pdf (如果可用)
            if DOCX2PDF_AVAILABLE and not conversion_success:
                try:
                    convert(word_file_path, pdf_file_path)
                    conversion_success = True
                    logger.info("使用docx2pdf转换成功")
                except Exception as e:
                    logger.warning(f"docx2pdf转换失败: {str(e)}")
            
            # 方法2: 使用win32com.client (Windows环境)
            if WIN32_AVAILABLE and not conversion_success:
                try:
                    word = win32com.client.Dispatch("Word.Application")
                    word.Visible = False
                    doc = word.Documents.Open(word_file_path)
                    doc.SaveAs(pdf_file_path, FileFormat=17)  # 17 = PDF格式
                    doc.Close()
                    word.Quit()
                    conversion_success = True
                    logger.info("使用win32com转换成功")
                except Exception as e:
                    logger.warning(f"win32com转换失败: {str(e)}")
            
            if conversion_success:
                return {
                    "success": True,
                    "pdf_file_path": pdf_file_path,
                    "word_file_path": word_file_path,
                    "message": "PDF转换成功"
                }
            else:
                return {
                    "success": False,
                    "error": "PDF转换失败，请检查是否安装了docx2pdf或Microsoft Word",
                    "word_file_path": word_file_path
                }
                
        except Exception as e:
            logger.error(f"PDF转换失败: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "word_file_path": word_file_path
            }
    
    def generate_statement_letter_with_pdf(self, customer_data: Dict[str, Any], 
                                         reconciliation_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        生成企业对账函并转换为PDF
        
        Args:
            customer_data: 客户信息
            reconciliation_data: 对账数据列表
            
        Returns:
            生成结果，包含Word和PDF文件路径
        """
        # 先生成Word文档
        word_result = self.generate_statement_letter(customer_data, reconciliation_data)
        
        if not word_result.get("success"):
            return word_result
        
        # 转换为PDF
        pdf_result = self.convert_to_pdf(word_result["file_path"])
        
        # 合并结果
        result = word_result.copy()
        if pdf_result.get("success"):
            result.update({
                "pdf_file_path": pdf_result["pdf_file_path"],
                "pdf_available": True,
                "file_type": "both"
            })
        else:
            result.update({
                "pdf_available": False,
                "pdf_error": pdf_result.get("error", "PDF转换失败")
            })
        
        return result
    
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
            
            file_info = {
                "success": True,
                "file_path": file_path,
                "file_size": os.path.getsize(file_path),
                "file_type": "pdf" if file_path.endswith('.pdf') else "docx",
                "created_time": datetime.fromtimestamp(os.path.getctime(file_path)).isoformat(),
                "modified_time": datetime.fromtimestamp(os.path.getmtime(file_path)).isoformat()
            }
            
            if not DOCX_AVAILABLE:
                file_info["message"] = "文档已生成，请手动打开预览"
                return file_info
            
            # 如果是Word文档，读取内容进行预览
            if file_path.endswith('.docx'):
                doc = Document(file_path)
                
                preview_content = {
                    "paragraphs": [],
                    "tables": []
                }
                
                # 提取段落内容
                for paragraph in doc.paragraphs:
                    if paragraph.text.strip():
                        preview_content["paragraphs"].append(paragraph.text.strip())
                
                # 提取表格内容
                for table in doc.tables:
                    table_data = []
                    for row in table.rows:
                        row_data = []
                        for cell in row.cells:
                            row_data.append(cell.text.strip())
                        table_data.append(row_data)
                    preview_content["tables"].append(table_data)
                
                file_info["content"] = preview_content
            
            return file_info
            
        except Exception as e:
            logger.error(f"预览文档失败: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }


class StatementLetterService:
    """企业对账函服务类"""
    
    def __init__(self, config=None):
        self.generator = StatementLetterGenerator(config)
        self.config = config or {}
    
    def create_statement_from_api_data(self, api_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        根据信阳系统API数据创建企业对账函
        
        Args:
            api_data: 从信阳系统API获取的数据
            
        Returns:
            生成结果
        """
        try:
            # 解析API数据
            customer_data = self._parse_customer_data(api_data)
            reconciliation_data = self._parse_reconciliation_data(api_data)
            
            # 生成对账函（包含PDF）
            result = self.generator.generate_statement_letter_with_pdf(
                customer_data, reconciliation_data
            )
            
            return result
            
        except Exception as e:
            logger.error(f"从API数据创建对账函失败: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _parse_customer_data(self, api_data: Dict[str, Any]) -> Dict[str, Any]:
        """解析客户数据"""
        return {
            "customer_name": api_data.get("customer_name", ""),
            "customer_code": api_data.get("customer_code", ""),
            "contact_person": api_data.get("contact_person", ""),
            "email": api_data.get("email", ""),
            "phone": api_data.get("phone", "")
        }
    
    def _parse_reconciliation_data(self, api_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """解析对账数据"""
        reconciliation_items = api_data.get("reconciliation_items", [])
        
        parsed_data = []
        for item in reconciliation_items:
            parsed_data.append({
                "order_no": item.get("order_no", ""),
                "order_date": item.get("order_date", ""),
                "receivable_amount": float(item.get("receivable_amount", 0)),
                "received_amount": float(item.get("received_amount", 0)),
                "outstanding_amount": float(item.get("outstanding_amount", 0)),
                "description": item.get("description", "")
            })
        
        return parsed_data
    
    def get_preview_data(self, file_path: str) -> Dict[str, Any]:
        """获取预览数据"""
        return self.generator.preview_statement_letter(file_path)