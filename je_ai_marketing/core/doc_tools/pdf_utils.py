"""
PDF文档处理工具
"""
import os
from datetime import datetime
from decimal import Decimal
from typing import Dict, Any, List, Optional
import logging
from pathlib import Path

try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib import colors
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False

logger = logging.getLogger(__name__)


class PDFGenerator:
    """PDF文档生成器"""
    
    def __init__(self):
        if not REPORTLAB_AVAILABLE:
            logger.warning("reportlab未安装，PDF功能将不可用")
        
        # 初始化样式
        if REPORTLAB_AVAILABLE:
            self.styles = getSampleStyleSheet()
            
            # 自定义样式
            self.styles.add(ParagraphStyle(
                name='ChineseTitle',
                parent=self.styles['Title'],
                fontSize=16,
                spaceAfter=20,
                alignment=1  # 居中
            ))
            
            self.styles.add(ParagraphStyle(
                name='ChineseHeading',
                parent=self.styles['Heading1'],
                fontSize=14,
                spaceAfter=12,
                spaceBefore=12
            ))
            
            self.styles.add(ParagraphStyle(
                name='ChineseNormal',
                parent=self.styles['Normal'],
                fontSize=10,
                spaceAfter=6
            ))
    
    async def create_reconciliation_statement(self, data: Dict[str, Any], 
                                            file_path: str) -> Dict[str, Any]:
        """
        创建对账单PDF文档
        """
        if not REPORTLAB_AVAILABLE:
            return {
                "success": False,
                "error": "reportlab未安装，无法生成PDF文档"
            }
        
        try:
            # 创建PDF文档
            doc = SimpleDocTemplate(
                file_path,
                pagesize=A4,
                rightMargin=72,
                leftMargin=72,
                topMargin=72,
                bottomMargin=18
            )
            
            # 构建文档内容
            story = []
            
            # 添加标题
            story.extend(await self._add_pdf_header(data))
            
            # 添加基本信息
            story.extend(await self._add_pdf_basic_info(data))
            
            # 添加汇总信息
            story.extend(await self._add_pdf_summary(data))
            
            # 添加明细表格
            story.extend(await self._add_pdf_details(data))
            
            # 添加AI分析
            story.extend(await self._add_pdf_ai_analysis(data))
            
            # 生成PDF
            doc.build(story)
            
            return {
                "success": True,
                "message": "PDF对账单生成成功",
                "file_path": file_path
            }
            
        except Exception as e:
            logger.error(f"生成PDF对账单失败: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _add_pdf_header(self, data: Dict[str, Any]) -> List:
        """添加PDF标题"""
        elements = []
        
        # 主标题
        title = Paragraph("客户对账单", self.styles['ChineseTitle'])
        elements.append(title)
        elements.append(Spacer(1, 12))
        
        return elements
    
    async def _add_pdf_basic_info(self, data: Dict[str, Any]) -> List:
        """添加基本信息"""
        elements = []
        statement = data.get("statement", {})
        
        # 基本信息表格
        info_data = [
            ["对账单号:", statement.get("statement_no", "")],
            ["客户编码:", statement.get("customer_code", "")],
            ["客户名称:", statement.get("customer_name", "")],
            ["对账期间:", f"{statement.get('period_start', '')} 至 {statement.get('period_end', '')}"],
            ["生成日期:", statement.get("generated_date", "")]
        ]
        
        info_table = Table(info_data, colWidths=[2*inch, 4*inch])
        info_table.setStyle(TableStyle([
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('ALIGN', (1, 0), (1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey)
        ]))
        
        elements.append(info_table)
        elements.append(Spacer(1, 20))
        
        return elements
    
    async def _add_pdf_summary(self, data: Dict[str, Any]) -> List:
        """添加汇总信息"""
        elements = []
        statement = data.get("statement", {})
        
        # 汇总标题
        summary_title = Paragraph("金额汇总", self.styles['ChineseHeading'])
        elements.append(summary_title)
        
        # 汇总数据表格
        summary_data = [
            ["项目", "金额(元)"],
            ["应收总额", f"{float(statement.get('total_receivable', 0)):,.2f}"],
            ["已开票金额", f"{float(statement.get('total_invoiced', 0)):,.2f}"],
            ["已收款金额", f"{float(statement.get('total_received', 0)):,.2f}"],
            ["未收款金额", f"{float(statement.get('total_outstanding', 0)):,.2f}"]
        ]
        
        summary_table = Table(summary_data, colWidths=[3*inch, 3*inch])
        summary_table.setStyle(TableStyle([
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('ALIGN', (1, 1), (1, -1), 'RIGHT')
        ]))
        
        elements.append(summary_table)
        elements.append(Spacer(1, 20))
        
        return elements
    
    async def _add_pdf_details(self, data: Dict[str, Any]) -> List:
        """添加明细信息"""
        elements = []
        details = data.get("details", [])
        
        # 明细标题
        detail_title = Paragraph("对账明细", self.styles['ChineseHeading'])
        elements.append(detail_title)
        
        if details:
            # 明细表格数据
            detail_data = [
                ["订单号", "产品型号", "产品名称", "数量", "单价", "金额", "开票状态", "付款状态", "逾期天数", "备注"]
            ]
            
            for detail in details:
                row = [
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
                detail_data.append(row)
            
            # 创建表格
            detail_table = Table(detail_data, colWidths=[
                0.8*inch, 0.8*inch, 1.2*inch, 0.6*inch, 0.8*inch,
                0.8*inch, 0.8*inch, 0.8*inch, 0.6*inch, 1.2*inch
            ])
            
            detail_table.setStyle(TableStyle([
                ('FONTSIZE', (0, 0), (-1, -1), 8),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('FONTSIZE', (0, 0), (-1, 0), 9),
                ('ALIGN', (3, 1), (5, -1), 'RIGHT'),  # 数字列右对齐
                ('ALIGN', (8, 1), (8, -1), 'RIGHT')   # 逾期天数右对齐
            ]))
            
            elements.append(detail_table)
        else:
            # 无明细数据
            no_data = Paragraph("暂无明细数据", self.styles['ChineseNormal'])
            elements.append(no_data)
        
        elements.append(Spacer(1, 20))
        
        return elements
    
    async def _add_pdf_ai_analysis(self, data: Dict[str, Any]) -> List:
        """添加AI分析内容"""
        elements = []
        statement = data.get("statement", {})
        ai_content = statement.get("ai_content", "")
        risk_assessment = statement.get("risk_assessment", "")
        
        if ai_content or risk_assessment:
            # AI分析标题
            ai_title = Paragraph("AI智能分析", self.styles['ChineseHeading'])
            elements.append(ai_title)
            
            if ai_content:
                ai_paragraph = Paragraph(ai_content, self.styles['ChineseNormal'])
                elements.append(ai_paragraph)
                elements.append(Spacer(1, 12))
            
            if risk_assessment:
                risk_paragraph = Paragraph(f"风险评估: {risk_assessment}", self.styles['ChineseNormal'])
                elements.append(risk_paragraph)
        
        return elements
    
    async def create_template_statement(self, template_data: Dict[str, Any], 
                                      file_path: str) -> Dict[str, Any]:
        """
        创建对账单PDF模板
        """
        if not REPORTLAB_AVAILABLE:
            return {
                "success": False,
                "error": "reportlab未安装，无法生成PDF模板"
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
            
            # 生成模板PDF
            result = await self.create_reconciliation_statement(template_statement_data, file_path)
            
            if result["success"]:
                result["message"] = "PDF对账单模板生成成功"
            
            return result
            
        except Exception as e:
            logger.error(f"生成PDF对账单模板失败: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def export_reconciliation_data(self, data: List[Dict[str, Any]], 
                                       file_path: str) -> Dict[str, Any]:
        """
        导出对账数据到PDF
        """
        if not REPORTLAB_AVAILABLE:
            return {
                "success": False,
                "error": "reportlab未安装，无法导出PDF数据"
            }
        
        try:
            # 创建PDF文档
            doc = SimpleDocTemplate(
                file_path,
                pagesize=A4,
                rightMargin=72,
                leftMargin=72,
                topMargin=72,
                bottomMargin=18
            )
            
            story = []
            
            # 标题
            title = Paragraph("对账数据导出", self.styles['ChineseTitle'])
            story.append(title)
            story.append(Spacer(1, 20))
            
            if not data:
                no_data = Paragraph("无数据", self.styles['ChineseNormal'])
                story.append(no_data)
            else:
                # 获取表头
                headers = list(data[0].keys())
                
                # 构建表格数据
                table_data = [headers]
                
                for record in data:
                    row = []
                    for header in headers:
                        value = record.get(header, "")
                        if isinstance(value, (int, float, Decimal)):
                            row.append(f"{float(value):,.2f}")
                        elif isinstance(value, datetime):
                            row.append(value.strftime("%Y-%m-%d %H:%M:%S"))
                        else:
                            row.append(str(value))
                    table_data.append(row)
                
                # 创建表格
                data_table = Table(table_data)
                data_table.setStyle(TableStyle([
                    ('FONTSIZE', (0, 0), (-1, -1), 8),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke)
                ]))
                
                story.append(data_table)
            
            # 生成PDF
            doc.build(story)
            
            return {
                "success": True,
                "message": f"PDF数据导出成功，共 {len(data)} 条记录",
                "file_path": file_path,
                "record_count": len(data)
            }
            
        except Exception as e:
            logger.error(f"导出PDF数据失败: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }