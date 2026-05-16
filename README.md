# AI 周报自动生成器

🤖 **自动从工作笔记生成专业周报，包含4路并行分析、PDF生成和邮件推送**

## 📋 项目概述

AI周报自动生成器是一个基于LangGraph的智能工作流系统，能够自动分析工作笔记，提取日程、代码、任务和关键事件信息，生成专业的Markdown格式周报，并自动转换为PDF发送给上级。

### 核心特性

- ✅ **4路并行分析**：日程、代码、任务、关键事件同时分析，提升效率
- ✅ **智能数据汇聚**：自动等待所有分析完成并汇总数据
- ✅ **专业周报生成**：基于LLM生成结构化的Markdown格式周报
- ✅ **PDF自动生成**：将周报转换为PDF并上传到对象存储
- ✅ **邮件自动推送**：将周报PDF自动发送到上级邮箱
- ✅ **成本优化**：4/5节点使用lite模型，仅周报生成使用pro模型

## 🏗️ 架构设计

```
输入: work_notes, worker_name, manager_email, week_start, week_end
  │
  ▼
work_input (解析输入)
  │
  ├─────→ schedule_analysis ──┐
  ├─────→ code_analysis       ├── 4路并行分析
  ├─────→ task_analysis       │
  └─────→ event_extract       ──┘
           │
           ▼ (汇聚等待)
     data_aggregate (汇总数据)
           │
           ▼
     report_compose (生成周报)
           │
           ▼
        pdf_gen (生成PDF)
           │
           ▼
     email_send (发送邮件)
           │
           ▼
     输出: pdf_url, email_sent, statistics
```

## 🚀 快速开始

### 本地运行

```bash
# 运行完整工作流
bash scripts/local_run.sh -m flow

# 运行单个节点
bash scripts/local_run.sh -m node -n schedule_analysis
```

### 启动HTTP服务

```bash
bash scripts/http_run.sh -m http -p 5000
```

## 📝 使用示例

### 输入参数

```json
{
  "work_notes": "本周工作总结：\n\n周一：参加Q2产品评审会...\n周二：修复生产环境bug...",
  "worker_name": "张三",
  "manager_email": "zhangzong@company.com",
  "week_start": "2025-05-05",
  "week_end": "2025-05-09",
  "git_url": "https://github.com/example/project"  // 可选
}
```

### 输出结果

```json
{
  "pdf_url": "https://oss.xxx/weekly_report.pdf",
  "email_sent": true,
  "worker_name": "张三",
  "week_period": "2025-05-05 至 2025-05-09",
  "statistics": {
    "meetings": 5,
    "meeting_hours": 8,
    "commits": 15,
    "lines_changed": 870,
    "tasks_completed": 3,
    "tasks_in_progress": 2,
    "tasks_blocked": 1
  }
}
```

## 📊 生成的周报结构

生成的PDF周报包含以下部分：

- 📋 **周报标题**：员工姓名 + 时间范围
- 📊 **本周数据概览**：会议、代码、任务统计
- ✅ **主要完成事项**：已完成的重要工作
- 🚧 **进行中任务**：当前正在进行的任务及进度
- ⚠️ **风险与问题**：阻塞项和风险预警
- 📅 **下周计划**：基于本周工作的下周规划
- 🏆 **本周亮点**：重要成就和里程碑

## 🛠️ 技术栈

### 核心框架
- **LangGraph**: 工作流编排框架
- **Python**: 主要开发语言

### AI 能力
- **大语言模型**: 
  - `doubao-seed-2-0-lite-260215`: 日程、代码、任务、事件分析（成本优化）
  - `doubao-seed-2-0-pro-260215`: 周报生成（高质量输出）

### 集成服务
- **文档生成**: Markdown → PDF转换
- **邮件服务**: SMTP邮件发送
- **对象存储**: PDF文件托管

## 📁 项目结构

```
.
├── config/                          # 配置文件目录
│   ├── schedule_analysis_llm_cfg.json
│   ├── code_analysis_llm_cfg.json
│   ├── task_analysis_llm_cfg.json
│   ├── event_extract_llm_cfg.json
│   └── report_compose_llm_cfg.json
├── src/
│   ├── graphs/
│   │   ├── state.py                # 状态定义
│   │   ├── graph.py                # 主图编排
│   │   └── nodes/                  # 节点实现
│   │       ├── work_input_node.py
│   │       ├── schedule_analysis_node.py
│   │       ├── code_analysis_node.py
│   │       ├── task_analysis_node.py
│   │       ├── event_extract_node.py
│   │       ├── data_aggregate_node.py
│   │       ├── report_compose_node.py
│   │       ├── pdf_gen_node.py
│   │       └── email_send_node.py
│   ├── tools/
│   ├── utils/
│   └── main.py
├── scripts/                         # 运行脚本
├── AGENTS.md                        # 项目规范文档
└── README.md                        # 本文件
```

## ⚙️ 配置说明

### LLM 配置文件

每个分析节点都有独立的配置文件，包含：
- **model**: 模型ID
- **temperature**: 输出随机性（0.2-0.5）
- **max_completion_tokens**: 最大输出token数
- **sp**: 系统提示词
- **up**: 用户提示词模板

### 修改提示词

直接修改对应的配置文件即可，无需修改代码：

```bash
# 修改日程分析提示词
vim config/schedule_analysis_llm_cfg.json

# 修改周报生成提示词
vim config/report_compose_llm_cfg.json
```

## 🔧 扩展开发

### 新增分析维度

添加新的分析节点只需3步：

1. 创建节点文件 `src/graphs/nodes/new_analysis_node.py`
2. 创建配置文件 `config/new_analysis_llm_cfg.json`
3. 在 `src/graphs/graph.py` 中添加节点和边

### 自定义周报格式

修改 `config/report_compose_llm_cfg.json` 中的 `sp` 字段即可调整周报结构。

## 📈 性能指标

- **总执行时间**: ~9秒
  - 4路并行分析: ~3秒
  - 周报生成: ~3秒
  - PDF生成: ~2秒
  - 邮件发送: ~1秒
- **成本优化**: 80%节点使用lite模型
- **准确率**: 基于LLM的高质量分析

## 🐛 常见问题

### Q: 邮件发送失败怎么办？
A: 检查邮件集成配置是否正确，确保SMTP服务器可访问。邮件发送失败不会中断流程，会记录错误日志。

### Q: 如何查看生成的PDF？
A: 输出中的 `pdf_url` 字段提供了PDF下载链接，有效期24小时。

### Q: 支持哪些邮件服务商？
A: 支持所有标准IMAP/SMTP协议的邮件服务商，如QQ邮箱、163邮箱、阿里企业邮箱等。

## 📄 许可证

本项目仅供内部使用。

## 🤝 贡献

欢迎提交Issue和Pull Request！

---

**注意**: 使用前请确保已配置好邮件集成凭证。详细配置请参考 `AGENTS.md` 文档。
