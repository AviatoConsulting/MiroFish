import os

file_path = r'c:\Users\benki\Documents\Code\MiroFish\frontend\src\components\Step5Interaction.vue'

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

replacements = {
    '正在生成{{ section.title }}...': 'Generating {{ section.title }}...',
    '与Report Agent对话': 'Chat with Report Agent',
    "{{ selectedAgent ? selectedAgent.username : '与世界中任意个体对话' }}": "{{ selectedAgent ? selectedAgent.username : 'Chat with any individual in the world' }}",
    '选择对话对象': 'Select Chat Target',
    "{{ agent.profession || '未知职业' }}": "{{ agent.profession || 'Unknown Profession' }}",
    '发送问卷调查到世界中': 'Send survey into the world',
    '报告生成智能体的快速对话版本，可调用 4 种专业工具，拥有MiroFish的完整记忆': 'Fast chat version of Report Agent, can use 4 pro tools, has full MiroFish memory',
    'InsightForge 深度归因': 'InsightForge Deep Attribution',
    '对齐现实世界种子数据与模拟环境状态，结合Global/Local Memory机制，提供跨时空的深度归因分析': 'Aligns real-world seeds with sim state, using Global/Local Memory. Cross-time deep attribution',
    'PanoramaSearch 全景追踪': 'PanoramaSearch Full-view Tracking',
    '基于图结构的广度遍历算法，重构事件传播路径，捕获全量信息流动的拓扑结构': 'Graph-based breadth-first traversal, reconstructs event propagation. Captures full info topology',
    'QuickSearch 快速检索': 'QuickSearch Fast Retrieval',
    '基于 GraphRAG 的即时查询接口，优化索引效率，用于快速提取具体的节点属性与离散事实': 'GraphRAG-based instant query interface for fast node attributes & discrete facts extraction',
    'InterviewSubAgent 虚拟访谈': 'InterviewSubAgent Virtual Interview',
    '自主式访谈，能够并行与模拟世界中个体进行多轮对话，采集非结构化的观点数据与心理状态': 'Autonomous interviews, parallel multi-round chats with sim individuals. Collects unstructured views',
    "{{ selectedAgent.profession || '未知职业' }}": "{{ selectedAgent.profession || 'Unknown Profession' }}",
    '简介': 'Bio',
    "{{ chatTarget === 'report_agent' ? '与 Report Agent 对话，深入了解报告内容' : '与模拟个体对话，了解他们的观点' }}": "{{ chatTarget === 'report_agent' ? 'Chat with Report Agent for deep insights' : 'Chat with sim agents to learn their views' }}",
    '输入您的问题...': 'Enter your question...',
    '选择调查对象': 'Select Survey Targets',
    '已选 ': 'Selected ',
    '全选': 'Select All',
    '清空': 'Clear',
    '问卷问题': 'Survey Question',
    '输入您想问所有被选中对象的问题...': 'Enter the question you want to ask all selected targets...',
    '发送问卷': 'Send Survey',
    '调查结果': 'Survey Results',
    ' 条回复': ' replies',
    "{{ result.profession || '未知职业' }}": "{{ result.profession || 'Unknown Profession' }}",
    "// 保存当前对话记录到缓存": "// Save current chat history to cache",
    "// 保存当前对话记录": "// Save current chat history",
    "// 恢复 Report Agent 的对话记录": "// Restore Report Agent chat history",
    "// 恢复该 Agent 的对话记录": "// Restore Agent chat history",
    "addLog(`选择对话对象: ${agent.username}`)": "addLog(`Selected chat target: ${agent.username}`)",
    "// 处理列表 - 支持子列表": "// Handle lists - support sub-lists",
    "// 包装无序列表": "// Wrap unordered lists",
    "// 包装有序列表": "// Wrap ordered lists",
    "// 清理列表项之间的所有空白": "// Clear whitespace between list items",
    "// 清理列表开始标签后的空白": "// Clear whitespace after list start tag",
    "// 清理列表结束标签前的空白": "// Clear whitespace before list end tag",
    "// 清理块级元素前后的 <br> 标签": "// Clear <br> tags around block elements",
    "// 清理 <p><br> 紧跟块级元素的情况（多余空行导致）": "// Clear <p><br> immediately following block elements",
    "// 清理连续的 <br> 标签": "// Clear consecutive <br> tags",
    "// 清理块级元素后紧跟的段落开始标签前的 <br>": "// Clear <br> before paragraph start tags following block elements",
    "// 修复非连续有序列表的编号：当单项 <ol> 被段落内容隔开时，保持编号递增": "// Fix non-consecutive ordered list numbering",
    "addLog(`发送失败: ${err.message}`)": "addLog(`Send failed: ${err.message}`)",
    "`抱歉，发生了错误: ${err.message}`": "`Sorry, an error occurred: ${err.message}`",
    "// 自动保存对话记录到缓存": "// Auto-save chat history to cache",
    "addLog(`向 Report Agent 发送: ${message.substring(0, 50)}...`)": "addLog(`Send to Report Agent: ${message.substring(0, 50)}...`)",
    "res.data.response || res.data.answer || '无响应'": "res.data.response || res.data.answer || 'No response'",
    "addLog('Report Agent 已回复')": "addLog('Report Agent replied')",
    "throw new Error('请先选择一个模拟个体')": "throw new Error('Please select a simulation object first')",
    "addLog(`向 ${selectedAgent.value.username} 发送: ${message.substring(0, 50)}...`)": "addLog(`Send to ${selectedAgent.value.username}: ${message.substring(0, 50)}...`)",
    ".map(msg => `${msg.role === 'user' ? '提问者' : '你'}：${msg.content}`)": ".map(msg => `${msg.role === 'user' ? 'Questioner' : 'You'}: ${msg.content}`)",
    " prompt = `以下是我们之前的对话：\\n${historyContext}\\n\\n现在我的新问题是：${message}`": " prompt = `Here is our previous conversation:\\n${historyContext}\\n\\nNow my new question is: ${message}`",
    "// 正确的数据路径: res.data.result.results 是一个对象字典": "// Correct data path: res.data.result.results is an object dict",
    "// 格式: {\"twitter_0\": {...}, \"reddit_0\": {...}} 或单平台 {\"reddit_0\": {...}}": "// Format: {\"twitter_0\": {...}, \"reddit_0\": {...}} or single platform {\"reddit_0\": {...}}",
    "// 将对象字典转换为数组，优先获取 reddit 平台的回复": "// Convert object dict to array, prioritize reddit platform reply",
    "// 优先使用 reddit 平台回复，其次 twitter": "// Prioritize reddit platform reply, then twitter",
    "// 兼容数组格式": "// Compatible with array format",
    "addLog(`${selectedAgent.value.username} 已回复`)": "addLog(`${selectedAgent.value.username} replied`)",
    "throw new Error('无响应数据')": "throw new Error('No response data')",
    "发送问卷给": "Send survey to",
    " 个对象...": " targets...",
    "收到 ": "Received ",
    "问卷发送失败: ": "Survey send failed: ",
    "加载报告数据: ": "Load report data: ",
    "加载报告失败: ": "Report load failed: ",
    "报告数据加载完成": "Report data loaded",
    "加载报告日志失败: ": "Report log load failed: ",
    "加载了 ": "Loaded ",
    " 个模拟个体": " sim agents",
    "加载模拟个体失败: ": "Sim agent load failed: ",
    "Step5 深度互动初始化": "Step5 Deep Interaction init",
    "// 聊天/问卷区域的引用样式": "// Chat/Survey area quote style",
    "无响应": "No response",
    "请求失败": "Request failed"
}

for k, v in replacements.items():
    content = content.replace(k, v)

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print('Translation complete')
