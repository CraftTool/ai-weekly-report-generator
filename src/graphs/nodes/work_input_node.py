"""
① work_input 节点 - 解析用户输入和配置信息
"""
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import WorkInputInput, WorkInputOutput


def work_input_node(
    state: WorkInputInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> WorkInputOutput:
    """
    title: 工作输入解析
    desc: 解析用户输入的工作笔记和配置信息，传递给后续节点
    integrations: 
    """
    ctx = runtime.context
    
    return WorkInputOutput(
        worker_name=state.worker_name,
        week_start=state.week_start,
        week_end=state.week_end,
        manager_email=state.manager_email,
        work_notes=state.work_notes,
        git_url=state.git_url
    )
