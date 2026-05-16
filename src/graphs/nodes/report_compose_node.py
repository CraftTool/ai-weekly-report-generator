"""
⑦ report_compose 节点 - 周报生成
"""
import os
import json
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import SystemMessage, HumanMessage
from graphs.state import ReportComposeInput, ReportComposeOutput


def report_compose_node(
    state: ReportComposeInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ReportComposeOutput:
    """
    title: 周报生成
    desc: 根据分析数据生成专业的Markdown格式周报
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH"),
        config["metadata"]["llm_cfg"]
    )
    with open(cfg_file, "r", encoding="utf-8") as fd:
        _cfg = json.load(fd)
    
    llm_config = _cfg.get("config", {})
    sp = _cfg.get("sp", "")
    up = _cfg.get("up", "")
    
    # 渲染用户提示词
    up_tpl = Template(up)
    user_prompt = up_tpl.render({
        "worker_name": state.worker_name,
        "week_start": state.week_start,
        "week_end": state.week_end,
        "aggregated_data": state.aggregated_data,
        "statistics": state.statistics
    })
    
    # 调用大模型
    client = LLMClient(ctx=ctx)
    messages = [
        SystemMessage(content=sp),
        HumanMessage(content=user_prompt)
    ]
    
    response = client.invoke(
        messages=messages,
        model=llm_config.get("model", "doubao-seed-2-0-pro-260215"),
        temperature=llm_config.get("temperature", 0.5),
        max_completion_tokens=llm_config.get("max_completion_tokens", 8192)
    )
    
    # 获取周报内容
    report_content = response.content if isinstance(response.content, str) else str(response.content)
    
    return ReportComposeOutput(
        report_content=report_content
    )
