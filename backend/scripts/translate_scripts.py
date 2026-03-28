import os
import glob
import re

translations = {
    r"Only set Default encoding for text mode (non-binary) where encoding is not specified": "Only set Default encoding for text mode (non-binary) where encoding is not specified",
    r"Disabled OASIS library detailed logs": "Disabled OASIS library detailed logs",
    r"Disabled all OASIS loggers": "Disabled all OASIS loggers",
    r"Simulation directory path": "Simulation directory path",
    r"Disabled OASIS detailed logs": "Disabled OASIS detailed logs",
    r"Dual-platform IPC command handler": "Dual-platform IPC command handler",
    r"Platform name \(\"twitter\" 或 \"reddit\"\)": "Platform name (\"twitter\" or \"reddit\")",
    r"或 \(None, None, None\)": "or (None, None, None)",
    r"Command ID": "Command ID",
    r"If platform is specified, Only interview that platform": "If platform is specified, Only interview that platform",
    r"Batch Interview completed:": "Batch Interview completed:",
    r" content": " content",
    r"Database file path": "Database file path",
    r" mapping": " mapping",
    r"为动作Fill in context info \(post content, usernames, etc.\)": "Fill in context info for action (post content, usernames, etc.)",
    r"Get quoted post comment content (quote_content)": "Get quoted post comment content (quote_content)",
    r"Follow user: add followed user's name": "Follow user: add followed user's name",
    r"Get followee_id from follow table": "Get followee_id from follow table",
    r"Block user: add blocked user's name": "Block user: add blocked user's name",
    r"Get user_id or target_id from action_args": "Get user_id or target_id from action_args",
    r"Post comment: add commented post info": "Post comment: add commented post info",
    r"Context fill failure does not affect main flow": "Context fill failure does not affect main flow",
    r"Action context fill failed:": "Action context fill failed:",
    r"Get post info": "Get post info",
    r"Post ID": "Post ID",
    r"Dict containing content and author_name, or None": "Dict containing content and author_name, or None",
    r"Prioritize name in agent_names": "Prioritize name in agent_names",
    r"Get name from user table": "Get name from user table",
    r"Get user name": "Get user name",
    r"User ID": "User ID",
    r"User name, or None": "User name, or None",
    r"Get comment info": "Get comment info",
    r"Comment ID": "Comment ID",
    r"Support dual LLM config for speeding up parallel simulation:": "Support dual LLM config for speeding up parallel simulation:",
    r"- General config: LLM_API_KEY, LLM_BASE_URL, LLM_MODEL_NAME": "- General config: LLM_API_KEY, LLM_BASE_URL, LLM_MODEL_NAME",
    r"- Boost config (optional): LLM_BOOST_API_KEY, LLM_BOOST_BASE_URL, LLM_BOOST_MODEL_NAME": "- Boost config (optional): LLM_BOOST_API_KEY, LLM_BOOST_BASE_URL, LLM_BOOST_MODEL_NAME",
    r"If boost LLM is configured, parallel simulation can use different API providers for different platforms to improve concurrency.": "If boost LLM is configured, parallel simulation can use different API providers for different platforms to improve concurrency.",
    r"Simulation config dict": "Simulation config dict",
    r"Whether to use boost LLM config (if available)": "Whether to use boost LLM config (if available)",
    r"Check if boost config exists": "Check if boost config exists",
    r"Choose LLM based on params and config": "Choose LLM based on params and config",
    r"Use boost config": "Use boost config",
    r"\[加速LLM\]": "[Boost LLM]",
    r"Use general config": "Use general config",
    r"\[通用LLM\]": "[General LLM]",
    r"如果 \.env 中没有模型名，则使用 config 作为备用": "If model name not in .env, use config as fallback",
    r"Platform simulation result container": "Platform simulation result container",
    r"Simulation config": "Simulation config",
    r"Simulation directory": "Simulation directory",
    r"Action logger": "Action logger",
    r"Main logger": "Main logger",
    r"Result object containing env and agent_graph": "Result object containing env and agent_graph",
    r"初始化\.\.\.": "Initializing...",
    r"Twitter uses general LLM config": "Twitter uses general LLM config",
    r"OASIS Twitter uses CSV format": "OASIS Twitter uses CSV format",
    r"从配置文件获取 Agent 真实名称 mapping（使用 entity_name 而非Default的 Agent_X）": "Get Agent real name mapping from config (use entity_name instead of Default Agent_X)",
    r"If agent not in config, use OASIS Default name": "If agent not in config, use OASIS Default name",
    r"Environment started": "Environment started",
    r"Track last processed rowid in db (use rowid to avoid created_at format divergence)": "Track last processed rowid in db (use rowid to avoid created_at format divergence)",
    r"Log round 0 start (initial event phase)": "Log round 0 start (initial event phase)",
    r"Log round 0 end": "Log round 0 end",
    r"Check if exit signal received": "Check if exit signal received",
    r"Received exit signal, stopping simulation at round (.*)": r"Received exit signal, stopping simulation at round \1",
    r"Log round start regardless of active agents": "Log round start regardless of active agents",
    r"Log round end even if no active agents (actions_count=0)": "Log round end even if no active agents (actions_count=0)",
    r"Get actual executed actions from db and log them": "Get actual executed actions from db and log them",
    r"Note: do not Close environment, keep for Interview usage": "Note: do not Close environment, keep for Interview usage",
    r"Reddit uses boost LLM config (if any, otherwise fallback to general config)": "Reddit uses boost LLM config (if any, otherwise fallback to general config)",
    r"Initialize log config (Disable OASIS logs, clean old files)": "Initialize log config (Disable OASIS logs, clean old files)",
    r"Batch Interview completed:": "Batch Interview completed:",
    r"Create model": "Create model",
    r"Load Agent graph": "Load Agent graph",
    r"Database path": "Database path",
    r"Create environment": "Create environment",
    r"OASIS Twitter uses CSV format": "OASIS Twitter uses CSV format",
    r"Get Profile file path（OASIS Twitter uses CSV format）": "Get Profile file path (OASIS Twitter uses CSV format)",
    r"OASIS environment": "OASIS environment",
    r" Agents": " Agents",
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
    else:
        print(f"No changes in {path}")

scripts = glob.glob(os.path.join(r"c:\Users\benki\Documents\Code\MiroFish\backend\scripts", "*.py"))
for script in scripts:
    translate_file(script)
