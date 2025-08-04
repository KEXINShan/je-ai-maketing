"""
订单处理相关数据模型
"""
from datetime import datetime
from decimal import Decimal
from typing import Optional
from sqlmodel import SQLModel, Field


class OrderProcess(SQLModel, table=True):
    """订单处理表 - 对应外部API数据结构"""
    __tablename__ = "order_process"
    
    # 主键和基础信息
    guid: str = Field(primary_key=True, max_length=50, description="全局唯一标识符")
    p_guid: Optional[str] = Field(default=None, max_length=50, description="父表guid值")
    iid: int = Field(description="行号")
    nid: str = Field(max_length=20, description="单据编码")
    bid: str = Field(max_length=20, description="单据编号")
    p_bid: Optional[str] = Field(default=None, max_length=20, description="父单据编号")
    
    # 公司和人员信息
    cid: str = Field(max_length=10, description="所属公司编码")
    a_user: str = Field(max_length=10, description="代理人工号")
    a_dept: str = Field(max_length=200, description="代理部门路径")
    b_user: str = Field(max_length=10, description="制单人工号")
    b_dept: str = Field(max_length=200, description="制单部门路径")
    g_user: str = Field(max_length=10, description="销售员工号")
    g_dept: str = Field(max_length=200, description="销售部门路径")
    
    # 客户信息
    g_client: str = Field(max_length=10, description="客户编号")
    g_c_name: str = Field(max_length=100, description="客户名称")
    b_pid: Optional[str] = Field(default=None, max_length=50, description="客户BPID")
    v_address: Optional[str] = Field(default=None, max_length=500, description="客户地址")
    v_man: Optional[str] = Field(default=None, max_length=50, description="联系人")
    v_tel: Optional[str] = Field(default=None, max_length=50, description="联系人电话")
    v_fax: Optional[str] = Field(default=None, max_length=50, description="联系人传真")
    
    # 产品信息
    g_brand: str = Field(max_length=100, description="品牌")
    g_idc: Optional[str] = Field(default=None, max_length=200, description="客户型号")
    g_id: str = Field(max_length=200, description="型号")
    g_model: str = Field(max_length=100, description="规格")
    g_name: Optional[str] = Field(default=None, max_length=100, description="品名")
    g_unit: str = Field(max_length=10, description="单位")
    
    # 数量和价格
    b_numb: Decimal = Field(decimal_places=6, description="数量")
    b_price: Decimal = Field(decimal_places=6, description="单价")
    g_price: Optional[Decimal] = Field(default=None, decimal_places=6, description="成本价")
    f_sum_je: Optional[Decimal] = Field(default=None, decimal_places=6, description="金额")
    f_ws_dj: Optional[Decimal] = Field(default=None, decimal_places=6, description="未税单价")
    f_ws_je: Optional[Decimal] = Field(default=None, decimal_places=6, description="未税金额")
    f_se: Decimal = Field(decimal_places=6, description="税额")
    
    # 合同和付款信息
    v_kh_hth: Optional[str] = Field(default=None, max_length=100, description="客户合同号")
    d_hthq: datetime = Field(description="合同交货期")
    v_xs_lx: Optional[str] = Field(default=None, max_length=20, description="销售类型编码")
    v_fk_fs: Optional[str] = Field(default=None, max_length=20, description="付款方式编码")
    
    # 付款条件 - 支持多个付款节点
    f_fk_ts1: Optional[int] = Field(default=None, description="付款天数1")
    f_fk_bl1: Optional[Decimal] = Field(default=None, decimal_places=6, description="付款比例1")
    f_fk_ts2: Optional[int] = Field(default=None, description="付款天数2")
    f_fk_bl2: Optional[Decimal] = Field(default=None, decimal_places=6, description="付款比例2")
    f_fk_ts3: Optional[int] = Field(default=None, description="付款天数3")
    f_fk_bl3: Optional[Decimal] = Field(default=None, decimal_places=6, description="付款比例3")
    f_fk_ts4: Optional[int] = Field(default=None, description="付款天数4")
    f_fk_bl4: Optional[Decimal] = Field(default=None, decimal_places=6, description="付款比例4")
    f_fk_ts5: Optional[int] = Field(default=None, description="付款天数5")
    f_fk_bl5: Optional[Decimal] = Field(default=None, decimal_places=6, description="付款比例5")
    
    # 回填字段 - 用于对账
    f_kp_sl: Optional[Decimal] = Field(default=None, decimal_places=6, description="开票数量")
    f_kp_je: Optional[Decimal] = Field(default=None, decimal_places=6, description="开票金额")
    f_dk_je: Optional[Decimal] = Field(default=None, decimal_places=6, description="到款金额")
    f_dk_ce: Optional[Decimal] = Field(default=None, decimal_places=6, description="到款差额")
    f_kp_ce: Optional[Decimal] = Field(default=None, decimal_places=6, description="开票差额")
    
    # 时间戳
    create_time: datetime = Field(description="创建日期")
    update_time: Optional[datetime] = Field(default=None, description="生效日期")
    effect_stock: bool = Field(description="数据生效标志")
    
    # 备注
    v_bz: Optional[str] = Field(default=None, max_length=500, description="备注")
    v_zdbz: Optional[str] = Field(default=None, max_length=500, description="整单备注")


class ReconciliationRecord(SQLModel, table=True):
    """对账记录表"""
    __tablename__ = "reconciliation_record"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    order_guid: str = Field(max_length=50, description="订单GUID")
    customer_code: str = Field(max_length=10, description="客户编号")
    customer_name: str = Field(max_length=100, description="客户名称")
    
    # 应收信息
    receivable_amount: Decimal = Field(decimal_places=2, description="应收金额")
    invoiced_amount: Decimal = Field(default=0, decimal_places=2, description="已开票金额")
    received_amount: Decimal = Field(default=0, decimal_places=2, description="已收款金额")
    outstanding_amount: Decimal = Field(decimal_places=2, description="未收金额")
    
    # 对账状态
    reconciliation_status: str = Field(max_length=20, description="对账状态")  # pending, sent, confirmed, disputed
    last_sent_date: Optional[datetime] = Field(default=None, description="最后发送日期")
    confirmed_date: Optional[datetime] = Field(default=None, description="确认日期")
    
    # AI分析结果
    risk_level: str = Field(max_length=10, description="风险等级")  # low, medium, high
    recommended_action: str = Field(max_length=50, description="推荐操作")
    ai_analysis: Optional[str] = Field(default=None, description="AI分析结果")
    
    # 催款信息
    reminder_count: int = Field(default=0, description="催款次数")
    last_reminder_date: Optional[datetime] = Field(default=None, description="最后催款日期")
    next_reminder_date: Optional[datetime] = Field(default=None, description="下次催款日期")
    
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)


class PaymentSchedule(SQLModel, table=True):
    """付款计划表"""
    __tablename__ = "payment_schedule"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    order_guid: str = Field(max_length=50, description="订单GUID")
    customer_code: str = Field(max_length=10, description="客户编号")
    
    # 付款节点信息
    payment_stage: int = Field(description="付款阶段")  # 1,2,3,4,5
    payment_days: int = Field(description="付款天数")
    payment_ratio: Decimal = Field(decimal_places=6, description="付款比例")
    payment_amount: Decimal = Field(decimal_places=2, description="付款金额")
    
    # 计划和实际日期
    planned_date: datetime = Field(description="计划付款日期")
    actual_date: Optional[datetime] = Field(default=None, description="实际付款日期")
    
    # 状态
    status: str = Field(max_length=20, description="付款状态")  # pending, overdue, paid, partial
    overdue_days: int = Field(default=0, description="逾期天数")
    
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)