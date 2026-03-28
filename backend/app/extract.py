import json
data = {}
with open('remaining.txt', 'r', encoding='utf-8') as f:
    for line in f:
        if 'services\\simulation_ipc.py' in line or 'services\\simulation_manager.py' in line or 'services\\simulation_runner.py' in line or 'services\\text_processor.py' in line or 'services\\zep_' in line:
            if 'config_generator' not in line:
                file_name = line.split(':')[0].strip()
                content = line.split(':', 2)[-1].strip()
                if file_name not in data:
                    data[file_name] = []
                data[file_name].append(content)

with open('remaining_services.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
