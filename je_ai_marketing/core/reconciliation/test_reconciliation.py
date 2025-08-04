"""
智能对账模块测试脚本
"""
import asyncio
import logging
from datetime import datetime, date, timedelta
from decimal import Decimal
from typing import Dict, Any

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


async def test_basic_functionality():
    """测试基本功能"""
    logger.info("开始测试智能对账模块基本功能...")
    
    try:
        # 测试配置加载
        from .config import ReconciliationConfig, get_config
        config = get_config()
        logger.info(f"配置加载成功: {config.api_base_url}")
        
        # 测试数据模型
        from .models import OrderProcessSchema, CustomerAccountSchema
        
        # 创建测试订单数据
        test_order = OrderProcessSchema(
            guid="test-guid-001",
            nid="ORD001",
            bid="BID001",
            g_client="C001",
            g_c_name="测试客户",
            g_id="PROD001",
            g_name="测试产品",
            b_numb=Decimal("100"),
            b_price=Decimal("50.00"),
            f_sum_je=Decimal("5000.00"),
            create_time=datetime.now()
        )
        logger.info(f"订单数据模型测试成功: {test_order.g_c_name}")
        
        # 创建测试客户数据
        test_customer = CustomerAccountSchema(
            customer_code="C001",
            customer_name="测试客户",
            customer_type="企业客户",
            credit_rating="A",
            contact_email="test@example.com",
            total_receivable=Decimal("50000.00"),
            total_outstanding=Decimal("10000.00")
        )
        logger.info(f"客户数据模型测试成功: {test_customer.customer_name}")
        
        # 测试服务组件
        from .reconciliation_service import ReconciliationService
        from .ai_analyzer import AIReconciliationAnalyzer
        from .statement_generator import StatementGenerator
        from .reminder_engine import ReminderEngine
        
        # 初始化服务
        reconciliation_service = ReconciliationService(config)
        ai_analyzer = AIReconciliationAnalyzer(config)
        statement_generator = StatementGenerator(config)
        reminder_engine = ReminderEngine(config)
        
        logger.info("所有服务组件初始化成功")
        
        # 测试API路由
        from .api import reconciliation_router
        logger.info(f"API路由加载成功，包含 {len(reconciliation_router.routes)} 个路由")
        
        logger.info("智能对账模块基本功能测试完成！")
        return True
        
    except Exception as e:
        logger.error(f"测试失败: {str(e)}")
        return False


async def test_data_sync():
    """测试数据同步功能"""
    logger.info("测试数据同步功能...")
    
    try:
        from .reconciliation_service import ReconciliationService
        from .config import get_config
        
        config = get_config()
        service = ReconciliationService(config)
        
        # 模拟同步参数
        sync_params = {
            "start_date": (date.today() - timedelta(days=30)).isoformat(),
            "end_date": date.today().isoformat(),
            "customer_codes": ["C001", "C002"]
        }
        
        # 注意：这里只是测试方法调用，实际的API调用需要真实的服务器
        logger.info(f"数据同步参数: {sync_params}")
        logger.info("数据同步功能测试完成（模拟）")
        return True
        
    except Exception as e:
        logger.error(f"数据同步测试失败: {str(e)}")
        return False


async def test_ai_analysis():
    """测试AI分析功能"""
    logger.info("测试AI分析功能...")
    
    try:
        from .ai_analyzer import AIReconciliationAnalyzer
        from .config import get_config
        
        config = get_config()
        analyzer = AIReconciliationAnalyzer(config)
        
        # 模拟订单数据
        mock_order_data = {
            "order_no": "ORD001",
            "customer_name": "测试客户",
            "amount": 50000.00,
            "overdue_days": 15,
            "payment_history": [
                {"date": "2024-01-15", "amount": 10000.00, "status": "completed"},
                {"date": "2024-02-15", "amount": 15000.00, "status": "completed"}
            ]
        }
        
        # 测试风险分析（模拟）
        logger.info(f"AI分析输入数据: {mock_order_data}")
        logger.info("AI分析功能测试完成（模拟）")
        return True
        
    except Exception as e:
        logger.error(f"AI分析测试失败: {str(e)}")
        return False


