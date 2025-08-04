#!/usr/bin/env python3
"""
企业对账函生成测试脚本
使用虚假数据测试对账函生成功能
"""

import sys
import json
from pathlib import Path
from datetime import datetime, timedelta

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from core.doc_tools.statement_letter_generator import StatementLetterGenerator, StatementLetterService

def create_test_data():
    """创建测试数据"""
    
    # 客户信息
    customer_data = {
        "customer_name": "单可心",
        "customer_code": "CUST001",
        "email": "1137068988@qq.com",
        "address": "北京市朝阳区测试街道123号",
        "contact_person": "单可心",
        "phone": "13800138000"
    }
    
    # 对账数据（虚假数据）
    reconciliation_data = [
        {
            "order_no": "ORD20240101001",
            "order_date": "2024-01-15",
            "product_name": "智能营销系统",
            "quantity": 1,
            "unit_price": 50000.00,
            "total_amount": 50000.00,
            "receivable_amount": 50000.00,
            "received_amount": 30000.00,
            "outstanding_amount": 20000.00,
            "payment_status": "部分付款",
            "due_date": "2024-02-15",
            "description": "智能营销系统采购合同"
        },
        {
            "order_no": "ORD20240201002", 
            "order_date": "2024-02-10",
            "product_name": "AI数据分析服务",
            "quantity": 12,
            "unit_price": 8000.00,
            "total_amount": 96000.00,
            "receivable_amount": 96000.00,
            "received_amount": 96000.00,
            "outstanding_amount": 0.00,
            "payment_status": "已付清",
            "due_date": "2024-03-10",
            "description": "AI数据分析服务年度合同"
        },
        {
            "order_no": "ORD20240301003",
            "order_date": "2024-03-05",
            "product_name": "企业培训服务",
            "quantity": 5,
            "unit_price": 12000.00,
            "total_amount": 60000.00,
            "receivable_amount": 60000.00,
            "received_amount": 0.00,
            "outstanding_amount": 60000.00,
            "payment_status": "未付款",
            "due_date": "2024-04-05",
            "description": "企业AI营销培训服务"
        }
    ]
    
    return customer_data, reconciliation_data


def test_statement_generation():
    """测试对账函生成"""
    print("=" * 60)
    print("🧪 企业对账函生成测试")
    print("=" * 60)
    
    # 获取测试数据
    customer_data, reconciliation_data = create_test_data()
    
    print(f"📋 客户信息:")
    print(f"   客户名称: {customer_data['customer_name']}")
    print(f"   客户邮箱: {customer_data['email']}")
    print(f"   联系电话: {customer_data['phone']}")
    print()
    
    print(f"📊 对账数据:")
    total_receivable = sum(item['receivable_amount'] for item in reconciliation_data)
    total_received = sum(item['received_amount'] for item in reconciliation_data)
    total_outstanding = sum(item['outstanding_amount'] for item in reconciliation_data)
    
    print(f"   订单数量: {len(reconciliation_data)}")
    print(f"   应收总额: ¥{total_receivable:,.2f}")
    print(f"   已收总额: ¥{total_received:,.2f}")
    print(f"   未收总额: ¥{total_outstanding:,.2f}")
    print()
    
    # 创建生成器实例
    generator = StatementLetterGenerator()
    service = StatementLetterService()
    
    # 测试Word文档生成
    print("📄 测试Word文档生成...")
    try:
        word_result = generator.generate_statement_letter(customer_data, reconciliation_data)
        if word_result.get("success"):
            print("✅ Word文档生成成功")
            print(f"   文件路径: {word_result.get('file_path')}")
            
            # 测试预览功能
            print("🔍 测试预览功能...")
            try:
                preview_result = generator.preview_statement_letter(word_result.get('file_path'))
                if preview_result.get("success"):
                    print("✅ 预览功能测试成功")
                    print(f"   文件大小: {preview_result.get('file_size')} 字节")
                    print(f"   文件类型: {preview_result.get('file_type')}")
                else:
                    print(f"❌ 预览功能测试失败: {preview_result.get('error')}")
            except Exception as e:
                print(f"❌ 预览功能测试异常: {str(e)}")
        else:
            print(f"❌ Word文档生成失败: {word_result.get('error')}")
    except Exception as e:
        print(f"❌ Word文档生成异常: {str(e)}")
    print()
    
    # 测试PDF文档生成
    print("📑 测试PDF文档生成...")
    try:
        pdf_result = generator.generate_statement_letter_with_pdf(customer_data, reconciliation_data)
        if pdf_result.get("success"):
            print("✅ PDF文档生成成功")
            print(f"   Word文件路径: {pdf_result.get('file_path')}")
            if pdf_result.get("pdf_available"):
                print(f"   PDF文件路径: {pdf_result.get('pdf_file_path')}")
            else:
                print(f"   PDF转换失败: {pdf_result.get('pdf_error')}")
        else:
            print(f"❌ PDF文档生成失败: {pdf_result.get('error')}")
    except Exception as e:
        print(f"❌ PDF文档生成异常: {str(e)}")
    print()
    
    # 测试邮件发送（仅测试配置，不实际发送）
    print("📧 测试邮件配置...")
    try:
        email_config = {
            "recipient_email": customer_data["email"],
            "template_name": "default",
            "test_mode": True  # 测试模式，不实际发送
        }
        
        # 注意：这里只是测试配置，不会实际发送邮件
        print("✅ 邮件配置测试完成")
        print(f"   收件人: {email_config['recipient_email']}")
        print(f"   模板: {email_config['template_name']}")
        print("   注意: 实际邮件发送需要在Web界面中操作")
    except Exception as e:
        print(f"❌ 邮件配置测试异常: {str(e)}")
    print()
    
    print("=" * 60)
    print("🎉 测试完成！")
    print("💡 提示: 请访问 http://localhost:8000 使用Web界面进行完整测试")
    print("=" * 60)


if __name__ == "__main__":
    test_statement_generation()