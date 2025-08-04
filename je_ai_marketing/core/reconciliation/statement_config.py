"""
企业对账函配置文件
简化版本，专注于对账函功能的配置
"""
import os
from pathlib import Path
from typing import Dict, Any


class StatementConfig:
    """企业对账函配置类"""
    
    def __init__(self):
        self.base_dir = Path(__file__).parent
        self.project_root = self.base_dir.parent.parent.parent
        
    def get_template_config(self) -> Dict[str, Any]:
        """获取模板配置"""
        return {
            "template_name": "企业对账函.docx",
            "template_path": "templates/企业对账函.docx",
            "output_dir": "output/statements",
            "backup_dir": "output/backup",
            "font_name": "SimSun",
            "font_size": 12,
            "table_font_size": 10
        }
    
    def get_email_config(self) -> Dict[str, Any]:
        """获取邮件配置"""
        return {
            "smtp_server": os.getenv("SMTP_SERVER", "smtp.example.com"),
            "smtp_port": int(os.getenv("SMTP_PORT", "587")),
            "sender_email": os.getenv("SENDER_EMAIL", "finance@company.com"),
            "sender_password": os.getenv("SENDER_PASSWORD", "password"),
            "use_tls": os.getenv("USE_TLS", "true").lower() == "true",
            "company_name": os.getenv("COMPANY_NAME", "宁波捷创技术股份有限公司"),
            "company_address": os.getenv("COMPANY_ADDRESS", "浙江省宁波市鄞州区新晖路185号宁波高新技术产业园6号楼"),
            "company_phone": os.getenv("COMPANY_PHONE", "(0574) 87861208"),
            "company_fax": os.getenv("COMPANY_FAX", "(0574) 87861200")
        }
    
    def get_api_config(self) -> Dict[str, Any]:
        """获取API配置"""
        return {
            "base_url": os.getenv("API_BASE_URL", "http://localhost:8000"),
            "timeout": int(os.getenv("API_TIMEOUT", "30")),
            "retry_times": int(os.getenv("API_RETRY_TIMES", "3")),
            "retry_delay": int(os.getenv("API_RETRY_DELAY", "1"))
        }
    
    def get_logging_config(self) -> Dict[str, Any]:
        """获取日志配置"""
        log_dir = self.base_dir / "logs"
        log_dir.mkdir(exist_ok=True)
        
        return {
            "version": 1,
            "disable_existing_loggers": False,
            "formatters": {
                "standard": {
                    "format": "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
                },
                "detailed": {
                    "format": "%(asctime)s [%(levelname)s] %(name)s [%(filename)s:%(lineno)d]: %(message)s"
                }
            },
            "handlers": {
                "console": {
                    "level": "INFO",
                    "class": "logging.StreamHandler",
                    "formatter": "standard"
                },
                "file": {
                    "level": "DEBUG",
                    "class": "logging.handlers.RotatingFileHandler",
                    "filename": str(log_dir / "statement_service.log"),
                    "maxBytes": 10485760,  # 10MB
                    "backupCount": 5,
                    "formatter": "detailed"
                },
                "error_file": {
                    "level": "ERROR",
                    "class": "logging.handlers.RotatingFileHandler",
                    "filename": str(log_dir / "statement_errors.log"),
                    "maxBytes": 10485760,  # 10MB
                    "backupCount": 3,
                    "formatter": "detailed"
                }
            },
            "loggers": {
                "": {  # root logger
                    "handlers": ["console", "file"],
                    "level": "DEBUG",
                    "propagate": False
                },
                "statement_letter_generator": {
                    "handlers": ["console", "file", "error_file"],
                    "level": "DEBUG",
                    "propagate": False
                },
                "statement_api": {
                    "handlers": ["console", "file", "error_file"],
                    "level": "DEBUG",
                    "propagate": False
                }
            }
        }
    
    def get_security_config(self) -> Dict[str, Any]:
        """获取安全配置"""
        return {
            "max_file_size": int(os.getenv("MAX_FILE_SIZE", "10485760")),  # 10MB
            "allowed_file_types": [".docx"],
            "max_email_recipients": int(os.getenv("MAX_EMAIL_RECIPIENTS", "10")),
            "rate_limit": {
                "requests_per_minute": int(os.getenv("RATE_LIMIT_RPM", "60")),
                "requests_per_hour": int(os.getenv("RATE_LIMIT_RPH", "1000"))
            }
        }
    
    def get_business_config(self) -> Dict[str, Any]:
        """获取业务配置"""
        return {
            "default_currency": "CNY",
            "decimal_places": 2,
            "date_format": "%Y-%m-%d",
            "datetime_format": "%Y-%m-%d %H:%M:%S",
            "statement_validity_days": int(os.getenv("STATEMENT_VALIDITY_DAYS", "30")),
            "auto_cleanup_days": int(os.getenv("AUTO_CLEANUP_DAYS", "90")),
            "default_reminder_days": [7, 3, 1],  # 到期前提醒天数
            "overdue_reminder_days": [1, 7, 15, 30]  # 逾期后提醒天数
        }
    
    def get_all_config(self) -> Dict[str, Any]:
        """获取所有配置"""
        return {
            "template": self.get_template_config(),
            "email": self.get_email_config(),
            "api": self.get_api_config(),
            "logging": self.get_logging_config(),
            "security": self.get_security_config(),
            "business": self.get_business_config()
        }


# 全局配置实例
config = StatementConfig()

# 导出常用配置
TEMPLATE_CONFIG = config.get_template_config()
EMAIL_CONFIG = config.get_email_config()
API_CONFIG = config.get_api_config()
SECURITY_CONFIG = config.get_security_config()
BUSINESS_CONFIG = config.get_business_config()


def setup_logging():
    """设置日志配置"""
    import logging.config
    logging_config = config.get_logging_config()
    logging.config.dictConfig(logging_config)


def validate_config():
    """验证配置有效性"""
    errors = []
    
    # 验证模板文件
    template_path = TEMPLATE_CONFIG["template_path"]
    if not os.path.exists(template_path):
        errors.append(f"模板文件不存在: {template_path}")
    
    # 验证邮件配置
    email_config = EMAIL_CONFIG
    required_email_fields = ["smtp_server", "sender_email", "sender_password"]
    for field in required_email_fields:
        if not email_config.get(field):
            errors.append(f"邮件配置缺少必需字段: {field}")
    
    # 验证目录权限
    output_dir = TEMPLATE_CONFIG["output_dir"]
    try:
        os.makedirs(output_dir, exist_ok=True)
        # 测试写入权限
        test_file = os.path.join(output_dir, "test_write.tmp")
        with open(test_file, "w") as f:
            f.write("test")
        os.remove(test_file)
    except Exception as e:
        errors.append(f"输出目录权限错误: {str(e)}")
    
    return errors


if __name__ == "__main__":
    # 配置验证
    setup_logging()
    errors = validate_config()
    
    if errors:
        print("配置验证失败:")
        for error in errors:
            print(f"  - {error}")
    else:
        print("配置验证通过")
        
    # 打印配置信息
    print("\n当前配置:")
    all_config = config.get_all_config()
    for section, section_config in all_config.items():
        print(f"\n[{section.upper()}]")
        for key, value in section_config.items():
            if "password" in key.lower():
                print(f"  {key}: ***")
            else:
                print(f"  {key}: {value}")