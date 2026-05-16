"""
⑨ email_send 节点 - 邮件发送
"""
import json
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import Header
from email.utils import formataddr, formatdate, make_msgid
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_workload_identity import Client
from cozeloop.decorator import observe
from graphs.state import EmailSendInput, EmailSendOutput


def email_send_node(
    state: EmailSendInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> EmailSendOutput:
    """
    title: 邮件发送
    desc: 将周报PDF发送给上级邮箱
    integrations: 邮件
    """
    ctx = runtime.context
    
    # 获取邮件配置
    identity_client = Client()
    email_credential = identity_client.get_integration_credential("integration-email-imap-smtp")
    email_config = json.loads(email_credential)
    
    # 构造邮件
    subject = f"周报 - {state.worker_name} ({state.week_start} 至 {state.week_end})"
    
    html_content = f"""
    <html>
    <body style="font-family: Arial, sans-serif;">
        <h2>周报已生成</h2>
        <p>您好，</p>
        <p>{state.worker_name} 的周报已生成，请查阅附件。</p>
        <p><strong>时间范围</strong>：{state.week_start} 至 {state.week_end}</p>
        <p><strong>下载链接</strong>：<a href="{state.pdf_url}">点击下载PDF</a></p>
        <hr>
        <p style="color: #888; font-size: 12px;">此邮件由AI周报生成器自动发送</p>
    </body>
    </html>
    """
    
    msg = MIMEMultipart("alternative")
    msg["From"] = formataddr(("AI周报生成器", email_config["account"]))
    msg["To"] = state.manager_email
    msg["Subject"] = Header(subject, "utf-8")
    msg["Date"] = formatdate(localtime=True)
    msg["Message-ID"] = make_msgid()
    
    msg.attach(MIMEText(html_content, "html", "utf-8"))
    
    # 发送邮件
    try:
        context = ssl.create_default_context()
        context.minimum_version = ssl.TLSVersion.TLSv1_2
        
        with smtplib.SMTP_SSL(
            email_config["smtp_server"],
            email_config["smtp_port"],
            context=context,
            timeout=30
        ) as server:
            server.ehlo()
            server.login(email_config["account"], email_config["auth_code"])
            server.sendmail(
                email_config["account"],
                [state.manager_email],
                msg.as_string()
            )
            server.quit()
        
        email_sent = True
    except Exception as e:
        # 记录错误但不中断流程
        email_sent = False
        print(f"邮件发送失败: {str(e)}")
    
    return EmailSendOutput(
        email_sent=email_sent,
        week_period=f"{state.week_start} 至 {state.week_end}"
    )
