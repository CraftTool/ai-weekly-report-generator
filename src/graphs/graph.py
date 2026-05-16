"""
AI周报自动生成器 - 主图编排

架构：
输入 → work_input → [schedule_analysis, code_analysis, task_analysis, event_extract] (4路并行)
      → data_aggregate → report_compose → pdf_gen → email_send → 输出
"""
from langgraph.graph import StateGraph, END
from graphs.state import (
    GlobalState,
    GraphInput,
    GraphOutput
)

# 导入所有节点函数
from graphs.nodes.work_input_node import work_input_node
from graphs.nodes.schedule_analysis_node import schedule_analysis_node
from graphs.nodes.code_analysis_node import code_analysis_node
from graphs.nodes.task_analysis_node import task_analysis_node
from graphs.nodes.event_extract_node import event_extract_node
from graphs.nodes.data_aggregate_node import data_aggregate_node
from graphs.nodes.report_compose_node import report_compose_node
from graphs.nodes.pdf_gen_node import pdf_gen_node
from graphs.nodes.email_send_node import email_send_node


# 创建状态图
builder = StateGraph(
    GlobalState,
    input_schema=GraphInput,
    output_schema=GraphOutput
)

# ==================== 添加节点 ====================

# ① 工作输入解析节点
builder.add_node("work_input", work_input_node)

# ②-⑤ 4个并行分析节点（Agent节点，需要配置文件）
builder.add_node(
    "schedule_analysis",
    schedule_analysis_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/schedule_analysis_llm_cfg.json"
    }
)

builder.add_node(
    "code_analysis",
    code_analysis_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/code_analysis_llm_cfg.json"
    }
)

builder.add_node(
    "task_analysis",
    task_analysis_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/task_analysis_llm_cfg.json"
    }
)

builder.add_node(
    "event_extract",
    event_extract_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/event_extract_llm_cfg.json"
    }
)

# ⑥ 数据汇聚节点
builder.add_node("data_aggregate", data_aggregate_node)

# ⑦ 周报生成节点（Agent节点，需要配置文件）
builder.add_node(
    "report_compose",
    report_compose_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/report_compose_llm_cfg.json"
    }
)

# ⑧ PDF生成节点
builder.add_node("pdf_gen", pdf_gen_node)

# ⑨ 邮件发送节点
builder.add_node("email_send", email_send_node)


# ==================== 设置入口点 ====================
builder.set_entry_point("work_input")


# ==================== 添加边 ====================

# work_input → 4个并行分析节点
builder.add_edge("work_input", "schedule_analysis")
builder.add_edge("work_input", "code_analysis")
builder.add_edge("work_input", "task_analysis")
builder.add_edge("work_input", "event_extract")

# 4个并行分析节点 → data_aggregate (汇聚)
# 使用列表形式指定多个源节点，实现汇聚等待
builder.add_edge(
    ["schedule_analysis", "code_analysis", "task_analysis", "event_extract"],
    "data_aggregate"
)

# data_aggregate → report_compose
builder.add_edge("data_aggregate", "report_compose")

# report_compose → pdf_gen
builder.add_edge("report_compose", "pdf_gen")

# pdf_gen → email_send
builder.add_edge("pdf_gen", "email_send")

# email_send → END
builder.add_edge("email_send", END)


# ==================== 编译图 ====================
main_graph = builder.compile()
