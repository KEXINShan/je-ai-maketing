"""
企业对账函使用示例
演示如何使用简化的对账函功能
"""
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

# 添加项目路径
current_dir = Path(__file__).parent
sys.path.append(str(current_dir))

from statement_letter_generator import StatementLetterService
from statement_config import config, setup_logging


def example_basic_usage():
    """基本使用示例"""
    print("=== 企业对账函基本使用示例 ===\n")
    
    # 设置日志
    setup_logging()
    
    # 初始化服务
    service = StatementLetterService(config.get_all_config())
    
    # 示例参数
    customer_code = "CUST001"
    period_start = "2024-01-01"
    period_end = "2024-01-31"
    
    print(f"客户编码: {customer_code}")
    print(f"对账期间: {period_start} 至 {period_end}\n")
    
    # 1. 创建并预览对账函
    print("1. 创建并预览对账函...")
    result = service.create_and_preview_statement(customer_code, period_start, period_end)
    
    if result["success"]:
        print("✓ 对账函创建成功")
        print(f"  文件路径: {result['generate_result']['file_path']}")
        print(f"  客户名称: {result['customer_data']['customer_name']}")
        print(f"  欠款总额: ¥{result['summary']['total_outstanding']:,.2f}")
        print(f"  生成时间: {result['generate_result']['generated_at']}")
        
        # 预览信息
        if result['preview_result']['success']:
            print("✓ 预览信息获取成功")
            if result['preview_result']['preview_type'] == 'content':
                content = result['preview_result']['content']
                print(f"  文档段落数: {len(content['paragraphs'])}")
                print(f"  文档表格数: {len(content['tables'])}")
            print(f"  文件大小: {result['preview_result']['file_size']} 字节")
        
        # 2. 发送对账函（可选）
        print("\n2. 发送对账函...")
        send_result = service.send_statement_letter(
            result['generate_result']['file_path'],
            result['customer_data']
        )
        
        if send_result["success"]:
            print("✓ 对账函发送成功")
            print(f"  收件人: {send_result['recipient']}")
            print(f"  发送时间: {send_result['sent_at']}")
        else:
            print(f"✗ 对账函发送失败: {send_result['error']}")
    else:
        print(f"✗ 对账函创建失败: {result['error']}")


def example_batch_processing():
    """批量处理示例"""
    print("\n=== 批量处理示例 ===\n")
    
    service = StatementLetterService(config.get_all_config())
    
    # 模拟多个客户
    customers = [
        {"code": "CUST001", "name": "测试客户有限公司"},
        {"code": "CUST002", "name": "示例企业集团"},
        {"code": "CUST003", "name": "样本科技股份"}
    ]
    
    period_start = "2024-01-01"
    period_end = "2024-01-31"
    
    results = []
    
    print(f"批量处理 {len(customers)} 个客户的对账函...")
    
    for i, customer in enumerate(customers, 1):
        print(f"\n处理客户 {i}/{len(customers)}: {customer['name']}")
        
        result = service.create_and_preview_statement(
            customer['code'], period_start, period_end
        )
        
        if result["success"]:
            print(f"✓ {customer['name']} - 对账函生成成功")
            results.append({
                "customer": customer,
                "result": result,
                "status": "success"
            })
        else:
            print(f"✗ {customer['name']} - 生成失败: {result['error']}")
            results.append({
                "customer": customer,
                "result": result,
                "status": "failed"
            })
    
    # 汇总结果
    success_count = sum(1 for r in results if r["status"] == "success")
    failed_count = len(results) - success_count
    
    print(f"\n批量处理完成:")
    print(f"  成功: {success_count} 个")
    print(f"  失败: {failed_count} 个")
    
    if success_count > 0:
        total_amount = sum(
            r["result"]["summary"]["total_outstanding"] 
            for r in results if r["status"] == "success"
        )
        print(f"  总欠款金额: ¥{total_amount:,.2f}")


