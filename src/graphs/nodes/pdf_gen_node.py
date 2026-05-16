"""
⑧ pdf_gen 节点 - PDF生成
"""
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import DocumentGenerationClient
from graphs.state import PdfGenInput, PdfGenOutput


def pdf_gen_node(
    state: PdfGenInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> PdfGenOutput:
    """
    title: PDF生成
    desc: 将周报Markdown内容转换为PDF文件并上传到对象存储
    integrations: 文档生成
    """
    ctx = runtime.context
    
    # 初始化文档生成客户端
    client = DocumentGenerationClient()
    
    # 生成PDF文件名（英文，符合规范）
    filename = f"weekly_report_{state.worker_name.replace(' ', '_')}"
    
    # 生成PDF
    pdf_url = client.create_pdf_from_markdown(
        markdown_content=state.report_content,
        title=filename
    )
    
    return PdfGenOutput(
        pdf_url=pdf_url
    )
