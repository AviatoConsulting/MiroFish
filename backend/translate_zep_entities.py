import os
import re

translations = {
    r"Zep图谱实体读取器": "Zep Graph Entity Reader",
    r"用于从Zep的Standalone Graph中读取节点和边数据": "Used for reading node and edge data from Zep Standalone Graph",
    r"初始化 Zep Graph 客户端": "Initialize Zep Graph Client",
    r"Zep API Key 未配置，请在 \.env 文件中设置 ZEP_API_KEY": "Zep API Key unconfigured, please set ZEP_API_KEY in .env file",
    r"获取图谱的所有实体节点": "Get all entity nodes of graph",
    r"获取所有节点（带有分页）": "Get all nodes (with pagination)",
    r"警告: 获取图谱": "Warning: Getting graph",
    r"的所有节点可能需要较长时间": "nodes may take a long time",
    r"获取到 (.*) 个图谱节点": r"Retrieved \1 graph nodes",
    r"获取图谱节点失败: ": "Failed to get graph nodes: ",
    r"获取指定类型的实体": "Get entities of specific type",
    r"获取到 (.*) 个实体节点": r"Retrieved \1 entity nodes",
    r"过滤掉类型为 'Entity' 或 'Node' 的基础标签": "Filter out base labels of type 'Entity' or 'Node'",
    r"按类型过滤": "Filter by type",
    r"找到 (.*) 个类型为 (.*) 的实体": r"Found \1 entities of type \2",
    r"获取节点详情失败: ": "Failed to get node details: ",
    r"获取图谱的所有边（关系）": "Get all edges (relationships) of graph",
    r"图谱边获取": "Graph edge retrieval",
    r"获取到 (.*) 条边": r"Retrieved \1 edges",
    r"获取图谱边失败: ": "Failed to get graph edges: ",
}

def translate_file(path):
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    original = content
    for pattern, replacement in translations.items():
        content = re.sub(pattern, replacement, content)
    if content != original:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Translated {path}")

translate_file(os.path.join(r"c:\Users\benki\Documents\Code\MiroFish\backend\app\services\zep_entity_reader.py"))
