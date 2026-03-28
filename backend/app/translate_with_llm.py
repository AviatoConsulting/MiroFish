import os
import re
from openai import OpenAI
from dotenv import load_dotenv

env_path = os.path.join(os.path.dirname(__file__), '..', '.env')
load_dotenv(env_path)

client = OpenAI(
    api_key=os.getenv("LLM_API_KEY"),
    base_url=os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
)

def translate_code(code: str) -> str:
    prompt = """You are a Python code translator.
Your task is to translate ALL Chinese text in the provided Python code to English.
This includes:
- Docstrings and comments
- String literals (e.g. log messages, API responses, variable assignments containing Chinese)
- Exception messages

CRITICAL RULES:
1. ONLY translate Chinese to English. Do not translate or change ANY existing English text, variable names, class names, or logic.
2. DO NOT modify any code structure or logic.
3. RETURN ONLY the raw Python code. Do not wrap it in ```python ... ``` markdown blocks.
4. If there is no Chinese text in the code, simply return the exact code unchanged.
"""
    response = client.chat.completions.create(
        model=os.getenv("LLM_MODEL_NAME", "gpt-4o-mini"),
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": code}
        ],
        temperature=0.1
    )
    res = response.choices[0].message.content.strip()
    if res.startswith("```python"):
        res = res[len("```python"):]
    if res.startswith("```"):
        res = res[3:]
    if res.endswith("```"):
        res = res[:-3]
    return res.strip() + "\n"

# Test on a small file to verify
test_file = r"c:\Users\benki\Documents\Code\MiroFish\backend\app\api\__init__.py"
if os.path.exists(test_file):
    with open(test_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    if re.search(r'[\u4e00-\u9fa5]', content):
        print(f"Translating {test_file}...")
        try:
            translated = translate_code(content)
            with open(test_file, 'w', encoding='utf-8') as f:
                f.write(translated)
            print("Successfully translated!")
        except Exception as e:
            print(f"Failed: {e}")
    else:
        print("No Chinese found in test file.")
else:
    print("Test file not found.")
