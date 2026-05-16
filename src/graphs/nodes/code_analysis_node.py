"""
③ code_analysis 节点 - 代码分析
"""
import os
import json
import re
from typing import Dict, Any
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import SystemMessage, HumanMessage
from graphs.state import CodeAnalysisInput, CodeAnalysisOutput


def code_analysis_node(
    state: CodeAnalysisInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> CodeAnalysisOutput:
    """
    title: 代码分析
    desc: 从工作笔记中提取代码提交、贡献等信息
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
        "work_notes": state.work_notes,
        "git_url": state.git_url
    })
    
    # 调用大模型
    client = LLMClient(ctx=ctx)
    messages = [
        SystemMessage(content=sp),
        HumanMessage(content=user_prompt)
    ]
    
    response = client.invoke(
        messages=messages,
        model=llm_config.get("model", "doubao-seed-2-0-lite-260215"),
        temperature=llm_config.get("temperature", 0.2),
        max_completion_tokens=llm_config.get("max_completion_tokens", 4096)
    )
    
    # 解析响应
    response_text = response.content if isinstance(response.content, str) else str(response.content)
    
    try:
        result = json.loads(response_text)
    except json.JSONDecodeError:
        # 如果响应不是纯JSON，尝试提取JSON部分
        json_match = re.search(r'\{[\s\S]*\}', response_text)
        if json_match:
            result = json.loads(json_match.group())
        else:
            result = {
                "code_contributions": [],
                "total_commits": 0,
                "total_lines": 0
            }
    
    return CodeAnalysisOutput(
        code_contributions=result.get("code_contributions", []),
        total_commits=result.get("total_commits", 0),
        total_lines=result.get("total_lines", 0)
    )