def example_custom_template():
    """自定义模板示例"""
    print("\n=== 自定义模板示例 ===\n")
    
    # 自定义配置
    custom_config = config.get_all_config()
    custom_config['template']['font_name'] = 'Microsoft YaHei'
    custom_config['template']['font_size'] = 14
    
    service = StatementLetterService(custom_config)
    
    print("使用自定义配置:")
    print(f"  字体: {custom_config['template']['font_name']}")
    print(f"  字号: {custom_config['template']['font_size']}")
    
    # 生成对账函
    result = service.create_and_preview_statement("CUST001", "2024-01-01", "2024-01-31")
    
    if result["success"]:
        print("✓ 使用自定义配置生成成功")
        print(f"  文件: {result['generate_result']['filename']}")
    else:
        print(f"✗ 生成失败: {result['error']}")


def example_error_handling():
    """错误处理示例"""
    print("\n=== 错误处理示例 ===\n")
    
    service = StatementLetterService()
    
    # 1. 无效客户编码
    print("1. 测试无效客户编码...")
    result = service.create_and_preview_statement("INVALID_CODE", "2024-01-01", "2024-01-31")
    print(f"结果: {'成功' if result['success'] else '失败 - ' + result['error']}")
    
    # 2. 无效日期格式
    print("\n2. 测试无效日期格式...")
    result = service.create_and_preview_statement("CUST001", "invalid-date", "2024-01-31")
    print(f"结果: {'成功' if result['success'] else '失败 - ' + result['error']}")
    
    # 3. 发送到无效邮箱
    print("\n3. 测试发送到无效邮箱...")
    # 首先生成一个对账函
    gen_result = service.create_and_preview_statement("CUST001", "2024-01-01", "2024-01-31")
    if gen_result["success"]:
        # 修改邮箱为无效地址
        customer_data = gen_result["customer_data"].copy()
        customer_data["contact_email"] = "invalid-email"
        
        send_result = service.send_statement_letter(
            gen_result['generate_result']['file_path'],
            customer_data
        )
        print(f"结果: {'成功' if send_result['success'] else '失败 - ' + send_result['error']}")


def example_file_management():
    """文件管理示例"""
    print("\n=== 文件管理示例 ===\n")
    
    service = StatementLetterService()
    
    # 获取输出目录
    output_dir = config.get_template_config()["output_dir"]
    print(f"输出目录: {output_dir}")
    
    # 生成几个对账函
    customers = ["CUST001", "CUST002"]
    generated_files = []
    
    for customer_code in customers:
        result = service.create_and_preview_statement(customer_code, "2024-01-01", "2024-01-31")
        if result["success"]:
            generated_files.append(result['generate_result']['file_path'])
    
    print(f"\n生成了 {len(generated_files)} 个文件:")
    for file_path in generated_files:
        file_size = os.path.getsize(file_path)
        file_time = datetime.fromtimestamp(os.path.getmtime(file_path))
        print(f"  {os.path.basename(file_path)} - {file_size} 字节 - {file_time}")
    
    # 清理示例（注意：这会删除文件）
    print(f"\n清理生成的示例文件...")
    for file_path in generated_files:
        try:
            os.remove(file_path)
            print(f"✓ 已删除: {os.path.basename(file_path)}")
        except Exception as e:
            print(f"✗ 删除失败: {os.path.basename(file_path)} - {str(e)}")


def main():
    """主函数"""
    print("企业对账函功能演示")
    print("=" * 50)
    
    try:
        # 基本使用
        example_basic_usage()
        
        # 批量处理
        example_batch_processing()
        
        # 自定义模板
        example_custom_template()
        
        # 错误处理
        example_error_handling()
        
        # 文件管理
        example_file_management()
        
        print("\n" + "=" * 50)
        print("演示完成！")
        
    except Exception as e:
        print(f"\n演示过程中发生错误: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()