"""
周报自动生成器 - 状态定义
"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


# ==================== 全局状态 ====================
class GlobalState(BaseModel):
    """全局状态 - 存储工作流执行过程中的所有数据"""
    # 输入信息
    worker_name: str = Field(default="", description="员工姓名")
    week_start: str = Field(default="", description="周报开始日期")
    week_end: str = Field(default="", description="周报结束日期")
    manager_email: str = Field(default="", description="上级邮箱")
    work_notes: str = Field(default="", description="工作笔记")
    git_url: Optional[str] = Field(default=None, description="Git仓库URL(可选)")
    
    # 分析结果
    schedule_events: List[Dict[str, Any]] = Field(default=[], description="日程事件列表")
    code_contributions: List[Dict[str, Any]] = Field(default=[], description="代码贡献列表")
    task_progress: List[Dict[str, Any]] = Field(default=[], description="任务进展列表")
    key_events: List[Dict[str, Any]] = Field(default=[], description="关键事件列表")
    
    # 汇聚数据
    aggregated_data: Dict[str, Any] = Field(default={}, description="汇聚的分析数据")
    
    # 最终输出
    report_content: str = Field(default="", description="周报Markdown内容")
    pdf_url: str = Field(default="", description="周报PDF下载链接")
    email_sent: bool = Field(default=False, description="邮件是否发送成功")
    
    # 统计数据
    statistics: Dict[str, Any] = Field(default={}, description="统计数据")


# ==================== 图输入输出 ====================
class GraphInput(BaseModel):
    """工作流输入"""
    work_notes: str = Field(..., description="本周工作笔记/记录")
    worker_name: str = Field(..., description="员工姓名")
    manager_email: str = Field(..., description="上级邮箱地址")
    week_start: str = Field(..., description="周报起始日期，格式：YYYY-MM-DD")
    week_end: str = Field(..., description="周报结束日期，格式：YYYY-MM-DD")
    git_url: Optional[str] = Field(default=None, description="Git仓库URL(可选)")


class GraphOutput(BaseModel):
    """工作流输出"""
    pdf_url: str = Field(..., description="生成的周报PDF下载链接")
    email_sent: bool = Field(..., description="邮件是否发送成功")
    worker_name: str = Field(..., description="员工姓名")
    week_period: str = Field(..., description="周报周期描述")
    statistics: Dict[str, Any] = Field(..., description="本周数据统计")


# ==================== 节点输入输出定义 ====================

# ① work_input 节点
class WorkInputInput(BaseModel):
    """工作输入解析节点输入"""
    work_notes: str = Field(..., description="工作笔记")
    worker_name: str = Field(..., description="员工姓名")
    manager_email: str = Field(..., description="上级邮箱")
    week_start: str = Field(..., description="周起始日期")
    week_end: str = Field(..., description="周结束日期")
    git_url: Optional[str] = Field(default=None, description="Git URL")


class WorkInputOutput(BaseModel):
    """工作输入解析节点输出"""
    worker_name: str = Field(..., description="员工姓名")
    week_start: str = Field(..., description="周起始日期")
    week_end: str = Field(..., description="周结束日期")
    manager_email: str = Field(..., description="上级邮箱")
    work_notes: str = Field(..., description="工作笔记")
    git_url: Optional[str] = Field(default=None, description="Git URL")


# ② schedule_analysis 节点
class ScheduleAnalysisInput(BaseModel):
    """日程分析节点输入"""
    work_notes: str = Field(..., description="工作笔记")


class ScheduleAnalysisOutput(BaseModel):
    """日程分析节点输出"""
    schedule_events: List[Dict[str, Any]] = Field(..., description="日程事件列表")
    meeting_count: int = Field(..., description="会议数量")
    total_hours: float = Field(..., description="总小时数")


# ③ code_analysis 节点
class CodeAnalysisInput(BaseModel):
    """代码分析节点输入"""
    work_notes: str = Field(..., description="工作笔记")
    git_url: Optional[str] = Field(default=None, description="Git仓库URL")


class CodeAnalysisOutput(BaseModel):
    """代码分析节点输出"""
    code_contributions: List[Dict[str, Any]] = Field(..., description="代码贡献列表")
    total_commits: int = Field(..., description="总提交数")
    total_lines: int = Field(..., description="总代码行数变化")


# ④ task_analysis 节点
class TaskAnalysisInput(BaseModel):
    """任务分析节点输入"""
    work_notes: str = Field(..., description="工作笔记")


class TaskAnalysisOutput(BaseModel):
    """任务分析节点输出"""
    task_progress: List[Dict[str, Any]] = Field(..., description="任务进展列表")
    completed_count: int = Field(..., description="已完成任务数")
    in_progress_count: int = Field(..., description="进行中任务数")
    blocked_count: int = Field(..., description="阻塞任务数")


# ⑤ event_extract 节点
class EventExtractInput(BaseModel):
    """关键事件提取节点输入"""
    work_notes: str = Field(..., description="工作笔记")


class EventExtractOutput(BaseModel):
    """关键事件提取节点输出"""
    key_events: List[Dict[str, Any]] = Field(..., description="关键事件列表")


# ⑥ data_aggregate 节点
class DataAggregateInput(BaseModel):
    """数据汇聚节点输入"""
    schedule_events: List[Dict[str, Any]] = Field(..., description="日程事件")
    code_contributions: List[Dict[str, Any]] = Field(..., description="代码贡献")
    task_progress: List[Dict[str, Any]] = Field(..., description="任务进展")
    key_events: List[Dict[str, Any]] = Field(..., description="关键事件")


class DataAggregateOutput(BaseModel):
    """数据汇聚节点输出"""
    aggregated_data: Dict[str, Any] = Field(..., description="汇聚的数据")
    statistics: Dict[str, Any] = Field(..., description="统计数据")


# ⑦ report_compose 节点
class ReportComposeInput(BaseModel):
    """周报生成节点输入"""
    worker_name: str = Field(..., description="员工姓名")
    week_start: str = Field(..., description="周起始日期")
    week_end: str = Field(..., description="周结束日期")
    aggregated_data: Dict[str, Any] = Field(..., description="汇聚的分析数据")
    statistics: Dict[str, Any] = Field(..., description="统计数据")


class ReportComposeOutput(BaseModel):
    """周报生成节点输出"""
    report_content: str = Field(..., description="周报Markdown内容")


# ⑧ pdf_gen 节点
class PdfGenInput(BaseModel):
    """PDF生成节点输入"""
    report_content: str = Field(..., description="周报Markdown内容")
    worker_name: str = Field(..., description="员工姓名")


class PdfGenOutput(BaseModel):
    """PDF生成节点输出"""
    pdf_url: str = Field(..., description="PDF下载链接")


# ⑨ email_send 节点
class EmailSendInput(BaseModel):
    """邮件发送节点输入"""
    pdf_url: str = Field(..., description="PDF下载链接")
    manager_email: str = Field(..., description="收件人邮箱")
    worker_name: str = Field(..., description="员工姓名")
    week_start: str = Field(..., description="周起始日期")
    week_end: str = Field(..., description="周结束日期")


class EmailSendOutput(BaseModel):
    """邮件发送节点输出"""
    email_sent: bool = Field(..., description="邮件是否发送成功")
    week_period: str = Field(..., description="周报周期描述")
