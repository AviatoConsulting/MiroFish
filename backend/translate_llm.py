import os
import re
import json
import time
import urllib.request
import urllib.error

# Manually parse .env
env_path = os.path.join(os.path.dirname(__file__), '.env')
env_vars = {}
if os.path.exists(env_path):
    with open(env_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#'):
                if '=' in line:
                    k, v = line.split('=', 1)
                    env_vars[k.strip()] = v.strip().strip('"\'')

api_key = env_vars.get("LLM_API_KEY", "")
base_url = env_vars.get("LLM_BASE_URL", "https://api.openai.com/v1")
if not base_url.endswith('/'):
    base_url += '/'
model_name = env_vars.get("LLM_MODEL_NAME", "gpt-4o-mini")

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
    data = {
        "model": model_name,
        "messages": [
            {"role": "system", "content": prompt},
            {"role": "user", "content": code}
        ],
        "temperature": 0.1
    }
    
    req = urllib.request.Request(
        f"{base_url}chat/completions",
        data=json.dumps(data).encode('utf-8'),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }
    )
    
    try:
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read().decode('utf-8'))
            res = result['choices'][0]['message']['content'].strip()
            if res.startswith("```python"):
                res = res[len("```python"):]
            if res.startswith("```"):
                res = res[3:]
            if res.endswith("```"):
                res = res[:-3]
            return res.strip() + "\n"
    except urllib.error.HTTPError as e:
        print(f"HTTP Error: {e.code} - {e.read().decode('utf-8')}")
        raise e

# Only these files contain Chinese
files_to_translate = [
    r"app\api\graph.py",
    r"app\api\report.py",
    r"app\api\simulation.py",
    r"app\api\__init__.py",
    r"app\models\project.py",
    r"app\models\task.py",
    r"app\models\__init__.py",
    r"app\services\graph_builder.py",
    r"app\services\oasis_profile_generator.py",
    r"app\services\ontology_generator.py",
    r"app\services\report_agent.py",
    r"app\services\simulation_config_generator.py",
    r"app\services\simulation_ipc.py",
    r"app\services\simulation_manager.py",
    r"app\services\simulation_runner.py",
    r"app\services\text_processor.py",
    r"app\services\zep_entity_reader.py",
    r"app\services\zep_graph_memory_updater.py",
    r"app\services\zep_tools.py",
    r"app\utils\file_parser.py",
    r"app\utils\logger.py",
    r"app\utils\retry.py"
]

pat = re.compile(r'[\u4e00-\u9fa5]')

for f in files_to_translate:
    path = os.path.join(os.path.dirname(__file__), f)
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as file:
            content = file.read()
        
        if pat.search(content):
            print(f"Translating {f}...")
            try:
                translated = translate_code(content)
                if translated:
                    with open(path, 'w', encoding='utf-8') as file:
                        file.write(translated)
                    print(f"Successfully translated {f}!")
                time.sleep(2) # rate limit prevention
            except Exception as e:
                print(f"Failed to translate {f}: {e}")
        else:
            print(f"No Chinese found in {f}")
    else:
        print(f"File not found: {f}")
