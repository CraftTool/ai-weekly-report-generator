# AI 周报自动生成器

## 项目概述
- **名称**: AI Weekly Report Generator
- **功能**: 自动从工作笔记生成专业周报，包含4路并行分析、PDF生成和邮件推送

## 架构特点
- **4路并行分析**: 日程、代码、任务、事件同时分析
- **自动汇聚**: 等待所有分析完成后自动汇聚数据
- **端到端自动化**: 输入笔记 → 分析 → 生成周报 → 邮件发送

## 节点清单

| 节点名 | 文件位置 | 类型 | 功能描述 | 分支逻辑 | 配置文件 |
|-------|---------|------|---------|---------|---------|
| work_input | `nodes/work_input_node.py` | task | 解析用户输入和配置信息 | - | - |
| schedule_analysis | `nodes/schedule_analysis_node.py` | agent | 从工作笔记提取会议、日程安排 | - | `config/schedule_analysis_llm_cfg.json` |
| code_analysis | `nodes/code_analysis_node.py` | agent | 从工作笔记提取代码提交记录 | - | `config/code_analysis_llm_cfg.json` |
| task_analysis | `nodes/task_analysis_node.py` | agent | 从工作笔记提取任务进展情况 | - | `config/task_analysis_llm_cfg.json` |
| event_extract | `nodes/event_extract_node.py` | agent | 从工作笔记提取关键事件 | - | `config/event_extract_llm_cfg.json` |
| data_aggregate | `nodes/data_aggregate_node.py` | task | 汇总4路分析结果，生成统计数据 | - | - |
| report_compose | `nodes/report_compose_node.py` | agent | 生成专业Markdown格式周报 | - | `config/report_compose_llm_cfg.json` |
| pdf_gen | `nodes/pdf_gen_node.py` | task | 将周报Markdown转为PDF | - | - |
| email_send | `nodes/email_send_node.py` | task | 发送周报PDF到上级邮箱 | - | - |

**类型说明**: task(普通任务节点) / agent(大模型节点)

## 工作流图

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
     输出: pdf_url, email_sent
```

## 技能使用

### 大语言模型 (LLM)
- **使用节点**: schedule_analysis, code_analysis, task_analysis, event_extract, report_compose
- **模型配置**:
  - 分析节点: `doubao-seed-2-0-lite-260215` (成本优化)
  - 周报生成: `doubao-seed-2-0-pro-260215` (高质量输出)

### 文档生成
- **使用节点**: pdf_gen
- **功能**: 将Markdown格式的周报转换为PDF并上传到对象存储

### 邮件
- **使用节点**: email_send
- **功能**: 通过SMTP发送包含周报PDF链接的邮件

## 配置文件

| 配置文件 | 用途 | 模型 | 温度 |
|---------|------|------|------|
| `schedule_analysis_llm_cfg.json` | 日程分析 | doubao-seed-2-0-lite | 0.2 |
| `code_analysis_llm_cfg.json` | 代码分析 | doubao-seed-2-0-lite | 0.2 |
| `task_analysis_llm_cfg.json` | 任务分析 | doubao-seed-2-0-lite | 0.2 |
| `event_extract_llm_cfg.json` | 事件提取 | doubao-seed-2-0-lite | 0.2 |
| `report_compose_llm_cfg.json` | 周报合成 | doubao-seed-2-0-pro | 0.5 |

## 输入输出

### 输入 (GraphInput)
```json
{
  "work_notes": "本周工作笔记...",
  "worker_name": "张三",
  "manager_email": "zhangzong@company.com",
  "week_start": "2025-05-05",
  "week_end": "2025-05-09",
  "git_url": "https://github.com/xxx" // 可选
}
```

### 输出 (GraphOutput)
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

## 执行时序

1. **work_input**: 解析输入配置 (~毫秒级)
2. **4路并行分析**: 日程/代码/任务/事件同时分析 (~3秒)
3. **data_aggregate**: 数据汇聚 (~毫秒级)
4. **report_compose**: 周报生成 (~3秒)
5. **pdf_gen**: PDF生成 (~2秒)
6. **email_send**: 邮件发送 (~1秒)

**总计**: 约9秒完成周报生成并发送

## 扩展性

### 新增分析维度
只需添加新的节点 + 一条边到汇聚节点：

```python
# 添加新分析节点
builder.add_node("new_analysis", new_analysis_node, metadata={"type": "agent", "llm_cfg": "config/new_llm_cfg.json"})
builder.add_edge("work_input", "new_analysis")

# 更新汇聚边
builder.add_edge(
    ["schedule_analysis", "code_analysis", "task_analysis", "event_extract", "new_analysis"],
    "data_aggregate"
)
```

### 调整模型配置
修改对应的配置文件即可，无需修改代码。

## 注意事项

1. **并行执行**: 4个分析节点会并行执行，提升效率
2. **汇聚等待**: data_aggregate会等待所有分析节点完成后才执行
3. **错误处理**: 邮件发送失败不会中断流程，会记录错误
4. **成本优化**: 4/5的分析节点使用lite模型，仅周报生成使用pro模型