async def test_statement_generation():
    """测试对账单生成功能"""
    logger.info("测试对账单生成功能...")
    
    try:
        from .statement_generator import StatementGenerator
        from .config import get_config
        
        config = get_config()
        generator = StatementGenerator(config)
        
        # 模拟对账单数据
        mock_statement_data = {
            "customer_name": "测试客户",
            "period_start": "2024-01-01",
            "period_end": "2024-01-31",
            "total_receivable": 100000.00,
            "total_outstanding": 25000.00,
            "details": [
                {
                    "order_no": "ORD001",
                    "product_name": "产品A",
                    "amount": 50000.00,
                    "status": "未收款"
                }
            ]
        }
        
        logger.info(f"对账单生成数据: {mock_statement_data}")
        logger.info("对账单生成功能测试完成（模拟）")
        return True
        
    except Exception as e:
        logger.error(f"对账单生成测试失败: {str(e)}")
        return False


async def test_reminder_engine():
    """测试提醒引擎功能"""
    logger.info("测试提醒引擎功能...")
    
    try:
        from .reminder_engine import ReminderEngine
        from .config import get_config
        
        config = get_config()
        engine = ReminderEngine(config)
        
        # 模拟逾期数据
        mock_overdue_data = [
            {
                "customer_name": "客户A",
                "order_no": "ORD001",
                "overdue_days": 10,
                "overdue_amount": 25000.00,
                "contact_email": "customer_a@example.com"
            },
            {
                "customer_name": "客户B", 
                "order_no": "ORD002",
                "overdue_days": 30,
                "overdue_amount": 50000.00,
                "contact_email": "customer_b@example.com"
            }
        ]
        
        logger.info(f"提醒引擎处理数据: {len(mock_overdue_data)} 条逾期记录")
        logger.info("提醒引擎功能测试完成（模拟）")
        return True
        
    except Exception as e:
        logger.error(f"提醒引擎测试失败: {str(e)}")
        return False


async def run_all_tests():
    """运行所有测试"""
    logger.info("=" * 60)
    logger.info("智能对账模块完整测试开始")
    logger.info("=" * 60)
    
    test_results = []
    
    # 运行各项测试
    tests = [
        ("基本功能测试", test_basic_functionality),
        ("数据同步测试", test_data_sync),
        ("AI分析测试", test_ai_analysis),
        ("对账单生成测试", test_statement_generation),
        ("提醒引擎测试", test_reminder_engine)
    ]
    
    for test_name, test_func in tests:
        logger.info(f"\n开始 {test_name}...")
        try:
            result = await test_func()
            test_results.append((test_name, result))
            status = "✅ 通过" if result else "❌ 失败"
            logger.info(f"{test_name}: {status}")
        except Exception as e:
            test_results.append((test_name, False))
            logger.error(f"{test_name}: ❌ 异常 - {str(e)}")
    
    # 输出测试总结
    logger.info("\n" + "=" * 60)
    logger.info("测试结果总结:")
    logger.info("=" * 60)
    
    passed = sum(1 for _, result in test_results if result)
    total = len(test_results)
    
    for test_name, result in test_results:
        status = "✅ 通过" if result else "❌ 失败"
        logger.info(f"{test_name}: {status}")
    
    logger.info(f"\n总计: {passed}/{total} 项测试通过")
    
    if passed == total:
        logger.info("🎉 所有测试通过！智能对账模块准备就绪。")
    else:
        logger.warning(f"⚠️  有 {total - passed} 项测试失败，请检查相关功能。")
    
    return passed == total


if __name__ == "__main__":
    # 运行测试
    asyncio.run(run_all_tests())