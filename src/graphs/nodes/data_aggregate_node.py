"""
⑥ data_aggregate 节点 - 数据汇聚
"""
from typing import Dict, Any
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import DataAggregateInput, DataAggregateOutput


def data_aggregate_node(
    state: DataAggregateInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> DataAggregateOutput:
    """
    title: 数据汇聚
    desc: 汇总4路分析结果，生成统计数据
    integrations: 
    """
    ctx = runtime.context
    
    # 汇聚所有数据
    aggregated_data = {
        "schedule": state.schedule_events,
        "code": state.code_contributions,
        "tasks": state.task_progress,
        "events": state.key_events
    }
    
    # 计算统计数据
    statistics = {
        "meetings": len(state.schedule_events),
        "meeting_hours": sum(
            event.get("duration", 1.0) 
            for event in state.schedule_events
        ),
        "commits": sum(
            contrib.get("commits", 0) 
            for contrib in state.code_contributions
        ),
        "lines_changed": sum(
            contrib.get("lines_added", 0) + contrib.get("lines_removed", 0)
            for contrib in state.code_contributions
        ),
        "tasks_completed": sum(
            1 for task in state.task_progress 
            if task.get("status") == "已完成"
        ),
        "tasks_in_progress": sum(
            1 for task in state.task_progress 
            if task.get("status") == "进行中"
        ),
        "tasks_blocked": sum(
            1 for task in state.task_progress 
            if task.get("status") == "阻塞"
        )
    }
    
    return DataAggregateOutput(
        aggregated_data=aggregated_data,
        statistics=statistics
    )
