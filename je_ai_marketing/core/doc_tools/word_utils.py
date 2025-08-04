"""
Word文档处理工具
"""
import os
from datetime import datetime
from decimal import Decimal
from typing import Dict, Any, List, Optional
import logging
from pathlib import Path

try:
    from docx import Document
    from docx.shared import Inches, Pt
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.oxml.shared import OxmlElement, qn
    PYTHON_DOCX_AVAILABLE = True
except ImportError:
    PYTHON_DOCX_AVAILABLE = False

logger = logging.getLogger(__name__)


class WordGenerator:
    """Word文档生成器"""
    
    def __init__(self):
        if not PYTHON_DOCX_AVAILABLE:
            logger.warning("python-docx未安装，Word功能将不可用")
    
    async def create_reconciliation_statement(self, data: Dict[str, Any], 
                                            file_path: str) -> Dict[str, Any]:
        """
        创建对账单Word文档
        """
        if not PYTHON_DOCX_AVAILABLE:
            return {
                "success": False,
                "error": "python-docx未安装，无法生成Word文档"
            }
        
        try:
            # 创建Word文档
            doc = Document()
            
            # 设置文档样式
            self._set_document_style(doc)
            
            # 添加标题
            await self._add_word_header(doc, data)
            
            # 添加基本信息
            await self._add_word_basic_info(doc, data)
            
            # 添加汇总信息
            await self._add_word_summary(doc, data)
            
            # 添加明细表格
            await self._add_word_details(doc, data)
            
            # 添加AI分析
            await self._add_word_ai_analysis(doc, data)
            
            # 保存文档
            doc.save(file_path)
            
            return {
                "success": True,
                "message": "Word对账单生成成功",
                "file_path": file_path
            }
            
        except Exception as e:
            logger.error(f"生成Word对账单失败: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _set_document_style(self, doc):
        """设置文档样式"""
        # 设置默认字体
        style = doc.styles['Normal']
        font = style.font
        font.name = '宋体'
        font.size = Pt(10.5)
    
    async def _add_word_header(self, doc, data: Dict[str, Any]):
        """添加Word标题"""
        # 主标题
        title = doc.add_heading('客户对账单', level=1)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # 设置标题字体
        title_run = title.runs[0]
        title_run.font.name = '黑体'
        title_run.font.size = Pt(16)
        
        # 添加空行
        doc.add_paragraph()
    
    async def _add_word_basic_info(self, doc, data: Dict[str, Any]):
        """添加基本信息"""
        statement = data.get("statement", {})
        
        # 基本信息表格
        info_table = doc.add_table(rows=5, cols=2)
        info_table.style = 'Table Grid'
        
        # 填充基本信息
        info_data = [
            ("对账单号:", statement.get("statement_no", "")),
            ("客户编码:", statement.get("customer_code", "")),
            ("客户名称:", statement.get("customer_name", "")),
            ("对账期间:", f"{statement.get('period_start', '')} 至 {statement.get('period_end', '')}"),
            ("生成日期:", statement.get("generated_date", ""))
        ]
        
        for i, (label, value) in enumerate(info_data):
            row = info_table.rows[i]
            row.cells[0].text = label
            row.cells[1].text = str(value)
            
            # 设置第一列样式（标签列）
            label_cell = row.cells[0]
            label_paragraph = label_cell.paragraphs[0]
            label_paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            label_run = label_paragraph.runs[0]
            label_run.font.bold = True
            
            # 设置列宽
            row.cells[0].width = Inches(1.5)
            row.cells[1].width = Inches(4)
        
        # 添加空行
        doc.add_paragraph()
    
    async def _add_word_summary(self, doc, data: Dict[str, Any]):
        """添加汇总信息"""
        statement = data.get("statement", {})
        
        # 汇总标题
        summary_heading = doc.add_heading('金额汇总', level=2)
        summary_heading.runs[0].font.name = '黑体'
        summary_heading.runs[0].font.size = Pt(14)
        
        # 汇总表格
        summary_table = doc.add_table(rows=5, cols=2)
        summary_table.style = 'Table Grid'
        summary_table.alignment = WD_TABLE_ALIGNMENT.CENTER
        
        # 填充汇总数据
        summary_data = [
            ("项目", "金额(元)"),
            ("应收总额", f"{float(statement.get('total_receivable', 0)):,.2f}"),
            ("已开票金额", f"{float(statement.get('total_invoiced', 0)):,.2f}"),
            ("已收款金额", f"{float(statement.get('total_received', 0)):,.2f}"),
            ("未收款金额", f"{float(statement.get('total_outstanding', 0)):,.2f}")
        ]
        
        for i, (label, amount) in enumerate(summary_data):
            row = summary_table.rows[i]
            row.cells[0].text = label
            row.cells[1].text = str(amount)
            
            # 设置表头样式
            if i == 0:
                for cell in row.cells:
                    cell_paragraph = cell.paragraphs[0]
                    cell_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    cell_run = cell_paragraph.runs[0]
                    cell_run.font.bold = True
                    # 设置表头背景色
                    self._set_cell_background(cell, "D9D9D9")
            else:
                # 数据行样式
                row.cells[0].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
                row.cells[1].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT
            
            # 设置列宽
            row.cells[0].width = Inches(2)
            row.cells[1].width = Inches(2)
        
        # 添加空行
        doc.add_paragraph()
    
    async def _add_word_details(self, doc, data: Dict[str, Any]):
        """添加明细信息"""
        details = data.get("details", [])
        
        # 明细标题
        detail_heading = doc.add_heading('对账明细', level=2)
        detail_heading.runs[0].font.name = '黑体'
        detail_heading.runs[0].font.size = Pt(14)
        
        if details:
            # 明细表格
            detail_table = doc.add_table(rows=len(details) + 1, cols=10)
            detail_table.style = 'Table Grid'
            
            # 表头
            headers = [
                "订单号", "产品型号", "产品名称", "数量", "单价",
                "金额", "开票状态", "付款状态", "逾期天数", "备注"
            ]
            
            header_row = detail_table.rows[0]
            for i, header in enumerate(headers):
                cell = header_row.cells[i]
                cell.text = header
                cell_paragraph = cell.paragraphs[0]
                cell_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
                cell_run = cell_paragraph.runs[0]
                cell_run.font.bold = True
                # 设置表头背景色
                self._set_cell_background(cell, "D9D9D9")
            
            # 填充明细数据
            for row_idx, detail in enumerate(details, start=1):
                row = detail_table.rows[row_idx]
                
                row_data = [
                    detail.get("order_no", ""),
                    detail.get("product_model", ""),
                    detail.get("product_name", ""),
                    str(detail.get("quantity", 0)),
                    f"{float(detail.get('unit_price', 0)):,.2f}",
                    f"{float(detail.get('amount', 0)):,.2f}",
                    detail.get("invoice_status", ""),
                    detail.get("payment_status", ""),
                    str(detail.get("overdue_days", 0)),
                    detail.get("remarks", "")
                ]
                
                for i, value in enumerate(row_data):
                    cell = row.cells[i]
                    cell.text = value
                    
                    # 设置对齐方式
                    cell_paragraph = cell.paragraphs[0]
                    if i in [3, 4, 5, 8]:  # 数字列右对齐
                        cell_paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                    else:
                        cell_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            
            # 设置列宽
            column_widths = [0.8, 0.8, 1.2, 0.6, 0.8, 0.8, 0.8, 0.8, 0.6, 1.2]
            for i, width in enumerate(column_widths):
                for row in detail_table.rows:
                    row.cells[i].width = Inches(width)
        else:
            # 无明细数据
            no_data_paragraph = doc.add_paragraph("暂无明细数据")
            no_data_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # 添加空行
        doc.add_paragraph()
    
    async def _add_word_ai_analysis(self, doc, data: Dict[str, Any]):
        """添加AI分析内容"""
        statement = data.get("statement", {})
        ai_content = statement.get("ai_content", "")
        risk_assessment = statement.get("risk_assessment", "")
        
        if ai_content or risk_assessment:
            # AI分析标题
            ai_heading = doc.add_heading('AI智能分析', level=2)
            ai_heading.runs[0].font.name = '黑体'
            ai_heading.runs[0].font.size = Pt(14)
            
            if ai_content:
                ai_paragraph = doc.add_paragraph(ai_content)
                ai_paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            
            if risk_assessment:
                risk_paragraph = doc.add_paragraph(f"风险评估: {risk_assessment}")
                risk_paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                risk_run = risk_paragraph.runs[0]
                risk_run.font.bold = True
    
    def _set_cell_background(self, cell, color):
        """设置单元格背景色"""
        try:
            # 获取单元格的XML元素
            cell_xml = cell._tc
            cell_pr = cell_xml.get_or_add_tcPr()
            
            # 创建shd元素设置背景色
            shd = OxmlElement('w:shd')
            shd.set(qn('w:fill'), color)
            cell_pr.append(shd)
        except Exception as e:
            logger.warning(f"设置单元格背景色失败: {str(e)}")
    
    async def create_template_statement(self, template_data: Dict[str, Any], 
                                      file_path: str) -> Dict[str, Any]:
        """
        创建对账单Word模板
        """
        if not PYTHON_DOCX_AVAILABLE:
            return {
                "success": False,
                "error": "python-docx未安装，无法生成Word模板"
            }
        
        try:
            # 创建模板数据
            template_statement_data = {
                "statement": {
                    "statement_no": "[自动生成]",
                    "customer_code": "[客户编码]",
                    "customer_name": "[客户名称]",
                    "period_start": "[开始日期]",
                    "period_end": "[结束日期]",
                    "generated_date": "[生成日期]",
                    "total_receivable": 0,
                    "total_invoiced": 0,
                    "total_received": 0,
                    "total_outstanding": 0,
                    "ai_content": "[AI分析内容]",
                    "risk_assessment": "[风险评估]"
                },
                "details": [
                    {
                        "order_no": "[订单号1]",
                        "product_model": "[型号1]",
                        "product_name": "[产品名称1]",
                        "quantity": 0,
                        "unit_price": 0,
                        "amount": 0,
                        "invoice_status": "[开票状态]",
                        "payment_status": "[付款状态]",
                        "overdue_days": 0,
                        "remarks": "[备注]"
                    }
                ]
            }
            
            # 生成模板Word文档
            result = await self.create_reconciliation_statement(template_statement_data, file_path)
            
            if result["success"]:
                result["message"] = "Word对账单模板生成成功"
            
            return result
            
        except Exception as e:
            logger.error(f"生成Word对账单模板失败: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def export_reconciliation_data(self, data: List[Dict[str, Any]], 
                                       file_path: str) -> Dict[str, Any]:
        """
        导出对账数据到Word
        """
        if not PYTHON_DOCX_AVAILABLE:
            return {
                "success": False,
                "error": "python-docx未安装，无法导出Word数据"
            }
        
        try:
            # 创建Word文档
            doc = Document()
            
            # 设置文档样式
            self._set_document_style(doc)
            
            # 标题
            title = doc.add_heading('对账数据导出', level=1)
            title.alignment = WD_ALIGN_PARAGRAPH.CENTER
            title.runs[0].font.name = '黑体'
            title.runs[0].font.size = Pt(16)
            
            # 添加空行
            doc.add_paragraph()
            
            if not data:
                no_data_paragraph = doc.add_paragraph("无数据")
                no_data_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                # 获取表头
                headers = list(data[0].keys())
                
                # 创建表格
                data_table = doc.add_table(rows=len(data) + 1, cols=len(headers))
                data_table.style = 'Table Grid'
                
                # 设置表头
                header_row = data_table.rows[0]
                for i, header in enumerate(headers):
                    cell = header_row.cells[i]
                    cell.text = header
                    cell_paragraph = cell.paragraphs[0]
                    cell_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    cell_run = cell_paragraph.runs[0]
                    cell_run.font.bold = True
                    # 设置表头背景色
                    self._set_cell_background(cell, "D9D9D9")
                
                # 填充数据
                for row_idx, record in enumerate(data, start=1):
                    row = data_table.rows[row_idx]
                    
                    for col_idx, header in enumerate(headers):
                        cell = row.cells[col_idx]
                        value = record.get(header, "")
                        
                        # 处理不同数据类型
                        if isinstance(value, (int, float, Decimal)):
                            cell.text = f"{float(value):,.2f}"
                            cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT
                        elif isinstance(value, datetime):
                            cell.text = value.strftime("%Y-%m-%d %H:%M:%S")
                            cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
                        else:
                            cell.text = str(value)
                            cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
            
            # 保存文档
            doc.save(file_path)
            
            return {
                "success": True,
                "message": f"Word数据导出成功，共 {len(data)} 条记录",
                "file_path": file_path,
                "record_count": len(data)
            }
            
        except Exception as e:
            logger.error(f"导出Word数据失败: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }