"""
智能对账模块配置
"""
from typing import Dict, Any, List
from decimal import Decimal
from dataclasses import dataclass


@dataclass
class ReconciliationConfig:
    """对账配置"""
    
    # API配置
    ORDER_API_URL: str = "http://124.70.217.98:32708/api/orderprocess/query"
    API_TIMEOUT: int = 30
    API_RETRY_COUNT: int = 3
    API_RETRY_DELAY: int = 5
    
    # 对账单配置
    STATEMENT_FREQUENCY: str = "monthly"  # monthly, weekly, daily
    AUTO_GENERATE_ENABLED: bool = True
    AUTO_SEND_ENABLED: bool = True
    STATEMENT_TEMPLATE_PATH: str = "templates/reconciliation"
    
    # 文档生成配置
    DOCUMENT_OUTPUT_PATH: str = "output/reconciliation"
    SUPPORTED_FORMATS: List[str] = ["excel", "pdf", "word"]
    DEFAULT_FORMAT: str = "excel"
    
    # 邮件配置
    SMTP_SERVER: str = "smtp.example.com"
    SMTP_PORT: int = 587
    SMTP_USERNAME: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_USE_TLS: bool = True
    EMAIL_FROM: str = "reconciliation@company.com"
    EMAIL_SUBJECT_TEMPLATE: str = "对账单 - {customer_name} - {period}"
    
    # 企业对账函邮件配置
    STATEMENT_EMAIL_ENABLED: bool = True
    STATEMENT_EMAIL_SUBJECT: str = "企业对账函 - {customer_name}"
    STATEMENT_EMAIL_TEMPLATE: str = "default"
    STATEMENT_EMAIL_AUTO_SEND: bool = False
    
    # 短信配置
    SMS_API_URL: str = ""
    SMS_API_KEY: str = ""
    SMS_TEMPLATE_ID: str = ""
    
    # 微信配置
    WECHAT_APP_ID: str = ""
    WECHAT_APP_SECRET: str = ""
    WECHAT_TEMPLATE_ID: str = ""
    
    # 风险评估配置
    RISK_AMOUNT_THRESHOLD: Decimal = Decimal("50000.00")  # 金额风险阈值
    RISK_OVERDUE_THRESHOLD: int = 30  # 逾期天数风险阈值
    RISK_PAYMENT_RATIO_THRESHOLD: Decimal = Decimal("0.8")  # 付款比例风险阈值
    
    # 提醒配置
    REMINDER_ENABLED: bool = True
    REMINDER_INTERVALS: Dict[str, int] = {
        "gentle": 7,      # 温和提醒间隔（天）
        "formal": 3,      # 正式提醒间隔（天）
        "urgent": 1,      # 紧急提醒间隔（天）
        "escalated": 1    # 升级提醒间隔（天）
    }
    
    # 提醒策略配置
    REMINDER_STRATEGIES: Dict[str, Dict[str, Any]] = {
        "gentle": {
            "overdue_days_min": 1,
            "overdue_days_max": 15,
            "channels": ["email"],
            "priority": "low",
            "escalate_after_days": 15
        },
        "formal": {
            "overdue_days_min": 16,
            "overdue_days_max": 30,
            "channels": ["email", "sms"],
            "priority": "medium",
            "escalate_after_days": 30
        },
        "urgent": {
            "overdue_days_min": 31,
            "overdue_days_max": 60,
            "channels": ["email", "sms", "phone"],
            "priority": "high",
            "escalate_after_days": 60
        },
        "escalated": {
            "overdue_days_min": 61,
            "overdue_days_max": 999,
            "channels": ["email", "sms", "phone", "wechat"],
            "priority": "critical",
            "escalate_after_days": None
        }
    }
    
    # AI分析配置
    AI_ENABLED: bool = True
    AI_MODEL_NAME: str = "gpt-3.5-turbo"
    AI_MAX_TOKENS: int = 1000
    AI_TEMPERATURE: float = 0.7
    
    # 客户行为分析配置
    BEHAVIOR_ANALYSIS_PERIOD_DAYS: int = 365  # 分析周期（天）
    MIN_ORDERS_FOR_ANALYSIS: int = 3  # 最少订单数量才进行分析
    
    # 数据库配置
    DATABASE_URL: str = "sqlite:///reconciliation.db"
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20
    
    # 缓存配置
    CACHE_ENABLED: bool = True
    CACHE_TTL: int = 3600  # 缓存过期时间（秒）
    CACHE_PREFIX: str = "reconciliation:"
    
    # 日志配置
    LOG_LEVEL: str = "INFO"
    LOG_FILE_PATH: str = "logs/reconciliation.log"
    LOG_MAX_SIZE: int = 10 * 1024 * 1024  # 10MB
    LOG_BACKUP_COUNT: int = 5
    
    # 安全配置
    ENCRYPT_SENSITIVE_DATA: bool = True
    ENCRYPTION_KEY: str = ""
    
    # 性能配置
    BATCH_SIZE: int = 100  # 批处理大小
    MAX_CONCURRENT_TASKS: int = 5  # 最大并发任务数
    TASK_TIMEOUT: int = 300  # 任务超时时间（秒）
    
    # 文件存储配置
    FILE_STORAGE_TYPE: str = "local"  # local, s3, oss
    FILE_STORAGE_PATH: str = "storage/reconciliation"
    FILE_MAX_SIZE: int = 50 * 1024 * 1024  # 50MB
    
    # 通知配置
    NOTIFICATION_ENABLED: bool = True
    NOTIFICATION_CHANNELS: List[str] = ["email", "sms"]
    NOTIFICATION_TEMPLATES: Dict[str, str] = {
        "statement_generated": "对账单已生成",
        "statement_sent": "对账单已发送",
        "payment_reminder": "付款提醒",
        "payment_overdue": "付款逾期提醒"
    }


