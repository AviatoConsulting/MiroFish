import os

file_path = r'c:\Users\benki\Documents\Code\MiroFish\frontend\src\components\Step4Report.vue'

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

replacements = {
    "<!-- Section Content Generated (内容生成完成，但整个章节可能还没完成) -->": "<!-- Section Content Generated (content generated, but chapter may not be fully complete) -->",
    "<!-- Section Complete (章节生成完成) -->": "<!-- Section Complete -->",
    "<!-- 当是最终答案时，显示特殊提示 -->": "<!-- Show special hint when it's the final answer -->",
    "// 保存按钮相对于视口的位置": "// Save button position relative to viewport",
    "// 切换状态": "// Switch state",
    "// 等待 DOM 更新后，调整滚动位置以保持按钮在相同位置": "// Wait for DOM update, adjust scroll position to keep button in same place",
    "// 调整滚动位置": "// Adjust scroll position",
    "// 只有已完成的章节才能折叠": "// Only completed chapters can be collapsed",
    "// 灯泡图标 - 代表洞察": "// Lightbulb icon - represents insight",
    "// 地球图标 - 代表全景搜索": "// Globe icon - represents panorama search",
    "// 用户图标 - 代表对话": "// Users icon - represents conversation",
    "// 闪电图标 - 代表快速": "// Zap icon - represents fast",
    "// 图表图标 - 代表统计": "// Chart icon - represents statistics",
    "// 数据库图标 - 代表实体": "// Database icon - represents entity",
    "// 提取分析问题": "// Extract analysis question",
    "// 提取预测场景": "// Extract prediction scenario",
    "// 提取统计数据 - 匹配\"相关预测事实: X条\"格式": "// Extract statistics - match 'Related facts: X' format",
    "// 提取子问题 - 完整提取，不限制数量": "// Extract sub-questions - extract fully, no quantity limit",
    "// 提取关键事实 - 完整提取，不限制数量": "// Extract key facts - extract fully, no quantity limit",
    "// 提取核心实体 - 完整提取，包含摘要和相关事实数": "// Extract core entities - extract fully, including summary and related fact count",
    "// 按 \"- **\" 分割实体块": "// Split entity blocks by '- **'",
    "// 提取关系链 - 完整提取，不限制数量": "// Extract relationship chains - extract fully, no quantity limit",
    "// 提取查询": "// Extract query",
    "// 提取统计数据": "// Extract statistics",
    "分析问题": "Analysis Question",
    "预测场景": "Prediction Scenario",
    "相关预测事实": "Related Prediction Facts",
    "涉及实体": "Involved Entities",
    "关系链": "Relationship Chain",
    "### 分析的子问题": "### Analyzed Sub-questions",
    "### 【关键事实】": "### [Key Facts]",
    "### 【核心实体】": "### [Core Entities]",
    "### 【关系链】": "### [Relationship Chains]",
    "摘要": "Summary",
    "相关事实": "Related Facts",
    "查询": "Query",
    "总节点数": "Total Nodes",
    "总边数": "Total Edges",
    "内容生成完成，但整个章节可能还没完成": "Content generated, but chapter may not be fully complete",
    "章节生成完成": "Chapter generation complete"
}

for k, v in replacements.items():
    content = content.replace(k, v)

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print('Translation complete')
