"""
智能对账模块使用示例
"""
import asyncio
from datetime import datetime, date, timedelta
from decimal import Decimal
import logging

from .reconciliation_service import ReconciliationService
from .ai_analyzer import AIReconciliationAnalyzer
from .statement_generator import StatementGenerator
from .reminder_engine import ReminderEngine
from .config import get_config

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def example_sync_order_data():
    """
    示例：同步订单数据
    """
    print("=== 同步订单数据示例 ===")
    
    # 创建服务实例
    service = ReconciliationService()
    
    # 同步最近30天的订单数据
    end_date = date.today()
    start_date = end_date - timedelta(days=30)
    
    try:
        result = await service.sync_order_data(
            start_date=start_date,
            end_date=end_date,
            customer_codes=["CUST001", "CUST002"],
            force_update=False
        )
        
        print(f"同步结果: {result}")
        
    except Exception as e:
        print(f"同步失败: {str(e)}")


async def example_generate_statement():
    """
    示例：生成对账单
    """
    print("\n=== 生成对账单示例 ===")
    
    # 创建服务实例
    service = ReconciliationService()
    
    # 生成客户对账单
    try:
        result = await service.generate_reconciliation_statement(
            customer_code="CUST001",
            period_start=date(2024, 1, 1),
            period_end=date(2024, 1, 31),
            statement_type="monthly",
            auto_send=False
        )
        
        print(f"生成结果: {result}")
        
    except Exception as e:
        print(f"生成失败: {str(e)}")


async def example_ai_analysis():
    """
    示例：AI风险分析
    """
    print("\n=== AI风险分析示例 ===")
    
    # 创建AI分析器实例
    analyzer = AIReconciliationAnalyzer()
    
    # 模拟订单数据
    order_data = {
        "customer_code": "CUST001",
        "customer_name": "测试客户",
        "total_amount": Decimal("150000.00"),
        "overdue_days": 45,
        "payment_ratio": Decimal("0.6"),
        "invoice_status": "partial"
    }
    
    try:
        # 分析订单风险
        risk_result = await analyzer.analyze_order_risk(order_data)
        print(f"风险分析结果: {risk_result}")
        
        # 分析客户行为
        customer_data = {
            "customer_code": "CUST001",
            "total_orders": 10,
            "on_time_payments": 6,
            "average_delay_days": 15,
            "dispute_count": 1
        }
        
        behavior_result = await analyzer.analyze_customer_behavior(customer_data)
        print(f"客户行为分析结果: {behavior_result}")
        
    except Exception as e:
        print(f"AI分析失败: {str(e)}")


async def example_statement_generation():
    """
    示例：对账单文档生成
    """
    print("\n=== 对账单文档生成示例 ===")
    
    # 创建对账单生成器实例
    generator = StatementGenerator()
    
    # 模拟对账单数据
    statement_data = {
        "statement": {
            "statement_no": "ST202401001",
            "customer_code": "CUST001",
            "customer_name": "测试客户有限公司",
            "period_start": "2024-01-01",
            "period_end": "2024-01-31",
            "generated_date": datetime.now().strftime("%Y-%m-%d"),
            "total_receivable": Decimal("200000.00"),
            "total_invoiced": Decimal("150000.00"),
            "total_received": Decimal("100000.00"),
            "total_outstanding": Decimal("100000.00"),
            "ai_content": "根据AI分析，该客户付款习惯良好，建议继续保持合作关系。",
            "risk_assessment": "低风险"
        },
        "details": [
            {
                "order_no": "ORD001",
                "product_model": "MODEL-A",
                "product_name": "产品A",
                "quantity": 100,
                "unit_price": Decimal("500.00"),
                "amount": Decimal("50000.00"),
                "invoice_status": "已开票",
                "payment_status": "部分付款",
                "overdue_days": 15,
                "remarks": "正常订单"
            },
            {
                "order_no": "ORD002",
                "product_model": "MODEL-B",
                "product_name": "产品B",
                "quantity": 200,
                "unit_price": Decimal("750.00"),
                "amount": Decimal("150000.00"),
                "invoice_status": "未开票",
                "payment_status": "未付款",
                "overdue_days": 0,
                "remarks": "新订单"
            }
        ]
    }
    
    try:
        # 生成Excel对账单
        excel_result = await generator.generate_statement(
            statement_data=statement_data,
            output_format="excel",
            file_path="output/statement_example.xlsx"
        )
        print(f"Excel生成结果: {excel_result}")
        
        # 生成PDF对账单
        pdf_result = await generator.generate_statement(
            statement_data=statement_data,
            output_format="pdf",
            file_path="output/statement_example.pdf"
        )
        print(f"PDF生成结果: {pdf_result}")
        
    except Exception as e:
        print(f"文档生成失败: {str(e)}")


async def example_reminder_processing():
    """
    示例：付款提醒处理
    """
    print("\n=== 付款提醒处理示例 ===")
    
    # 创建提醒引擎实例
    reminder_engine = ReminderEngine()
    
    # 模拟逾期数据
    overdue_data = [
        {
            "customer_code": "CUST001",
            "customer_name": "测试客户A",
            "order_no": "ORD001",
            "amount": Decimal("50000.00"),
            "overdue_days": 10,
            "contact_email": "customer1@example.com",
            "contact_phone": "13800138001"
        },
        {
            "customer_code": "CUST002", 
            "customer_name": "测试客户B",
            "order_no": "ORD002",
            "amount": Decimal("80000.00"),
            "overdue_days": 35,
            "contact_email": "customer2@example.com",
            "contact_phone": "13800138002"
        }
    ]
    
    try:
        # 处理付款提醒
        result = await reminder_engine.process_payment_reminders(overdue_data)
        print(f"提醒处理结果: {result}")
        
        # 生成提醒策略建议
        for data in overdue_data:
            strategy = await reminder_engine.determine_reminder_strategy(
                overdue_days=data["overdue_days"],
                customer_code=data["customer_code"]
            )
            print(f"客户 {data['customer_code']} 建议策略: {strategy}")
            
    except Exception as e:
        print(f"提醒处理失败: {str(e)}")


async def example_auto_workflow():
    """
    示例：自动化工作流程
    """
    print("\n=== 自动化工作流程示例 ===")
    
    # 创建服务实例
    service = ReconciliationService()
    
    try:
        # 1. 自动生成对账单
        print("1. 执行自动生成对账单...")
        auto_result = await service.auto_generate_statements()
        print(f"自动生成结果: {auto_result}")
        
        # 2. 处理付款提醒
        print("2. 执行付款提醒处理...")
        reminder_result = await service.process_payment_reminders()
        print(f"提醒处理结果: {reminder_result}")
        
    except Exception as e:
        print(f"自动化流程失败: {str(e)}")


async def main():
    """
    主函数：运行所有示例
    """
    print("智能对账模块使用示例")
    print("=" * 50)
    
    # 运行各个示例
    await example_sync_order_data()
    await example_generate_statement()
    await example_ai_analysis()
    await example_statement_generation()
    await example_reminder_processing()
    await example_auto_workflow()
    
    print("\n所有示例执行完成！")


if __name__ == "__main__":
    # 运行示例
    asyncio.run(main())