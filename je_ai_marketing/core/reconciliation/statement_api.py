"""
企业对账函API接口
简化版本，专注于对账函的生成、预览和发送
"""
from flask import Blueprint, request, jsonify, send_file
from datetime import datetime
import os
import logging
from typing import Dict, Any

from .statement_letter_generator import StatementLetterService

logger = logging.getLogger(__name__)

# 创建蓝图
statement_bp = Blueprint('statement', __name__, url_prefix='/api/statement')

# 初始化服务
statement_service = StatementLetterService()


@statement_bp.route('/generate', methods=['POST'])
def generate_statement_letter():
    """
    生成企业对账函
    
    请求参数:
    {
        "customer_code": "客户编码",
        "period_start": "2024-01-01",
        "period_end": "2024-01-31"
    }
    """
    try:
        data = request.get_json()
        
        # 验证必需参数
        required_fields = ['customer_code', 'period_start', 'period_end']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    "success": False,
                    "error": f"缺少必需参数: {field}"
                }), 400
        
        customer_code = data['customer_code']
        period_start = data['period_start']
        period_end = data['period_end']
        
        # 创建并预览对账函
        result = statement_service.create_and_preview_statement(
            customer_code, period_start, period_end
        )
        
        if result["success"]:
            return jsonify({
                "success": True,
                "message": "对账函生成成功",
                "data": {
                    "file_path": result["generate_result"]["file_path"],
                    "filename": result["generate_result"]["filename"],
                    "customer_name": result["customer_data"]["customer_name"],
                    "total_amount": result["summary"]["total_outstanding"],
                    "preview_available": True,
                    "generated_at": result["generate_result"]["generated_at"]
                }
            }), 200
        else:
            return jsonify({
                "success": False,
                "error": result.get("error", "生成对账函失败")
            }), 500
            
    except Exception as e:
        logger.error(f"生成对账函API错误: {str(e)}")
        return jsonify({
            "success": False,
            "error": "服务器内部错误"
        }), 500


@statement_bp.route('/preview', methods=['POST'])
def preview_statement_letter():
    """
    预览企业对账函
    
    请求参数:
    {
        "file_path": "文件路径"
    }
    """
    try:
        data = request.get_json()
        
        if 'file_path' not in data:
            return jsonify({
                "success": False,
                "error": "缺少文件路径参数"
            }), 400
        
        file_path = data['file_path']
        
        # 预览对账函
        result = statement_service.generator.preview_statement_letter(file_path)
        
        if result["success"]:
            return jsonify({
                "success": True,
                "message": "预览获取成功",
                "data": result
            }), 200
        else:
            return jsonify({
                "success": False,
                "error": result.get("error", "预览失败")
            }), 500
            
    except Exception as e:
        logger.error(f"预览对账函API错误: {str(e)}")
        return jsonify({
            "success": False,
            "error": "服务器内部错误"
        }), 500


@statement_bp.route('/download', methods=['GET'])
def download_statement_letter():
    """
    下载企业对账函
    
    查询参数:
    ?file_path=文件路径
    """
    try:
        file_path = request.args.get('file_path')
        
        if not file_path:
            return jsonify({
                "success": False,
                "error": "缺少文件路径参数"
            }), 400
        
        if not os.path.exists(file_path):
            return jsonify({
                "success": False,
                "error": "文件不存在"
            }), 404
        
        filename = os.path.basename(file_path)
        
        return send_file(
            file_path,
            as_attachment=True,
            download_name=filename,
            mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        )
        
    except Exception as e:
        logger.error(f"下载对账函API错误: {str(e)}")
        return jsonify({
            "success": False,
            "error": "服务器内部错误"
        }), 500


