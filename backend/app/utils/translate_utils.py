import os
import glob
import re

translations = {
    # services/zep_tools.py
    r"Interview topic: ": "Interview topic: ",
    r"Interview content:\n": "Interview content:\n",
    r"Please generate interview summary.": "Please generate interview summary.",
    r"Failed to generate interview summary:": "Failed to generate interview summary:",
    r"Fallback: simple concatenation": "Fallback: simple concatenation",
    r"共采访了([0-9]+)位受访者，包括：": r"Interviewed \1 respondents, including: ",
    
    # services/__init__.py
    r"Business Service Module": "Business Service Module",
    
    # utils/file_parser.py
    r"File parser tool": "File parser tool",
    r"Supports text extraction from PDF, Markdown, TXT files": "Supports text extraction from PDF, Markdown, TXT files",
    r"Reads text files, automatically detects encoding if UTF-8 fails.": "Reads text files, automatically detects encoding if UTF-8 fails.",
    r"Adopts multi-level fallback strategy:": "Adopts multi-level fallback strategy:",
    r"First try UTF-8 decoding": "First try UTF-8 decoding",
    r"Use charset_normalizer to detect encoding": "Use charset_normalizer to detect encoding",
    r"Fallback to chardet for encoding detection": "Fallback to chardet for encoding detection",
    r"最终使用 UTF-8 \+ errors='replace' 兜底": "Finally use UTF-8 + errors='replace' as fallback",
    r"File path": "File path",
    r"Decoded text content": "Decoded text content",
    r"First try UTF-8": "First try UTF-8",
    r"尝试Use charset_normalizer to detect encoding": "Try to detect encoding using charset_normalizer",
    r"Fallback to chardet": "Fallback to chardet",
    r"最终兜底：使用 UTF-8 \+ replace": "Final fallback: use UTF-8 + replace",
    r"File Parser": "File Parser",
    r"Extract text from file": "Extract text from file",
    r"Extracted text content": "Extracted text content",
    r"File not found:": "File not found:",
    r"Unsupported file format:": "Unsupported file format:",
    r"Cannot process file format:": "Cannot process file format:",
    r"Extract text from PDF": "Extract text from PDF",
    r"Requires PyMuPDF to be installed: pip install PyMuPDF": "Requires PyMuPDF to be installed: pip install PyMuPDF",
    r"Extract text from Markdown, support auto encoding detection": "Extract text from Markdown, support auto encoding detection",
    r"Extract text from TXT, support auto encoding detection": "Extract text from TXT, support auto encoding detection",
    r"Extract text from multiple files and merge": "Extract text from multiple files and merge",
    r"File path列表": "File path list",
    r"Merged text": "Merged text",
    r"Document": "Document",
    r"Extraction failed:": "Extraction failed:",
    r"Split text into chunks": "Split text into chunks",
    r"Original text": "Original text",
    r"Character count per chunk": "Character count per chunk",
    r"Overlap character count": "Overlap character count",
    r"Text chunks list": "Text chunks list",
    r"Try to split at sentence boundaries": "Try to split at sentence boundaries",
    r"Find nearest sentence terminator": "Find nearest sentence terminator",
    r"Next chunk starts from overlap position": "Next chunk starts from overlap position",
    
    # utils/llm_client.py
    r"LLM Client Wrapper": "LLM Client Wrapper",
    r"Unify OpenAI format calls": "Unify OpenAI format calls",
    r"LLM Client": "LLM Client",
    r"LLM_API_KEY not configured": "LLM_API_KEY not configured",
    r"Send chat request and return JSON": "Send chat request and return JSON",
    r"Send chat request": "Send chat request",
    r"Message list": "Message list",
    r"Temperature param": "Temperature param",
    r"Max token count": "Max token count",
    r"Response format (e.g. JSON mode)": "Response format (e.g. JSON mode)",
    r"Model response text": "Model response text",
    r"部分模型（如MiniMax M2\.5）会在content中包含<think>思考内容，需要移除": "Some models (e.g. MiniMax M2.5) include <think> content in content, needs removal",
    r"Parsed JSON object": "Parsed JSON object",
    r"Clear markdown code block tags": "Clear markdown code block tags",
    r"Invalid JSON format returned by LLM:": "Invalid JSON format returned by LLM:",
    
    # utils/logger.py
    r"Logger config module": "Logger config module",
    r"Provide unified log management, outputting to console and file simultaneously": "Provide unified log management, outputting to console and file simultaneously",
    r"Ensure stdout/stderr use UTF-8 encoding": "Ensure stdout/stderr use UTF-8 encoding",
    r"Solve Windows console Chinese garbled issue": "Solve Windows console Chinese garbled issue",
    r"Reconfigure stdout to UTF-8 on Windows": "Reconfigure stdout to UTF-8 on Windows",
    r"Log directory": "Log directory",
    r"Setup logger": "Setup logger",
    r"Logger name": "Logger name",
    r"Log level": "Log level",
    r"Configured logger": "Configured logger",
    r"确保Log directory存在": "Ensure log directory exists",
    r"Create logger": "Create logger",
    r"Prevent logs from propagating to root logger, avoid duplicate output": "Prevent logs from propagating to root logger, avoid duplicate output",
    r"If handlers exist, do not add duplicates": "If handlers exist, do not add duplicates",
    r"Log format": "Log format",
    r"文件处理器 \- 详细日志（按日期命名，带轮转）": "File handler - detailed log (named by date, rotated)",
    r"控制台处理器 \- 简洁日志（INFO及以上）": "Console handler - concise log (INFO and above)",
    r"Ensure UTF-8 encoding on Windows to avoid garbled Chinese": "Ensure UTF-8 encoding on Windows to avoid garbled Chinese",
    r"Add handlers": "Add handlers",
    r"Get logger (create if not exists)": "Get logger (create if not exists)",
    r"Logger instance": "Logger instance",
    r"Create default logger": "Create default logger",
    r"Convenience method": "Convenience method",
    
    # utils/retry.py
    r"API call retry mechanism": "API call retry mechanism",
    r"Retry logic for handling LLM and other external API calls": "Retry logic for handling LLM and other external API calls",
    r"Retry decorator with exponential backoff": "Retry decorator with exponential backoff",
    r"Max retry count": "Max retry count",
    r"Initial delay (seconds)": "Initial delay (seconds)",
    r"Max delay (seconds)": "Max delay (seconds)",
    r"Backoff factor": "Backoff factor",
    r"Whether to add random jitter": "Whether to add random jitter",
    r"Exception types to retry": "Exception types to retry",
    r"Callback function on retry": "Callback function on retry",
    r"Function (.*) still failed after (.*) retries:": r"Function \1 still failed after \2 retries:",
    r"Calculate delay": "Calculate delay",
    r"Function (.*) failed on attempt (.*): (.*),": r"Function \1 failed on attempt \2: \3,",
    r"秒后重试\.\.\.": " seconds before retrying...",
    r"Async version of retry decorator": "Async version of retry decorator",
    r"异步Function (.*) still failed after (.*) retries:": r"Async function \1 still failed after \2 retries:",
    r"异步Function (.*) failed on attempt (.*): (.*),": r"Async function \1 failed on attempt \2: \3,",
    r"Retryable API client wrapper": "Retryable API client wrapper",
    r"Execute function call and retry on failure": "Execute function call and retry on failure",
    r"Function to call": "Function to call",
    r"Function arguments": "Function arguments",
    r"Function keyword arguments": "Function keyword arguments",
    r"Function return value": "Function return value",
    r"API call still failed after (.*) retries:": r"API call still failed after \1 retries:",
    r"API call failed on attempt (.*): (.*),": r"API call failed on attempt \1: \2,",
    r"Batch call and retry each failed item individually": "Batch call and retry each failed item individually",
    r"List of items to process": "List of items to process",
    r"Process function, receives single item as param": "Process function, receives single item as param",
    r"Whether to continue processing other items after single item failure": "Whether to continue processing other items after single item failure",
    r"\(成功结果列表, 失败项列表\)": "(Success results list, failed items list)",
    r"Failed processing item (.*):": r"Failed processing item \1:",
    
    # utils/zep_paging.py
    r"Zep Graph pagination reading tool.": "Zep Graph pagination reading tool.",
    r"Zep node/edge list interface uses UUID cursor pagination,": "Zep node/edge list interface uses UUID cursor pagination,",
    r"This module wraps auto-pagination logic (including single-page retry), transparently returning complete list to caller.": "This module wraps auto-pagination logic (including single-page retry), transparently returning complete list to caller.",
    r"Single page request, retry with exponential backoff on failure. Only retries network/IO transient errors.": "Single page request, retry with exponential backoff on failure. Only retries network/IO transient errors.",
    r"Paginate to get graph nodes, returning up to max_items (default 2000). Built-in retry for each page request.": "Paginate to get graph nodes, returning up to max_items (default 2000). Built-in retry for each page request.",
    r"Paginate to get all graph edges, returning complete list. Built-in retry for each page request.": "Paginate to get all graph edges, returning complete list. Built-in retry for each page request.",
    
    # utils/__init__.py
    r"Tools Module": "Tools Module"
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

# Run against utils
scripts = glob.glob(os.path.join(r"c:\Users\benki\Documents\Code\MiroFish\backend\app\utils", "*.py"))
# Add the specific service files
scripts.extend([
    r"c:\Users\benki\Documents\Code\MiroFish\backend\app\services\zep_tools.py",
    r"c:\Users\benki\Documents\Code\MiroFish\backend\app\services\__init__.py"
])

for script in scripts:
    translate_file(script)
