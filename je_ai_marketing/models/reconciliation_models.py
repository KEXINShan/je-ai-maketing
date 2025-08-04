"""
对账相关数据模型
"""
from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship


class CustomerAccount(SQLModel, table=True):
    """客户账户信息表"""
    __tablename__ = "customer_account"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    customer_code: str = Field(max_length=10, unique=True, description="客户编号")
    customer_name: str = Field(max_length=100, description="客户名称")
    
    # 账期设置
    credit_days: int = Field(default=30, description="信用账期天数")
    credit_limit: Decimal = Field(decimal_places=2, description="信用额度")
    
    # 联系信息
    contact_person: Optional[str] = Field(default=None, max_length=50, description="主要联系人")
    contact_email: Optional[str] = Field(default=None, max_length=100, description="联系邮箱")
    contact_phone: Optional[str] = Field(default=None, max_length=50, description="联系电话")
    
    # 财务联系人
    finance_contact: Optional[str] = Field(default=None, max_length=50, description="财务联系人")
    finance_email: Optional[str] = Field(default=None, max_length=100, description="财务邮箱")
    finance_phone: Optional[str] = Field(default=None, max_length=50, description="财务电话")
    
    # 对账设置
    auto_send_statement: bool = Field(default=True, description="自动发送对账单")
    statement_frequency: str = Field(default="monthly", max_length=20, description="对账频率")  # weekly, monthly, quarterly
    preferred_send_day: int = Field(default=1, description="首选发送日期")
    
    # 催款设置
    reminder_enabled: bool = Field(default=True, description="启用催款提醒")
    reminder_days: str = Field(default="7,15,30", max_length=50, description="催款提醒天数")
    escalation_enabled: bool = Field(default=True, description="启用升级催款")
    
    # 客户特征 - 用于AI分析
    payment_behavior_score: Decimal = Field(default=100, decimal_places=2, description="付款行为评分")
    historical_delay_days: Decimal = Field(default=0, decimal_places=2, description="历史平均延迟天数")
    dispute_frequency: Decimal = Field(default=0, decimal_places=2, description="争议频率")
    
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)


class ReconciliationStatement(SQLModel, table=True):
    """对账单表"""
    __tablename__ = "reconciliation_statement"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    statement_no: str = Field(max_length=50, unique=True, description="对账单号")
    customer_code: str = Field(max_length=10, description="客户编号")
    customer_name: str = Field(max_length=100, description="客户名称")
    
    # 对账期间
    period_start: datetime = Field(description="对账开始日期")
    period_end: datetime = Field(description="对账结束日期")
    
    # 金额汇总
    total_receivable: Decimal = Field(decimal_places=2, description="应收总额")
    total_invoiced: Decimal = Field(decimal_places=2, description="已开票总额")
    total_received: Decimal = Field(decimal_places=2, description="已收款总额")
    total_outstanding: Decimal = Field(decimal_places=2, description="未收总额")
    
    # 状态和处理信息
    status: str = Field(max_length=20, description="对账单状态")  # draft, sent, confirmed, disputed, closed
    send_method: str = Field(max_length=20, description="发送方式")  # email, manual, system
    sent_by: Optional[str] = Field(default=None, max_length=50, description="发送人")
    sent_at: Optional[datetime] = Field(default=None, description="发送时间")
    
    # 确认信息
    confirmed_by: Optional[str] = Field(default=None, max_length=50, description="确认人")
    confirmed_at: Optional[datetime] = Field(default=None, description="确认时间")
    customer_feedback: Optional[str] = Field(default=None, description="客户反馈")
    
    # AI生成的内容
    ai_generated_content: Optional[str] = Field(default=None, description="AI生成的对账说明")
    risk_assessment: Optional[str] = Field(default=None, description="风险评估")
    
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)


class ReconciliationDetail(SQLModel, table=True):
    """对账明细表"""
    __tablename__ = "reconciliation_detail"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    statement_id: int = Field(foreign_key="reconciliation_statement.id", description="对账单ID")
    order_guid: str = Field(max_length=50, description="订单GUID")
    
    # 订单基本信息
    order_no: str = Field(max_length=20, description="订单号")
    contract_no: Optional[str] = Field(default=None, max_length=100, description="合同号")
    product_name: str = Field(max_length=100, description="产品名称")
    product_model: str = Field(max_length=200, description="产品型号")
    
    # 数量和金额
    quantity: Decimal = Field(decimal_places=6, description="数量")
    unit_price: Decimal = Field(decimal_places=6, description="单价")
    total_amount: Decimal = Field(decimal_places=2, description="总金额")
    
    # 开票和收款信息
    invoiced_amount: Decimal = Field(default=0, decimal_places=2, description="已开票金额")
    received_amount: Decimal = Field(default=0, decimal_places=2, description="已收款金额")
    outstanding_amount: Decimal = Field(decimal_places=2, description="未收金额")
    
    # 时间信息
    order_date: datetime = Field(description="订单日期")
    delivery_date: datetime = Field(description="交货日期")
    due_date: datetime = Field(description="应付日期")
    
    # 状态
    payment_status: str = Field(max_length=20, description="付款状态")
    overdue_days: int = Field(default=0, description="逾期天数")
    
    # 备注
    remarks: Optional[str] = Field(default=None, description="备注")
    
    created_at: datetime = Field(default_factory=datetime.now)


class ReconciliationTemplate(SQLModel, table=True):
    """对账单模板表"""
    __tablename__ = "reconciliation_template"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    template_name: str = Field(max_length=100, description="模板名称")
    template_type: str = Field(max_length=20, description="模板类型")  # standard, custom, ai_generated
    
    # 模板内容
    subject_template: str = Field(description="邮件主题模板")
    content_template: str = Field(description="邮件内容模板")
    attachment_format: str = Field(max_length=20, description="附件格式")  # pdf, excel, word
    
    # 使用条件
    customer_type: Optional[str] = Field(default=None, max_length=50, description="适用客户类型")
    amount_range_min: Optional[Decimal] = Field(default=None, decimal_places=2, description="金额范围最小值")
    amount_range_max: Optional[Decimal] = Field(default=None, decimal_places=2, description="金额范围最大值")
    
    # 状态
    is_active: bool = Field(default=True, description="是否启用")
    is_default: bool = Field(default=False, description="是否默认模板")
    
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)