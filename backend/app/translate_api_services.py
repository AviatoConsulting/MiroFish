import os
import glob
import re

translations = {
    # services/zep_tools.py & general mappings
    r"检查API调用是否成功": "Check if API call is successful",
    r"未知错误": "Unknown error",
    r"采访API返回失败:": "Interview API returned failure:",
    r"采访API调用失败：(.*)。请检查OASIS模拟环境状态。": r"Interview API call failed: \1. Please check OASIS simulation environment status.",
    r"解析API返回结果，构建AgentInterview对象": "Parse API return results, build AgentInterview struct",
    r"双平台模式返回格式:": "Dual platform returns format:",
    r"未知": "Unknown",
    r"获取该Agent在两个平台的采访结果": "Get this Agent's interview results on both platforms",
    r"清理可能的工具调用 JSON 包裹": "Clean up potential tool call JSON wrapping",
    r"始终输出双平台标记": "Always output dual platform markers",
    r"（该平台未获得回复）": "(No reply from this platform)",
    r"【Twitter平台回答】": "[Twitter Platform Answer]",
    r"【Reddit平台回答】": "[Reddit Platform Answer]",
    r"提取关键引言（从两个平台的回答中）": "Extract key quotes (from both platforms' answers)",
    r"清理响应文本：去掉标记、编号、Markdown 等干扰": "Clean response text: remove markers, numbers, Markdown, etc.",
    r"问题(\d+)[：:]": r"Question\1:",
    r"策略1（主）: 提取完整的有实质内容的句子": "Strategy 1 (Primary): Extract complete sentences with substantial content",
    r"问题": "Question",
    r"策略2（补充）: 正确配对的中文引号「」内长文本": "Strategy 2 (Fallback): Long text within properly paired quotes",
    r"扩大bio长度限制": "Expand bio length limit",
    r"模拟环境未运行": "Simulation environment not running",
    r"采访API调用失败（环境未运行？）:": "Interview API call failed (environment not running?):",
    r"采访失败：(.*)。模拟环境可能已关闭，请确保OASIS环境正在运行。": r"Interview failed: \1. Simulation env may be closed, ensure OASIS env is running.",
    r"采访API调用异常:": "Interview API call exception:",
    r"采访过程发生错误：": "Interview process error:",
    r"生成采访摘要": "Generate interview summary",
    r"InterviewAgents完成: 采访了 (.*) 个Agent（双平台）": r"InterviewAgents completed: Interviewed \1 Agents (dual platform)",
    r"清理 Agent 回复中的 JSON 工具调用包裹，提取实际内容": "Clean JSON tool call wrapping in Agent replies, extract actual content",
    r"加载模拟的Agent人设文件": "Load simulated Agent persona file",
    r"构建人设File path": "Construct persona file path",
    r"优先尝试读取Reddit JSON格式": "Prioritize reading Reddit JSON format",
    r"从 reddit_profiles\.json 加载了 (.*) 个人设": r"Loaded \1 personas from reddit_profiles.json",
    r"读取 reddit_profiles\.json 失败:": "Failed to read reddit_profiles.json:",
    r"尝试读取Twitter CSV格式": "Try to read Twitter CSV format",
    r"CSV格式转换为统一格式": "Convert CSV format to unified format",
    r"从 twitter_profiles\.csv 加载了 (.*) 个人设": r"Loaded \1 personas from twitter_profiles.csv",
    r"读取 twitter_profiles\.csv 失败:": "Failed to read twitter_profiles.csv:",
    r"使用LLM选择要采访的Agent": "Use LLM to select Agent for interview",
    r"选中Agent的完整信息列表": "Complete info list of selected Agent",
    r"选中Agent的索引列表（用于API调用）": "Selected Agent index list (for API call)",
    r"选择理由": "Reasoning",
    r"构建Agent摘要列表": "Build Agent summary list",
    r"你是一个专业的采访策划专家。你的任务是根据采访需求，从模拟Agent列表中选择最适合采访的对象。": "You are a professional interview planning expert. Task: select most suitable candidates from simulated Agent list based on interview needs.",
    r"选择标准：": "Selection Criteria:",
    r"Agent的身份/职业与采访主题相关": "1. Agent's identity/profession is relevant to the interview topic",
    r"Agent可能持有独特或有价值的观点": "2. Agent may hold unique or valuable perspectives",
    r"选择多样化的视角（如：支持方、反对方、中立方、专业人士等）": "3. Select diverse perspectives (e.g., supporters, opponents, neutrals, professionals, etc.)",
    r"优先选择与事件直接相关的角色": "4. Prioritize roles directly related to the event",
    r"返回JSON格式：": "Return JSON format:",
    r"\[选中Agent的索引列表\]": "[selected agent index list]",
    r"选择理由说明": "Reasoning explanation",
    r"采访需求：": "Interview needs:\n",
    r"模拟背景：": "Simulation Background:\n",
    r"未提供": "Not provided",
    r"可选择的Agent列表（共(.*)个）：": r"Selectable Agent list (\1 total):",
    r"请选择最多(.*)个最适合采访的Agent，并说明选择理由。": r"Please select up to \1 most suitable Agents for the interview, and state your reasoning.",
    r"基于相关性自动选择": "Automatically selected based on relevance",
    r"获取选中的Agent完整信息": "Get fully detailed information of selected agent",
    r"LLM选择Agent失败，使用默认选择:": "LLM failed to select Agent, using default selection:",
    r"降级：选择前N个": "Downgrade: select first N",
    r"使用默认选择策略": "Use default selection strategy",
    r"使用LLM生成采访问题": "Use LLM to generate interview questions",
    r"你是一个专业的记者/采访者。根据采访需求，生成3-5个深度采访问题。": "You are a professional journalist/interviewer. Generate 3-5 in-depth interview questions based on the interview needs.",
    r"问题要求：": "Question requirements:",
    r"开放性问题，鼓励详细回答": "1. Open-ended questions, encouraging detailed answers",
    r"针对不同角色可能有不同答案": "2. Different roles may have different answers",
    r"涵盖事实、观点、感受等多个维度": "3. Cover multiple dimensions such as facts, opinions, feelings, etc.",
    r"语言自然，像真实采访一样": "4. Natural language, like a real interview",
    r"每个问题控制在50字以内，简洁明了": "5. Keep each question within 50 chars, clear and concise",
    r"直接提问，不要包含背景说明或前缀": "6. Direct questioning, do not include background or prefixes",
    r"\[\"问题1\", \"问题2\", \.\.\.\]": "[\"Question1\", \"Question2\", ...]",
    r"采访对象角色：": "Interview object roles: ",
    r"请生成3-5个采访问题。": "Please generate 3-5 interview questions.",
    r"关于(.*)，您有什么看法？": r"What are your thoughts on \1?",
    r"生成采访问题失败:": "Failed to generate interview questions:",
    r"关于(.*)，您的观点是什么？": r"What is your point of view regarding \1?",
    r"这件事对您或您所代表的群体有什么影响？": "How does this matter impact you or the group you represent?",
    r"您认为应该如何解决或改进这个问题？": "How do you think this issue should be resolved or improved?",
    r"未完成任何采访": "No interviews completed",
    r"收集所有采访内容": "Collect all interview content",
    r"你是一个专业的新闻编辑。请根据多位受访者的回答，生成一份采访摘要。": "You are a professional news editor. Please generate an interview summary based on the answers of multiple respondents.",
    r"摘要要求：": "Summary requirements:",
    r"提炼各方主要观点": "1. Extract main viewpoints of all parties",
    r"指出观点的共识和分歧": "2. Point out consensus and divergence of viewpoints",
    r"突出有价值的引言": "3. Highlight valuable quotes",
    r"客观中立，不偏袒任何一方": "4. Objective and neutral, do not favor any party",
    r"控制在1000字内": "5. Keep within 1000 chars",
    r"格式约束（必须遵守）：": "Format constraints (must follow):",
    r"使用纯文本段落，用空行分隔不同部分": "- Use plain text paragraphs, separate different parts with empty lines",
    r"不要使用Markdown标题（如#、##、###）": "- Do not use Markdown headers (e.g., #, ##, ###)",
    r"不要使用分割线（如---、\*\*\*）": "- Do not use separators (e.g., ---, ***)",
    r"引用受访者原话时使用中文引号「」": "- Keep language formal",
    r"可以使用\*\*加粗\*\*标记关键词，但不要使用其他Markdown语法": "- You can use **bold** to highlight keywords, but do not use other Markdown syntax",
}

def translate_file(path):
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()

    original = content
    for pattern, replacement in translations.items():
        if callable(replacement):
            content = re.sub(pattern, replacement, content)
        else:
            content = re.sub(pattern, replacement, content)
            
    if content != original:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Translated {path}")

# Run against api and services directories
for d in ['api', 'services']:
    for root, dirs, files in os.walk(os.path.join(r"c:\Users\benki\Documents\Code\MiroFish", "backend", "app", d)):
        for f in files:
            if f.endswith('.py'):
                translate_file(os.path.join(root, f))
