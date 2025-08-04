"""
Excel文档处理工具
"""
import os
from datetime import datetime
from decimal import Decimal
from typing import Dict, Any, List, Optional
import logging
from pathlib import Path

try:
    import openpyxl
    from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
    from openpyxl.utils import get_column_letter
    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False

logger = logging.getLogger(__name__)


class ExcelGenerator:
    """Excel文档生成器"""
    
    def __init__(self):
        if not OPENPYXL_AVAILABLE:
            logger.warning("openpyxl未安装，Excel功能将不可用")
        
        # 样式定义
        self.styles = {
            "header": {
                "font": Font(bold=True, size=12, color="FFFFFF"),
                "fill": PatternFill(start_color="366092", end_color="366092", fill_type="solid"),
                "alignment": Alignment(horizontal="center", vertical="center"),
                "border": Border(
                    left=Side(style="thin"),
                    right=Side(style="thin"),
                    top=Side(style="thin"),
                    bottom=Side(style="thin")
                )
            },
            "title": {
                "font": Font(bold=True, size=14),
                "alignment": Alignment(horizontal="center", vertical="center")
            },
            "data": {
                "font": Font(size=10),
                "alignment": Alignment(horizontal="left", vertical="center"),
                "border": Border(
                    left=Side(style="thin"),
                    right=Side(style="thin"),
                    top=Side(style="thin"),
                    bottom=Side(style="thin")
                )
            },
            "number": {
                "font": Font(size=10),
                "alignment": Alignment(horizontal="right", vertical="center"),
                "border": Border(
                    left=Side(style="thin"),
                    right=Side(style="thin"),
                    top=Side(style="thin"),
                    bottom=Side(style="thin")
                ),
                "number_format": "#,##0.00"
            }
        }
    
    async def create_reconciliation_statement(self, data: Dict[str, Any], 
                                            file_path: str) -> Dict[str, Any]:
        """
        创建对账单Excel文档
        """
        if not OPENPYXL_AVAILABLE:
            return {
                "success": False,
                "error": "openpyxl未安装，无法生成Excel文档"
            }
        
        try:
            # 创建工作簿
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "对账单"
            
            # 设置列宽
            column_widths = {
                'A': 15, 'B': 20, 'C': 15, 'D': 15, 'E': 15,
                'F': 15, 'G': 15, 'H': 15, 'I': 20, 'J': 30
            }
            for col, width in column_widths.items():
                ws.column_dimensions[col].width = width
            
            # 添加标题
            current_row = 1
            current_row = await self._add_statement_header(ws, data, current_row)
            
            # 添加汇总信息
            current_row = await self._add_statement_summary(ws, data, current_row)
            
            # 添加明细表格
            current_row = await self._add_statement_details(ws, data, current_row)
            
            # 添加AI分析内容
            current_row = await self._add_ai_analysis(ws, data, current_row)
            
            # 保存文件
            wb.save(file_path)
            
            return {
                "success": True,
                "message": "Excel对账单生成成功",
                "file_path": file_path
            }
            
        except Exception as e:
            logger.error(f"生成Excel对账单失败: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _add_statement_header(self, ws, data: Dict[str, Any], start_row: int) -> int:
        """添加对账单头部信息"""
        statement = data.get("statement", {})
        
        # 标题
        ws.merge_cells(f'A{start_row}:J{start_row}')
        title_cell = ws[f'A{start_row}']
        title_cell.value = "客户对账单"
        self._apply_style(title_cell, self.styles["title"])
        start_row += 2
        
        # 基本信息
        info_data = [
            ("对账单号:", statement.get("statement_no", "")),
            ("客户编码:", statement.get("customer_code", "")),
            ("客户名称:", statement.get("customer_name", "")),
            ("对账期间:", f"{statement.get('period_start', '')} 至 {statement.get('period_end', '')}"),
            ("生成日期:", statement.get("generated_date", ""))
        ]
        
        for i, (label, value) in enumerate(info_data):
            row = start_row + i
            ws[f'A{row}'] = label
            ws[f'B{row}'] = value
            
            # 设置样式
            self._apply_style(ws[f'A{row}'], self.styles["data"])
            self._apply_style(ws[f'B{row}'], self.styles["data"])
        
        return start_row + len(info_data) + 1
    
    async def _add_statement_summary(self, ws, data: Dict[str, Any], start_row: int) -> int:
        """添加汇总信息"""
        statement = data.get("statement", {})
        
        # 汇总标题
        ws.merge_cells(f'A{start_row}:J{start_row}')
        summary_cell = ws[f'A{start_row}']
        summary_cell.value = "金额汇总"
        self._apply_style(summary_cell, self.styles["header"])
        start_row += 1
        
        # 汇总数据
        summary_data = [
            ("应收总额", statement.get("total_receivable", 0)),
            ("已开票金额", statement.get("total_invoiced", 0)),
            ("已收款金额", statement.get("total_received", 0)),
            ("未收款金额", statement.get("total_outstanding", 0))
        ]
        
        # 表头
        headers = ["项目", "金额(元)"]
        for i, header in enumerate(headers):
            cell = ws[f'{get_column_letter(i+1)}{start_row}']
            cell.value = header
            self._apply_style(cell, self.styles["header"])
        start_row += 1
        
        # 数据行
        for label, amount in summary_data:
            ws[f'A{start_row}'] = label
            ws[f'B{start_row}'] = float(amount)
            
            self._apply_style(ws[f'A{start_row}'], self.styles["data"])
            self._apply_style(ws[f'B{start_row}'], self.styles["number"])
            start_row += 1
        
        return start_row + 1
    
    async def _add_statement_details(self, ws, data: Dict[str, Any], start_row: int) -> int:
        """添加明细信息"""
        details = data.get("details", [])
        
        # 明细标题
        ws.merge_cells(f'A{start_row}:J{start_row}')
        detail_cell = ws[f'A{start_row}']
        detail_cell.value = "对账明细"
        self._apply_style(detail_cell, self.styles["header"])
        start_row += 1
        
        # 表头
        headers = [
            "订单号", "产品型号", "产品名称", "数量", "单价",
            "金额", "开票状态", "付款状态", "逾期天数", "备注"
        ]
        
        for i, header in enumerate(headers):
            cell = ws[f'{get_column_letter(i+1)}{start_row}']
            cell.value = header
            self._apply_style(cell, self.styles["header"])
        start_row += 1
        
        # 明细数据（如果有的话）
        if details:
            for detail in details:
                row_data = [
                    detail.get("order_no", ""),
                    detail.get("product_model", ""),
                    detail.get("product_name", ""),
                    detail.get("quantity", 0),
                    detail.get("unit_price", 0),
                    detail.get("amount", 0),
                    detail.get("invoice_status", ""),
                    detail.get("payment_status", ""),
                    detail.get("overdue_days", 0),
                    detail.get("remarks", "")
                ]
                
                for i, value in enumerate(row_data):
                    cell = ws[f'{get_column_letter(i+1)}{start_row}']
                    cell.value = value
                    
                    if i in [3, 4, 5, 8]:  # 数字列
                        self._apply_style(cell, self.styles["number"])
                    else:
                        self._apply_style(cell, self.styles["data"])
                
                start_row += 1
        else:
            # 无明细数据时显示提示
            ws.merge_cells(f'A{start_row}:J{start_row}')
            no_data_cell = ws[f'A{start_row}']
            no_data_cell.value = "暂无明细数据"
            self._apply_style(no_data_cell, self.styles["data"])
            start_row += 1
        
        return start_row + 1
    
    async def _add_ai_analysis(self, ws, data: Dict[str, Any], start_row: int) -> int:
        """添加AI分析内容"""
        statement = data.get("statement", {})
        ai_content = statement.get("ai_content", "")
        risk_assessment = statement.get("risk_assessment", "")
        
        if ai_content or risk_assessment:
            # AI分析标题
            ws.merge_cells(f'A{start_row}:J{start_row}')
            ai_cell = ws[f'A{start_row}']
            ai_cell.value = "AI智能分析"
            self._apply_style(ai_cell, self.styles["header"])
            start_row += 1
            
            if ai_content:
                ws.merge_cells(f'A{start_row}:J{start_row}')
                content_cell = ws[f'A{start_row}']
                content_cell.value = ai_content
                self._apply_style(content_cell, self.styles["data"])
                start_row += 1
            
            if risk_assessment:
                ws.merge_cells(f'A{start_row}:J{start_row}')
                risk_cell = ws[f'A{start_row}']
                risk_cell.value = f"风险评估: {risk_assessment}"
                self._apply_style(risk_cell, self.styles["data"])
                start_row += 1
        
        return start_row
    
    def _apply_style(self, cell, style_dict: Dict[str, Any]):
        """应用样式到单元格"""
        if "font" in style_dict:
            cell.font = style_dict["font"]
        if "fill" in style_dict:
            cell.fill = style_dict["fill"]
        if "alignment" in style_dict:
            cell.alignment = style_dict["alignment"]
        if "border" in style_dict:
            cell.border = style_dict["border"]
        if "number_format" in style_dict:
            cell.number_format = style_dict["number_format"]
    
    async def create_template_statement(self, template_data: Dict[str, Any], 
                                      file_path: str) -> Dict[str, Any]:
        """
        创建对账单模板
        """
        if not OPENPYXL_AVAILABLE:
            return {
                "success": False,
                "error": "openpyxl未安装，无法生成Excel模板"
            }
        
        try:
            # 创建工作簿
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "对账单模板"
            
            # 设置列宽
            column_widths = {
                'A': 15, 'B': 20, 'C': 15, 'D': 15, 'E': 15,
                'F': 15, 'G': 15, 'H': 15, 'I': 20, 'J': 30
            }
            for col, width in column_widths.items():
                ws.column_dimensions[col].width = width
            
            # 添加模板结构
            current_row = 1
            
            # 标题
            ws.merge_cells(f'A{current_row}:J{current_row}')
            title_cell = ws[f'A{current_row}']
            title_cell.value = "客户对账单模板"
            self._apply_style(title_cell, self.styles["title"])
            current_row += 2
            
            # 基本信息模板
            info_template = [
                ("对账单号:", "[自动生成]"),
                ("客户编码:", "[客户编码]"),
                ("客户名称:", "[客户名称]"),
                ("对账期间:", "[开始日期] 至 [结束日期]"),
                ("生成日期:", "[生成日期]")
            ]
            
            for label, placeholder in info_template:
                ws[f'A{current_row}'] = label
                ws[f'B{current_row}'] = placeholder
                
                self._apply_style(ws[f'A{current_row}'], self.styles["data"])
                self._apply_style(ws[f'B{current_row}'], self.styles["data"])
                current_row += 1
            
            current_row += 1
            
            # 汇总信息模板
            ws.merge_cells(f'A{current_row}:J{current_row}')
            summary_cell = ws[f'A{current_row}']
            summary_cell.value = "金额汇总"
            self._apply_style(summary_cell, self.styles["header"])
            current_row += 1
            
            # 汇总表头
            summary_headers = ["项目", "金额(元)"]
            for i, header in enumerate(summary_headers):
                cell = ws[f'{get_column_letter(i+1)}{current_row}']
                cell.value = header
                self._apply_style(cell, self.styles["header"])
            current_row += 1
            
            # 汇总数据模板
            summary_template = [
                ("应收总额", "[应收总额]"),
                ("已开票金额", "[已开票金额]"),
                ("已收款金额", "[已收款金额]"),
                ("未收款金额", "[未收款金额]")
            ]
            
            for label, placeholder in summary_template:
                ws[f'A{current_row}'] = label
                ws[f'B{current_row}'] = placeholder
                
                self._apply_style(ws[f'A{current_row}'], self.styles["data"])
                self._apply_style(ws[f'B{current_row}'], self.styles["data"])
                current_row += 1
            
            current_row += 1
            
            # 明细表头模板
            ws.merge_cells(f'A{current_row}:J{current_row}')
            detail_cell = ws[f'A{current_row}']
            detail_cell.value = "对账明细"
            self._apply_style(detail_cell, self.styles["header"])
            current_row += 1
            
            detail_headers = [
                "订单号", "产品型号", "产品名称", "数量", "单价",
                "金额", "开票状态", "付款状态", "逾期天数", "备注"
            ]
            
            for i, header in enumerate(detail_headers):
                cell = ws[f'{get_column_letter(i+1)}{current_row}']
                cell.value = header
                self._apply_style(cell, self.styles["header"])
            current_row += 1
            
            # 添加几行示例数据
            for i in range(3):
                example_data = [
                    f"[订单号{i+1}]", f"[型号{i+1}]", f"[产品名称{i+1}]", 
                    f"[数量{i+1}]", f"[单价{i+1}]", f"[金额{i+1}]",
                    "[开票状态]", "[付款状态]", "[逾期天数]", "[备注]"
                ]
                
                for j, value in enumerate(example_data):
                    cell = ws[f'{get_column_letter(j+1)}{current_row}']
                    cell.value = value
                    self._apply_style(cell, self.styles["data"])
                
                current_row += 1
            
            # 保存模板
            wb.save(file_path)
            
            return {
                "success": True,
                "message": "Excel对账单模板生成成功",
                "file_path": file_path
            }
            
        except Exception as e:
            logger.error(f"生成Excel对账单模板失败: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def export_reconciliation_data(self, data: List[Dict[str, Any]], 
                                       file_path: str) -> Dict[str, Any]:
        """
        导出对账数据到Excel
        """
        if not OPENPYXL_AVAILABLE:
            return {
                "success": False,
                "error": "openpyxl未安装，无法导出Excel数据"
            }
        
        try:
            # 创建工作簿
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "对账数据"
            
            if not data:
                ws['A1'] = "无数据"
                wb.save(file_path)
                return {
                    "success": True,
                    "message": "Excel数据导出成功（无数据）",
                    "file_path": file_path
                }
            
            # 获取表头
            headers = list(data[0].keys())
            
            # 设置表头
            for i, header in enumerate(headers):
                cell = ws[f'{get_column_letter(i+1)}1']
                cell.value = header
                self._apply_style(cell, self.styles["header"])
            
            # 填充数据
            for row_idx, record in enumerate(data, start=2):
                for col_idx, header in enumerate(headers):
                    cell = ws[f'{get_column_letter(col_idx+1)}{row_idx}']
                    value = record.get(header, "")
                    
                    # 处理不同数据类型
                    if isinstance(value, (int, float, Decimal)):
                        cell.value = float(value)
                        self._apply_style(cell, self.styles["number"])
                    elif isinstance(value, datetime):
                        cell.value = value.strftime("%Y-%m-%d %H:%M:%S")
                        self._apply_style(cell, self.styles["data"])
                    else:
                        cell.value = str(value)
                        self._apply_style(cell, self.styles["data"])
            
            # 自动调整列宽
            for column in ws.columns:
                max_length = 0
                column_letter = get_column_letter(column[0].column)
                
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                
                adjusted_width = min(max_length + 2, 50)
                ws.column_dimensions[column_letter].width = adjusted_width
            
            # 保存文件
            wb.save(file_path)
            
            return {
                "success": True,
                "message": f"Excel数据导出成功，共 {len(data)} 条记录",
                "file_path": file_path,
                "record_count": len(data)
            }
            
        except Exception as e:
            logger.error(f"导出Excel数据失败: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }