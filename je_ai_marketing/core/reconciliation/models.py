"""
智能对账模块数据模型
"""
from datetime import datetime, date
from decimal import Decimal
from typing import Optional, List
from sqlalchemy import Column, Integer, String, DateTime, Date, Numeric, Text, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from pydantic import BaseModel, Field

# SQLAlchemy基础类
Base = declarative_base()


class OrderProcess(Base):
    """订单流程表"""
    __tablename__ = "order_process"
    
    # 主键
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # 基础字段
    guid = Column(String(50), unique=True, nullable=False, comment="单据guid值")
    p_guid = Column(String(50), comment="父表guid值")
    iid = Column(Integer, nullable=False, comment="行号")
    nid = Column(String(20), nullable=False, comment="单据编码")
    bid = Column(String(20), nullable=False, comment="单据编号")
    p_bid = Column(String(20), comment="父单据编号")
    
    # 公司和用户信息
    cid = Column(String(10), nullable=False, comment="所属公司编码")
    a_user = Column(String(10), nullable=False, comment="代理人工号")
    a_dept = Column(String(200), nullable=False, comment="代理部门路径")
    b_user = Column(String(10), nullable=False, comment="制单人工号")
    b_dept = Column(String(200), nullable=False, comment="制单部门路径")
    g_user = Column(String(10), nullable=False, comment="销售员工号")
    g_dept = Column(String(200), nullable=False, comment="销售部门路径")
    
    # 客户信息
    g_client = Column(String(10), nullable=False, comment="客户编号")
    g_c_name = Column(String(100), nullable=False, comment="客户名称")
    b_pid = Column(String(50), comment="客户BPID")
    v_address = Column(String(500), comment="客户地址")
    v_man = Column(String(50), comment="联系人")
    v_fax = Column(String(50), comment="联系人传真")
    v_tel = Column(String(50), comment="联系人电话")
    
    # 备注信息
    v_bz = Column(String(500), comment="备注")
    v_zdbz = Column(String(500), comment="整单备注")
    
    # 时间字段
    create_time = Column(DateTime, comment="创建日期")
    update_time = Column(DateTime, comment="生效日期")
    effect_stock = Column(Boolean, nullable=False, comment="数据生效标志")
    
    # 产品信息
    g_brand = Column(String(100), nullable=False, comment="品牌")
    g_idc = Column(String(200), comment="客户型号")
    g_id = Column(String(200), nullable=False, comment="型号")
    g_model = Column(String(100), nullable=False, comment="规格")
    g_name = Column(String(100), comment="品名")
    g_serial = Column(String(100), comment="系列")
    g_index = Column(String(100), comment="订货号")
    g_unit = Column(String(10), nullable=False, comment="单位")
    
    # 产品扩展信息
    v_cg_cp = Column(String(50), comment="常规产品")
    v_wl_bh = Column(String(200), comment="物料编号")
    v_cp_bbh = Column(String(50), comment="产品版本号")
    v_cp_lx = Column(String(20), comment="产品类别")
    v_xh_zt = Column(String(20), comment="型号状态")
    v_xh_lx = Column(String(20), comment="型号类型(T/S)")
    v_ean_upc = Column(String(100), comment="统一物料编码")
    v_pgc = Column(String(20), comment="PGC代码")
    v_zk_dm = Column(String(20), comment="折扣代码")
    v_tj_lx = Column(String(50), comment="特价类型")
    v_sm_zq = Column(String(50), comment="生命周期")
    v_edi = Column(String(50), comment="EDI/NON-EDI")
    
    # 数量和价格
    b_numb = Column(Numeric(19, 6), nullable=False, comment="数量")
    b_price = Column(Numeric(19, 6), nullable=False, comment="单价")
    g_price = Column(Numeric(19, 6), comment="成本价")
    
    # 销售信息
    v_xs_lx = Column(String(20), comment="销售类型编码")
    v_fk_fs = Column(String(20), comment="付款方式编码")
    v_kh_hth = Column(String(100), comment="客户合同号")
    v_ra_zd = Column(String(10), comment="RA主导")
    v_ra_xth = Column(String(100), comment="RA系统号")
    v_ra_xs = Column(String(50), comment="RA销售")
    d_hthq = Column(DateTime, nullable=False, comment="合同交货期")
    v_xs_fpsl = Column(Numeric(19, 6), nullable=False, comment="销售税率(%)")
    
    # 金额字段
    f_sum_je = Column(Numeric(19, 6), comment="金额")
    f_ws_dj = Column(Numeric(19, 6), comment="未税单价")
    f_ws_je = Column(Numeric(19, 6), comment="未税金额")
    f_se = Column(Numeric(19, 6), nullable=False, comment="税额")
    f_dx_ml = Column(Numeric(19, 6), comment="单项毛利")
    f_ht_zk = Column(Numeric(19, 6), comment="合同折扣")
    f_hs_mj = Column(Numeric(19, 6), comment="含税面价")
    f_ws_mj = Column(Numeric(19, 6), comment="未税面价")
    
    # 后续单据回填字段
    f_sd_sl = Column(Numeric(19, 6), comment="锁定数量")
    f_sd_sl2 = Column(Numeric(19, 6), comment="锁定保存数量")
    f_sq_sl = Column(Numeric(19, 6), comment="申请数量")
    f_sq_sl2 = Column(Numeric(19, 6), comment="申请保存数量")
    f_cg_sl = Column(Numeric(19, 6), comment="采购数量")
    f_rk_sl = Column(Numeric(19, 6), comment="入库数量")
    f_kc_sl = Column(Numeric(19, 6), comment="库存数量")
    f_ck_sl = Column(Numeric(19, 6), comment="出库数量")
    f_kp_sl = Column(Numeric(19, 6), comment="开票数量")
    f_kp_sl2 = Column(Numeric(19, 6), comment="开票保存数量")
    f_kp_je = Column(Numeric(19, 6), comment="开票金额")
    f_kp_je2 = Column(Numeric(19, 6), comment="开票保存金额")
    f_dk_je = Column(Numeric(19, 6), comment="到款金额")
    f_dk_je2 = Column(Numeric(19, 6), comment="到款保存金额")
    f_th_sl = Column(Numeric(19, 6), comment="退货数量")
    
    # 项目信息
    v_xm_bm = Column(String(50), comment="项目编码")
    v_xm_mc = Column(String(100), comment="项目名称")
    f_zbj = Column(Numeric(19, 6), comment="质保金")
    d_zb_ks_rq = Column(DateTime, comment="质保金开始日期")
    d_zb_js_rq = Column(DateTime, comment="质保金结束日期")
    
    # 评审信息
    f_xs_ps_bl = Column(Numeric(19, 6), comment="销售评审比例")
    f_ps_cb = Column(Numeric(19, 6), comment="评审成本")
    f_ps_je = Column(Numeric(19, 6), comment="评审金额")
    f_ps_zk = Column(Numeric(19, 6), comment="评审折扣")
    f_ps_ml = Column(Numeric(19, 6), comment="毛利金额")
    f_ps_mll = Column(Numeric(19, 6), comment="评审毛利率")
    v_ps_bz = Column(String(500), comment="评审备注")
    
    # 收货信息
    v_address_m = Column(String(500), comment="联系人地址")
    v_man_sh = Column(String(50), comment="收货人")
    v_fax_sh = Column(String(50), comment="收货人传真")
    v_tel_sh = Column(String(50), comment="收货人电话")
    v_address_sh = Column(String(500), comment="收货人地址")
    v_hthq = Column(String(20), nullable=False, comment="合同货期")
    v_fk_bz = Column(String(1000), comment="付款备注")
    
    # 商务信息
    s_user = Column(String(10), nullable=False, comment="商务工号")
    s_dept = Column(String(200), comment="商务部门路径")
    s_user_name = Column(String(50), nullable=False, comment="商务员")
    s_dept_name = Column(String(50), comment="商务部门")
    v_qr_zt = Column(String(10), comment="商务确认状态")
    d_qr_sj = Column(DateTime, comment="商务确认时间")
    v_sj_bh = Column(String(50), comment="商机编号")
    p_bpid = Column(String(50), comment="分销商BPID")
    
    # 特价信息
    v_tj_hm = Column(String(50), comment="特价号码")
    v_tj_mc = Column(String(100), comment="特价名称")
    f_tj_sl = Column(Numeric(19, 6), comment="特价数量")
    f_tj_sl2 = Column(Numeric(19, 6), comment="特价保存数量")
    f_hs_mj_t = Column(Numeric(19, 6), comment="特价含税面价")
    f_ws_mj_t = Column(Numeric(19, 6), comment="特价未税面价")
    d_ks_rq_t = Column(DateTime, comment="特价开始日期")
    d_js_rq_t = Column(DateTime, comment="特价结束日期")
    fixed_date = Column(DateTime, comment="fixed val.date")
    
    # 其他信息
    g_name_c = Column(String(300), nullable=False, comment="客户品名")
    v_pp_lx = Column(String(50), comment="特价匹配类型")
    f_tc_bl = Column(Numeric(19, 6), comment="提成比例")
    trade = Column(String(50), comment="客户行业")
    q_numb = Column(Numeric(19, 6), comment="取消数量")
    c_numb = Column(Numeric(19, 6), comment="初始数量")
    f_dk_ce = Column(Numeric(19, 6), comment="到款差额")
    f_kp_ce = Column(Numeric(19, 6), comment="开票差额")
    v_pa_cp = Column(String(50), comment="PA产品")
    v_dy_mb = Column(String(20), nullable=False, comment="打印模板")
    v_rg_fw = Column(String(10), nullable=False, comment="人工服务")
    f_hq_ts = Column(Numeric(19, 6), comment="产品货期(天)")
    f_ps_cb_hs = Column(Numeric(19, 6), comment="含税评审成本")
    f_ps_je_hs = Column(Numeric(19, 6), comment="含税评审金额")
    f_ps_se = Column(Numeric(19, 6), comment="评审税额")
    v_wl_bh_c = Column(String(200), comment="客户物料编号")
    v_tk_sf_xg = Column(String(10), comment="条款是否修改")
    d_sj_ks_sj = Column(DateTime, comment="试/借开始日期")
    d_sj_js_sj = Column(DateTime, comment="试/借结束日期")
    f_sj_ts = Column(Integer, comment="试/借天数（天）")
    
    # 付款信息
    f_fk_ts1 = Column(Integer, comment="付款天数1")
    f_fk_bl1 = Column(Numeric(19, 6), comment="付款比例1")
    f_fk_ts2 = Column(Integer, comment="付款天数2")
    f_fk_bl2 = Column(Numeric(19, 6), comment="付款比例2")
    f_fk_ts3 = Column(Integer, comment="付款天数3")
    f_fk_bl3 = Column(Numeric(19, 6), comment="付款比例3")
    f_fk_ts4 = Column(Integer, comment="付款天数4")
    f_fk_bl4 = Column(Numeric(19, 6), comment="付款比例4")
    f_fk_ts5 = Column(Integer, comment="付款天数5")
    f_fk_bl5 = Column(Numeric(19, 6), comment="付款比例5")
    f_fk_ts6 = Column(Integer, comment="付款天数6")
    f_fk_bl6 = Column(Numeric(19, 6), comment="付款比例6")
    f_fk_ts7 = Column(Integer, comment="付款天数7")
    f_fk_bl7 = Column(Numeric(19, 6), comment="付款比例7")
    f_fk_ts8 = Column(Integer, comment="付款天数8")
    f_fk_bl8 = Column(Numeric(19, 6), comment="付款比例8")
    f_fk_ts9 = Column(Integer, comment="付款天数9")
    f_fk_bl9 = Column(Numeric(19, 6), comment="付款比例9")
    
    # 其他字段
    v_yf_cd = Column(String(50), nullable=False, comment="运费承担")
    f_zd_ps_mll = Column(Numeric(19, 6), comment="整单评审毛利率")
    
    # 虚拟字段（关联查询）
    cid_name = Column(String(50), nullable=False, comment="所属公司")
    a_user_name = Column(String(50), nullable=False, comment="代理人")
    a_dept_name = Column(String(50), nullable=False, comment="代理部门")
    b_user_name = Column(String(50), nullable=False, comment="制单人")
    b_dept_name = Column(String(50), nullable=False, comment="制单部门")
    g_area = Column(String(20), comment="销售员区域")
    g_user_name = Column(String(50), nullable=False, comment="销售员")
    g_dept_name = Column(String(50), nullable=False, comment="销售部门")
    active_flow_name = Column(String(50), comment="流程状态")
    v_xs_lx_name = Column(String(50), nullable=False, comment="销售类型")
    v_fk_fs_name = Column(String(50), nullable=False, comment="付款方式")
    
    # 关联关系
    reconciliation_records = relationship("ReconciliationRecord", back_populates="order")
    payment_schedules = relationship("PaymentSchedule", back_populates="order")


class CustomerAccount(Base):
    """客户账户表"""
    __tablename__ = "customer_account"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    customer_code = Column(String(10), unique=True, nullable=False, comment="客户编码")
    customer_name = Column(String(100), nullable=False, comment="客户名称")
    customer_type = Column(String(20), comment="客户类型")
    credit_rating = Column(String(10), comment="信用评级")
    credit_limit = Column(Numeric(19, 2), comment="信用额度")
    payment_terms = Column(String(50), comment="付款条件")
    
    # 联系信息
    contact_person = Column(String(50), comment="联系人")
    contact_phone = Column(String(50), comment="联系电话")
    contact_email = Column(String(100), comment="联系邮箱")
    contact_address = Column(String(500), comment="联系地址")
    
    # 财务信息
    total_receivable = Column(Numeric(19, 2), default=0, comment="应收总额")
    total_received = Column(Numeric(19, 2), default=0, comment="已收总额")
    total_outstanding = Column(Numeric(19, 2), default=0, comment="未收总额")
    
    # 行为分析
    on_time_payment_rate = Column(Numeric(5, 4), comment="按时付款率")
    average_delay_days = Column(Integer, comment="平均延迟天数")
    dispute_count = Column(Integer, default=0, comment="争议次数")
    last_payment_date = Column(Date, comment="最后付款日期")
    
    # 系统字段
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")
    is_active = Column(Boolean, default=True, comment="是否活跃")
    
    # 关联关系
    reconciliation_records = relationship("ReconciliationRecord", back_populates="customer")
    reconciliation_statements = relationship("ReconciliationStatement", back_populates="customer")
    payment_schedules = relationship("PaymentSchedule", back_populates="customer")


class ReconciliationRecord(Base):
    """对账记录表"""
    __tablename__ = "reconciliation_record"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    record_no = Column(String(50), unique=True, nullable=False, comment="对账记录号")
    customer_id = Column(Integer, ForeignKey("customer_account.id"), nullable=False, comment="客户ID")
    order_id = Column(Integer, ForeignKey("order_process.id"), nullable=False, comment="订单ID")
    
    # 对账信息
    reconciliation_date = Column(Date, nullable=False, comment="对账日期")
    period_start = Column(Date, nullable=False, comment="对账期间开始")
    period_end = Column(Date, nullable=False, comment="对账期间结束")
    
    # 金额信息
    order_amount = Column(Numeric(19, 2), nullable=False, comment="订单金额")
    invoiced_amount = Column(Numeric(19, 2), default=0, comment="已开票金额")
    received_amount = Column(Numeric(19, 2), default=0, comment="已收款金额")
    outstanding_amount = Column(Numeric(19, 2), default=0, comment="未收款金额")
    
    # 状态信息
    reconciliation_status = Column(String(20), default="pending", comment="对账状态")
    invoice_status = Column(String(20), comment="开票状态")
    payment_status = Column(String(20), comment="付款状态")
    
    # 风险评估
    risk_level = Column(String(10), comment="风险等级")
    risk_score = Column(Numeric(5, 2), comment="风险评分")
    overdue_days = Column(Integer, default=0, comment="逾期天数")
    
    # 备注
    remarks = Column(Text, comment="备注")
    ai_analysis = Column(Text, comment="AI分析结果")
    
    # 系统字段
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")
    created_by = Column(String(50), comment="创建人")
    
    # 关联关系
    customer = relationship("CustomerAccount", back_populates="reconciliation_records")
    order = relationship("OrderProcess", back_populates="reconciliation_records")
    statement_details = relationship("ReconciliationDetail", back_populates="reconciliation_record")


class ReconciliationStatement(Base):
    """对账单表"""
    __tablename__ = "reconciliation_statement"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    statement_no = Column(String(50), unique=True, nullable=False, comment="对账单号")
    customer_id = Column(Integer, ForeignKey("customer_account.id"), nullable=False, comment="客户ID")
    
    # 对账单信息
    statement_type = Column(String(20), default="monthly", comment="对账单类型")
    period_start = Column(Date, nullable=False, comment="对账期间开始")
    period_end = Column(Date, nullable=False, comment="对账期间结束")
    generated_date = Column(Date, default=date.today, comment="生成日期")
    
    # 汇总金额
    total_receivable = Column(Numeric(19, 2), default=0, comment="应收总额")
    total_invoiced = Column(Numeric(19, 2), default=0, comment="已开票总额")
    total_received = Column(Numeric(19, 2), default=0, comment="已收款总额")
    total_outstanding = Column(Numeric(19, 2), default=0, comment="未收款总额")
    
    # 状态信息
    statement_status = Column(String(20), default="draft", comment="对账单状态")
    send_status = Column(String(20), default="unsent", comment="发送状态")
    send_date = Column(DateTime, comment="发送时间")
    send_method = Column(String(20), comment="发送方式")
    recipients = Column(Text, comment="收件人列表")
    
    # AI内容
    ai_content = Column(Text, comment="AI生成内容")
    risk_assessment = Column(Text, comment="风险评估")
    
    # 文件信息
    file_path = Column(String(500), comment="文件路径")
    file_format = Column(String(10), comment="文件格式")
    file_size = Column(Integer, comment="文件大小")
    
    # 系统字段
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")
    created_by = Column(String(50), comment="创建人")
    
    # 关联关系
    customer = relationship("CustomerAccount", back_populates="reconciliation_statements")
    details = relationship("ReconciliationDetail", back_populates="statement")


class ReconciliationDetail(Base):
    """对账明细表"""
    __tablename__ = "reconciliation_detail"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    statement_id = Column(Integer, ForeignKey("reconciliation_statement.id"), nullable=False, comment="对账单ID")
    reconciliation_record_id = Column(Integer, ForeignKey("reconciliation_record.id"), nullable=False, comment="对账记录ID")
    
    # 订单信息
    order_no = Column(String(20), nullable=False, comment="订单号")
    product_model = Column(String(200), comment="产品型号")
    product_name = Column(String(100), comment="产品名称")
    quantity = Column(Numeric(19, 6), comment="数量")
    unit_price = Column(Numeric(19, 6), comment="单价")
    amount = Column(Numeric(19, 2), comment="金额")
    
    # 状态信息
    invoice_status = Column(String(20), comment="开票状态")
    payment_status = Column(String(20), comment="付款状态")
    delivery_status = Column(String(20), comment="交货状态")
    
    # 时间信息
    order_date = Column(Date, comment="订单日期")
    delivery_date = Column(Date, comment="交货日期")
    invoice_date = Column(Date, comment="开票日期")
    payment_due_date = Column(Date, comment="付款到期日")
    
    # 逾期信息
    overdue_days = Column(Integer, default=0, comment="逾期天数")
    overdue_amount = Column(Numeric(19, 2), default=0, comment="逾期金额")
    
    # 备注
    remarks = Column(Text, comment="备注")
    
    # 系统字段
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    
    # 关联关系
    statement = relationship("ReconciliationStatement", back_populates="details")
    reconciliation_record = relationship("ReconciliationRecord", back_populates="statement_details")


class PaymentSchedule(Base):
    """付款计划表"""
    __tablename__ = "payment_schedule"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    schedule_no = Column(String(50), unique=True, nullable=False, comment="计划编号")
    customer_id = Column(Integer, ForeignKey("customer_account.id"), nullable=False, comment="客户ID")
    order_id = Column(Integer, ForeignKey("order_process.id"), nullable=False, comment="订单ID")
    
    # 付款计划信息
    payment_stage = Column(Integer, nullable=False, comment="付款阶段")
    payment_ratio = Column(Numeric(5, 4), nullable=False, comment="付款比例")
    payment_amount = Column(Numeric(19, 2), nullable=False, comment="付款金额")
    payment_days = Column(Integer, nullable=False, comment="付款天数")
    due_date = Column(Date, nullable=False, comment="到期日期")
    
    # 实际付款信息
    actual_payment_date = Column(Date, comment="实际付款日期")
    actual_payment_amount = Column(Numeric(19, 2), default=0, comment="实际付款金额")
    payment_status = Column(String(20), default="pending", comment="付款状态")
    
    # 逾期信息
    is_overdue = Column(Boolean, default=False, comment="是否逾期")
    overdue_days = Column(Integer, default=0, comment="逾期天数")
    overdue_amount = Column(Numeric(19, 2), default=0, comment="逾期金额")
    
    # 提醒信息
    reminder_count = Column(Integer, default=0, comment="提醒次数")
    last_reminder_date = Column(Date, comment="最后提醒日期")
    next_reminder_date = Column(Date, comment="下次提醒日期")
    reminder_strategy = Column(String(20), comment="提醒策略")
    
    # 备注
    remarks = Column(Text, comment="备注")
    
    # 系统字段
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")
    
    # 关联关系
    customer = relationship("CustomerAccount", back_populates="payment_schedules")
    order = relationship("OrderProcess", back_populates="payment_schedules")


# Pydantic模型（用于API）
class OrderProcessSchema(BaseModel):
    """订单流程Schema"""
    guid: str
    nid: str
    bid: str
    g_client: str
    g_c_name: str
    g_id: str
    g_name: str
    b_numb: Decimal
    b_price: Decimal
    f_sum_je: Optional[Decimal] = None
    create_time: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class CustomerAccountSchema(BaseModel):
    """客户账户Schema"""
    customer_code: str
    customer_name: str
    customer_type: Optional[str] = None
    credit_rating: Optional[str] = None
    contact_email: Optional[str] = None
    total_receivable: Decimal = Decimal("0")
    total_outstanding: Decimal = Decimal("0")
    
    class Config:
        from_attributes = True


class ReconciliationRecordSchema(BaseModel):
    """对账记录Schema"""
    record_no: str
    customer_id: int
    order_id: int
    reconciliation_date: date
    period_start: date
    period_end: date
    order_amount: Decimal
    outstanding_amount: Decimal
    reconciliation_status: str = "pending"
    
    class Config:
        from_attributes = True


class ReconciliationStatementSchema(BaseModel):
    """对账单Schema"""
    statement_no: str
    customer_id: int
    statement_type: str = "monthly"
    period_start: date
    period_end: date
    total_receivable: Decimal = Decimal("0")
    total_outstanding: Decimal = Decimal("0")
    statement_status: str = "draft"
    
    class Config:
        from_attributes = True


class PaymentScheduleSchema(BaseModel):
    """付款计划Schema"""
    schedule_no: str
    customer_id: int
    order_id: int
    payment_stage: int
    payment_ratio: Decimal
    payment_amount: Decimal
    due_date: date
    payment_status: str = "pending"
    is_overdue: bool = False
    
    class Config:
        from_attributes = True


# 数据库初始化函数
def create_tables(engine):
    """创建所有表"""
    Base.metadata.create_all(bind=engine)


def drop_tables(engine):
    """删除所有表"""
    Base.metadata.drop_all(bind=engine)