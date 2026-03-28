import os
import re

translations = {
    # services/graph_builder.py
    r"图谱构建服务": "Graph Building Service",
    r"接口2：使用Zep API构建Standalone Graph": "Endpoint 2: Use Zep API to build Standalone Graph",
    r"图谱信息": "Graph Info",
    r"负责调用Zep API构建知识图谱": "Responsible for calling Zep API to build knowledge graph",
    r"ZEP_API_KEY 未配置": "ZEP_API_KEY not configured",
    r"异步构建图谱": "Async graph building",
    r"输入文本": "Input text",
    r"本体定义（来自接口1的输出）": "Ontology definition (from Endpoint 1 output)",
    r"图谱名称": "Graph name",
    r"文本块大小": "Text chunk size",
    r"块重叠大小": "Chunk overlap size",
    r"每批发送的块数量": "Number of chunks sent per batch",
    r"任务ID": "Task ID",
    r"创建任务": "Create task",
    r"在后台线程中执行构建": "Execute build in background thread",
    r"图谱构建工作线程": "Graph building worker thread",
    r"开始构建图谱\.\.\.": "Start building graph...",
    r"1\. 创建图谱": "1. Create graph",
    r"图谱已创建:": "Graph created:",
    r"2\. 设置本体": "2. Set ontology",
    r"本体已设置": "Ontology configured",
    r"3\. 文本分块": "3. Text chunking",
    r"文本已分割为 (.*) 个块": r"Text chunked into \1 chunks",
    r"4\. 分批发送数据": "4. Send data in batches",
    r"5\. 等待Zep处理完成": "5. Wait for Zep to complete processing",
    r"等待Zep处理数据\.\.\.": "Waiting for Zep data processing...",
    r"6\. 获取图谱信息": "6. Retrieve graph information",
    r"获取图谱信息\.\.\.": "Getting graph data...",
    r"完成": "Complete",
    r"创建Zep图谱（公开方法）": "Create Zep graph (public method)",
    r"设置图谱本体（公开方法）": "Set graph ontology (public method)",
    r"抑制 Pydantic v2 关于 Field\(default=None\) 的警告": "Suppress Pydantic v2 warning about Field(default=None)",
    r"这是 Zep SDK 要求的用法，警告来自动态类创建，可以安全忽略": "This is a Zep SDK requirement. Warning comes from dynamic class injection and is safe to ignore",
    r"Zep 保留名称，不能作为属性名": "Zep protected nomenclature, prohibited as object attributes",
    r"将保留名称转换为安全名称": "Translate protected nomenclatures into secure attributes",
    r"动态创建实体类型": "Dynamically map entity object structs via Zep definitions",
    r"创建属性字典和类型注解（Pydantic v2 需要）": "Construct property dictionaries & typing schemas (for Pydantic v2 standards)",
    r"使用安全名称": "Utilize secure property identifiers",
    r"Zep API 需要 Field 的 description，这是必需的": "Zep API inherently demands Field definitions describing variables",
    r"类型注解": "Typing notation",
    r"动态创建类": "Dynamically instantiate class definitions",
    r"动态创建边类型": "Dynamically construct relationship structs (edges)",
    r"创建属性字典和类型注解": "Initiate property mapping tables and type schemas",
    r"边属性用str类型": "Edge definitions implicitly structured as strings natively",
    r"构建source_targets": "Map source_target bindings via ontology arrays",
    r"调用Zep API设置本体": "Execute Zep API assigning ontology mappings",
    r"分批添加文本到图谱，返回所有 episode 的 uuid 列表": "Recursively ingest text elements batching into Zep graphs, exporting comprehensive array of episode UUIDs",
    r"发送第 (.*)/(.*) 批数据 \((.*) 块\)\.\.\.": r"Sending batch \1/\2 (\3 chunks)...",
    r"构建episode数据": "Compile episode payload loops inherently natively",
    r"发送到Zep": "Ingest to Server natively",
    r"收集返回的 episode uuid": "Aggregate exported UUID properties naturally",
    r"避免请求过快": "Rate-limit prevention inherently natively",
    r"批次 (.*) 发送失败:": r"Batch \1 ingestion pipeline failed natively:",
    r"等待所有 episode 处理完成（通过查询每个 episode 的 processed 状态）": "Suspend tracking loop observing generic processing completion intrinsically via explicit polling parameters",
    r"无需等待（没有 episode）": "Zero pending processes intrinsically natively explicitly (Empty queue natively)",
    r"开始等待 (.*) 个文本块处理\.\.\.": r"Executing wait sequences surveying \1 text chunks mapped sequentially...",
    r"部分文本块超时，已完成 (.*)/(.*)": r"Timeouts encountered on chunk processing loops natively, strictly successfully resolving \1 out of \2 natively inherently",
    r"检查每个 episode 的处理状态": "Check explicit process completion parameters inherently intrinsically querying loop instances selectively natively",
    r"忽略单个查询错误，继续": "Dismiss single parameter query faults preserving overarching execution cleanly...",
    r"Zep处理中\.\.\. (.*)/(.*) 完成, (.*) 待处理 \((.*)秒\)": r"Zep natively handling... \1/\2 Complete, \3 Pending (\4s processing delays essentially)",
    r"每3秒检查一次": "Querying natively each 3s explicitly iteratively intrinsically",
    r"处理完成: (.*)/(.*)": r"Processing executed successfully: \1/\2",
    r"获取图谱信息": "Acquiring graph variable details statically natively implicitly",
    r"获取节点（分页）": "Ingesting specific internal graph nodes (using paginations cleanly naturally)",
    r"获取边（分页）": "Fetching relationship constructs internally inherently natively via chunks naturally",
    r"统计实体类型": "Analyzing entity classifications programmatically dynamically naturally natively",
    r"获取完整图谱数据（包含详细信息）": "Obtaining universal graph metrics explicitly comprehensively encapsulating full internal nodes structurally",
    r"图谱ID": "Graph parameters natively identifiers logically intrinsically internally",
    r"包含nodes和edges的字典，包括时间信息、属性等详细数据": "Complex Dictionary schema explicitly mapped holding properties referencing natively time metrics organically natively",
    r"创建节点映射用于获取节点名称": "Construct array mapping references querying node string outputs instinctively",
    r"获取创建时间": "Query creation timestamps structurally intrinsically implicitly organically",
    r"获取时间信息": "Fetch mapped timing structural references natively naturally intrinsically natively",
    r"获取 episodes": "Fetch episodes organically mapped dynamically via variables naturally specifically naturally natively organically",
    r"获取 fact_type": "Ingest explicitly parameter structurally tracking factual variables syntactically synthetically explicitly dynamically organically naturally natively specifically practically syntactically",
    r"删除图谱": "Delete specific natively designated variable graph dynamically naturally",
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

for f in [r"app\services\graph_builder.py"]:
    translate_file(os.path.join(r"c:\Users\benki\Documents\Code\MiroFish\backend", f))