@statement_bp.route('/send', methods=['POST'])
def send_statement_letter():
    """
    发送企业对账函
    
    请求参数:
    {
        "file_path": "文件路径",
        "customer_code": "客户编码",
        "recipient_email": "收件人邮箱(可选，默认使用客户邮箱)"
    }
    """
    try:
        data = request.get_json()
        
        # 验证必需参数
        required_fields = ['file_path', 'customer_code']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    "success": False,
                    "error": f"缺少必需参数: {field}"
                }), 400
        
        file_path = data['file_path']
        customer_code = data['customer_code']
        
        # 获取客户数据
        customer_result = statement_service.generator.get_customer_reconciliation_data(
            customer_code, "", ""
        )
        
        if not customer_result["success"]:
            return jsonify({
                "success": False,
                "error": "获取客户信息失败"
            }), 500
        
        customer_data = customer_result["data"]["customer_info"]
        
        # 如果指定了收件人邮箱，则覆盖客户邮箱
        if 'recipient_email' in data:
            customer_data['contact_email'] = data['recipient_email']
        
        # 发送对账函
        result = statement_service.send_statement_letter(file_path, customer_data)
        
        if result["success"]:
            return jsonify({
                "success": True,
                "message": "对账函发送成功",
                "data": result
            }), 200
        else:
            return jsonify({
                "success": False,
                "error": result.get("error", "发送对账函失败")
            }), 500
            
    except Exception as e:
        logger.error(f"发送对账函API错误: {str(e)}")
        return jsonify({
            "success": False,
            "error": "服务器内部错误"
        }), 500


@statement_bp.route('/customers', methods=['GET'])
def get_customers():
    """
    获取客户列表
    
    查询参数:
    ?search=搜索关键词(可选)
    """
    try:
        search = request.args.get('search', '')
        
        # 这里应该从实际的数据库或API获取客户列表
        # 现在返回模拟数据
        mock_customers = [
            {
                "customer_code": "CUST001",
                "customer_name": "测试客户有限公司",
                "contact_email": "customer1@example.com",
                "contact_person": "张经理",
                "outstanding_amount": 50000.00
            },
            {
                "customer_code": "CUST002", 
                "customer_name": "示例企业集团",
                "contact_email": "customer2@example.com",
                "contact_person": "李总监",
                "outstanding_amount": 75000.00
            },
            {
                "customer_code": "CUST003",
                "customer_name": "样本科技股份",
                "contact_email": "customer3@example.com", 
                "contact_person": "王主管",
                "outstanding_amount": 30000.00
            }
        ]
        
        # 如果有搜索关键词，进行过滤
        if search:
            filtered_customers = []
            for customer in mock_customers:
                if (search.lower() in customer['customer_name'].lower() or 
                    search.lower() in customer['customer_code'].lower()):
                    filtered_customers.append(customer)
            mock_customers = filtered_customers
        
        return jsonify({
            "success": True,
            "message": "获取客户列表成功",
            "data": {
                "customers": mock_customers,
                "total": len(mock_customers)
            }
        }), 200
        
    except Exception as e:
        logger.error(f"获取客户列表API错误: {str(e)}")
        return jsonify({
            "success": False,
            "error": "服务器内部错误"
        }), 500


@statement_bp.route('/customer/<customer_code>/summary', methods=['GET'])
def get_customer_summary(customer_code: str):
    """
    获取客户对账汇总信息
    
    路径参数:
    customer_code: 客户编码
    
    查询参数:
    ?period_start=开始日期&period_end=结束日期
    """
    try:
        period_start = request.args.get('period_start', '')
        period_end = request.args.get('period_end', '')
        
        # 获取客户对账数据
        result = statement_service.generator.get_customer_reconciliation_data(
            customer_code, period_start, period_end
        )
        
        if result["success"]:
            return jsonify({
                "success": True,
                "message": "获取客户汇总信息成功",
                "data": {
                    "customer_info": result["data"]["customer_info"],
                    "summary": result["data"]["summary"],
                    "reconciliation_count": len(result["data"]["reconciliation_data"])
                }
            }), 200
        else:
            return jsonify({
                "success": False,
                "error": result.get("error", "获取客户信息失败")
            }), 500
            
    except Exception as e:
        logger.error(f"获取客户汇总API错误: {str(e)}")
        return jsonify({
            "success": False,
            "error": "服务器内部错误"
        }), 500


@statement_bp.route('/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    return jsonify({
        "success": True,
        "message": "企业对账函服务运行正常",
        "timestamp": datetime.now().isoformat(),
        "service": "statement_letter_service"
    }), 200


# 错误处理
@statement_bp.errorhandler(404)
def not_found(error):
    return jsonify({
        "success": False,
        "error": "接口不存在"
    }), 404


@statement_bp.errorhandler(405)
def method_not_allowed(error):
    return jsonify({
        "success": False,
        "error": "请求方法不允许"
    }), 405


@statement_bp.errorhandler(500)
def internal_error(error):
    return jsonify({
        "success": False,
        "error": "服务器内部错误"
    }), 500