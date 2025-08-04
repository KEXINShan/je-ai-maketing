"""
智能对账模块
提供企业对账函生成、预览和发送功能
"""

# 企业对账函核心功能 - 使用文档工具模块
from ..doc_tools.statement_letter_generator import StatementLetterGenerator, StatementLetterService
from .statement_service import ReconciliationStatementService
from .email_service import EmailService, EmailTemplateManager
from .statement_api_new import router as statement_router, init_statement_service

# 配置管理
from .statement_config import (
    config,
    TEMPLATE_CONFIG,
    EMAIL_CONFIG,
    API_CONFIG,
    SECURITY_CONFIG,
    BUSINESS_CONFIG,
    setup_logging,
    validate_config as validate_statement_config
)

# 保留原有完整功能的导入（如果需要）
try:
    from .models import (
        OrderProcess,
        ReconciliationRecord,
        PaymentSchedule,
        CustomerAccount,
        ReconciliationStatement,
        ReconciliationDetail
    )
    from .reconciliation_service import ReconciliationService
    from .ai_analyzer import AIReconciliationAnalyzer
    from .statement_generator import StatementGenerator
    from .reminder_engine import ReminderEngine
    from .config import ReconciliationConfig, get_config, validate_config
    from .api import router as reconciliation_router
    FULL_FEATURES_AVAILABLE = True
except ImportError:
    FULL_FEATURES_AVAILABLE = False

__version__ = "2.0.0"
__author__ = "JE AI Marketing Team"

# 导出主要类和函数（简化版本优先）
__all__ = [
    # 企业对账函核心功能
    'StatementLetterGenerator',
    'StatementLetterService',
    'ReconciliationStatementService',
    'EmailService',
    'EmailTemplateManager',
    
    # API路由
    'statement_router',
    'init_statement_service',
    
    # 配置管理
    'config',
    'TEMPLATE_CONFIG',
    'EMAIL_CONFIG',
    'API_CONFIG',
    'SECURITY_CONFIG',
    'BUSINESS_CONFIG',
    'setup_logging',
    'validate_statement_config',
    
    # 快速访问函数
    'create_statement_service',
    'create_statement_generator',
    'create_statement_letter',
    'preview_statement_letter',
    'send_statement_email',
]

# 如果完整功能可用，添加到导出列表
if FULL_FEATURES_AVAILABLE:
    __all__.extend([
        # 数据模型
        "OrderProcess",
        "ReconciliationRecord", 
        "PaymentSchedule",
        "CustomerAccount",
        "ReconciliationStatement",
        "ReconciliationDetail",
        
        # 服务组件
        "ReconciliationService",
        "AIReconciliationAnalyzer",
        "StatementGenerator", 
        "ReminderEngine",
        
        # 配置
        "ReconciliationConfig",
        "get_config",
        "validate_config",
        
        # API路由
        "reconciliation_router",
        
        # 快速访问函数
        'create_reconciliation_service',
        'create_ai_analyzer',
        'create_reminder_engine',
    ])

# 快速访问接口（简化版本）
def create_statement_service(config_dict=None):
    """创建企业对账函服务实例"""
    if config_dict is None:
        config_dict = config.get_all_config()
    return StatementLetterService(config_dict)

def create_statement_generator(config_dict=None):
    """创建企业对账函生成器实例"""
    if config_dict is None:
        config_dict = config.get_all_config()
    return StatementLetterGenerator(config_dict)

# 快速访问函数
def create_statement_letter(customer_data: dict, reconciliation_data: list, output_format: str = "word") -> dict:
    """
    快速创建企业对账函
    
    Args:
        customer_data: 客户信息
        reconciliation_data: 对账数据
        output_format: 输出格式 ("word" 或 "pdf")
    
    Returns:
        dict: 包含成功状态和文件路径的字典
    """
    try:
        generator = StatementLetterGenerator()
        if output_format.lower() == "pdf":
            return generator.generate_pdf_statement(customer_data, reconciliation_data)
        else:
            return generator.generate_word_statement(customer_data, reconciliation_data)
    except Exception as e:
        return {"success": False, "error": str(e)}


def preview_statement_letter(customer_data: dict, reconciliation_data: list) -> dict:
    """
    预览企业对账函
    
    Args:
        customer_data: 客户信息
        reconciliation_data: 对账数据
    
    Returns:
        dict: 包含预览信息的字典
    """
    try:
        service = StatementLetterService()
        return service.preview_statement(customer_data, reconciliation_data)
    except Exception as e:
        return {"success": False, "error": str(e)}


def send_statement_email(customer_data: dict, reconciliation_data: list, email_config: dict) -> dict:
    """
    发送企业对账函邮件
    
    Args:
        customer_data: 客户信息
        reconciliation_data: 对账数据
        email_config: 邮件配置
    
    Returns:
        dict: 包含发送状态的字典
    """
    try:
        service = ReconciliationStatementService()
        return service.send_statement_email(
            customer_data=customer_data,
            reconciliation_data=reconciliation_data,
            email_config=email_config
        )
    except Exception as e:
        return {"success": False, "error": str(e)}

# 完整功能的快速访问接口（如果可用）
if FULL_FEATURES_AVAILABLE:
    def create_reconciliation_service(config=None):
        """创建对账服务实例"""
        return ReconciliationService(config)

    def create_ai_analyzer(config=None):
        """创建AI分析器实例"""
        return AIReconciliationAnalyzer(config)

    def create_reminder_engine(config=None):
        """创建提醒引擎实例"""
        return ReminderEngine(config)

# 模块初始化
def initialize_module():
    """初始化模块"""
    try:
        # 设置日志
        setup_logging()
        
        # 验证配置
        errors = validate_statement_config()
        if errors:
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f"配置验证发现问题: {errors}")
        
        return True
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"模块初始化失败: {str(e)}")
        return False

# 自动初始化
_initialized = initialize_module()

def get_module_info():
    """获取模块信息"""
    return {
        "name": "智能对账模块",
        "version": __version__,
        "author": __author__,
        "initialized": _initialized,
        "full_features_available": FULL_FEATURES_AVAILABLE,
        "core_features": [
            "企业对账函生成",
            "Word模板处理", 
            "邮件发送",
            "文档预览",
            "批量处理"
        ],
        "additional_features": [
            "AI风险分析",
            "智能提醒",
            "多格式报表",
            "自动对账"
        ] if FULL_FEATURES_AVAILABLE else []
    }