# 默认配置实例
default_config = ReconciliationConfig()


# 环境配置映射
ENVIRONMENT_CONFIGS = {
    "development": {
        "DATABASE_URL": "sqlite:///reconciliation_dev.db",
        "LOG_LEVEL": "DEBUG",
        "AUTO_SEND_ENABLED": False,
        "CACHE_ENABLED": False
    },
    "testing": {
        "DATABASE_URL": "sqlite:///reconciliation_test.db",
        "LOG_LEVEL": "DEBUG",
        "AUTO_SEND_ENABLED": False,
        "CACHE_ENABLED": False,
        "AI_ENABLED": False
    },
    "production": {
        "DATABASE_URL": "postgresql://user:password@localhost/reconciliation",
        "LOG_LEVEL": "INFO",
        "AUTO_SEND_ENABLED": True,
        "CACHE_ENABLED": True,
        "AI_ENABLED": True
    }
}


def get_config(environment: str = "development") -> ReconciliationConfig:
    """
    获取指定环境的配置
    """
    config = ReconciliationConfig()
    
    # 应用环境特定配置
    if environment in ENVIRONMENT_CONFIGS:
        env_config = ENVIRONMENT_CONFIGS[environment]
        for key, value in env_config.items():
            if hasattr(config, key):
                setattr(config, key, value)
    
    return config


# 配置验证
def validate_config(config: ReconciliationConfig) -> List[str]:
    """
    验证配置的有效性
    """
    errors = []
    
    # 验证必需的配置项
    if not config.ORDER_API_URL:
        errors.append("ORDER_API_URL不能为空")
    
    if config.AUTO_SEND_ENABLED:
        if not config.SMTP_SERVER:
            errors.append("启用自动发送时，SMTP_SERVER不能为空")
        if not config.EMAIL_FROM:
            errors.append("启用自动发送时，EMAIL_FROM不能为空")
    
    if config.AI_ENABLED:
        if not config.AI_MODEL_NAME:
            errors.append("启用AI功能时，AI_MODEL_NAME不能为空")
    
    # 验证数值范围
    if config.API_TIMEOUT <= 0:
        errors.append("API_TIMEOUT必须大于0")
    
    if config.BATCH_SIZE <= 0:
        errors.append("BATCH_SIZE必须大于0")
    
    if config.RISK_AMOUNT_THRESHOLD < 0:
        errors.append("RISK_AMOUNT_THRESHOLD不能为负数")
    
    return errors


# 配置更新函数
def update_config(config: ReconciliationConfig, updates: Dict[str, Any]) -> ReconciliationConfig:
    """
    更新配置
    """
    for key, value in updates.items():
        if hasattr(config, key):
            setattr(config, key, value)
    
    return config