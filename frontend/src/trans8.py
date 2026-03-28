import os
import re

file_path = r'c:\Users\benki\Documents\Code\MiroFish\frontend\src\components\Step4Report.vue'

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

replacements = {
    "当前有效事实": "Current Valid Facts",
    "历史/过期事实": "Historical/Expired Facts",
    "提取当前有效事实 - 完整提取，不限制数量": "Extract current valid facts - fully extract, no quantity limit",
    "移除编号和引号": "Remove numbers and quotes",
    "提取历史/过期事实 - 完整提取，不限制数量": "Extract historical/expired facts - fully extract, no quantity limit",
    "提取Involved Entities - 完整提取，不限制数量": "Extract Involved Entities - fully extract, no quantity limit",
    "提取采访主题": "Extract interview topic",
    "采访主题": "Interview Topic",
    "提取采访人数（如 \"5 / 9 位模拟Agent\"）": "Extract interviewee count (e.g. '5 / 9 simulated Agents')",
    "采访人数": "Interviewee Count",
    "位模拟": " simulated ",
    "提取采访对象选择理由": "Extract reason for selecting interviewee",
    "采访对象选择理由": "Reason for selecting interviewee",
    "解析每个人的选择理由": "Parse reason for each person",
    "格式1: 数字. **名字（index=X）**：理由": "Format 1: Number. **Name (index=X)**: Reason",
    "例如: 1. **校友_345（index=1）**：作为武大校友...": "Example: 1. **Alumni_345 (index=1)**: As a given alumni...",
    "格式2: - 选择名字（index X）：理由": "Format 2: - Select Name (index X): Reason",
    "例如: - 选择家长_601（index 0）：作为家长群体代表...": "Example: - Select Parent_601 (index 0): As a representative...",
    "格式3: - **名字（index X）**：理由": "Format 3: - **Name (index X)**: Reason",
    "例如: - **家长_601（index 0）**：作为家长群体代表...": "Example: - **Parent_601 (index 0)**: As a representative...",
    "保存上一个人的理由": "Save previous person's reason",
    "开始新的人": "Start a new person",
    "未选": "Not selected",
    "综上": "Summary",
    "最终选择": "Final Selection",
    "选择": "Select",
    "理由的续行（排除结尾总结段落）": "Continuation of reason (exclude ending summary paragraph)",
    "保存最后一个人的理由": "Save last person's reason",
    "提取每个采访记录": "Extract each interview record",
    "采访实录": "Interview Transcript",
    "采访": "Interview",
    "提取标题（如 \"学生\"、\"教育从业者\" 等）": "Extract title (e.g. 'Student', 'Educator', etc.)",
    "教育从业者": "Educator",
    "学生": "Student",
    "等": "etc.",
    "提取姓名和角色": "Extract name and role",
    "设置该人的选择理由": "Set selection reason for this person",
    "提取简介": "Extract bio",
    "简介": "Bio",
    "提取问题列表": "Extract question list",
    "按数字编号分割问题": "Split questions by number",
    "如果第一个问题前面有\"1.\"，需要特殊处理": "If first question is preceded by '1.', requires special handling",
    "提取回答 - 分Twitter和Reddit": "Extract answers - separate Twitter and Reddit",
    "分离Twitter和Reddit回答": "Separate Twitter and Reddit answers",
    "平台回答": " Platform Answer",
    "平台回退逻辑（兼容旧格式：只有一个平台标记的情况）": "Platform fallback logic (compatible with old formats: only one platform tag)",
    "只有 Reddit 回答，仅在非占位文本时复制为默认显示": "Only Reddit answer, copy as default display only for non-placeholder text",
    "只有 Twitter 回答，仅在非占位文本时复制为默认显示": "Only Twitter answer, copy as default display only for non-placeholder text",
    "该平台未获得回复": "No reply received from this platform",
    "没有分平台标记（极旧格式），整体作为回答": "No separate platform tags (very old format), interpret as a single answer",
    "提取关键引言（兼容多种引号格式）": "Extract key quote (compatible with multiple quote formats)",
    "关键引言": "Key Quote",
}

# General regex for any remaining Chinese characters that are inside comments.
# Doing exact matches for the specific domains above first.
for k, v in replacements.items():
    content = content.replace(k, v)

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print('Translation complete')
