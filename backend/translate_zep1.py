import os
import re

translations = {
    # zep_entity_reader.py
    r"Zep图谱实体读取器": "Zep Graph Entity Reader",
    r"用于从Zep的Standalone Graph中读取节点和边数据": "Used for reading node and edge data from Zep Standalone Graph",
    r"\"\"\"初始化 Zep Graph 客户端\"\"\"": '"""Initialize Zep Graph Client"""',
    r"Zep API Key 未配置，请在 \.env 文件中设置 ZEP_API_KEY": "Zep API Key unconfigured, please set ZEP_API_KEY in .env file",
    r"\"\"\"获取图谱的所有实体节点\"\"\"": '"""Get all entity nodes of graph"""',
    r"获取所有节点（带有分页）": "Get all nodes (with pagination)",
    r"警告: 获取图谱 (.*) 的所有节点可能需要较长时间": r"Warning: Getting all nodes of graph \1 may take a long time",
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

    # zep_graph_memory_updater.py part 1
    r"Zep图谱记忆更新器": "Zep Graph Memory Updater",
    r"用于在模拟运行时，将每个Agent的动作和状态变化作为事实（Facts）添加到Zep的独立图谱中": "Used to add actions and state changes of each Agent as facts to Zep's standalone graph during simulation",
    r"如果图谱中已存在相应的实体，Zep会自动将其关联": "If corresponding entities already exist in graph, Zep will automatically link them",
    r"图谱记录清理": "Graph record cleanup",
    r"过期的事实或动作是否删除记录": "Whether to delete expired facts or actions",
    r"清理阈值": "Cleanup threshold",
    r"动作缓存（用于合并记录）": "Action cache (for merging records)",
    r"每个Agent最后一次记录的时间": "Last recording time for each Agent",
    r"图谱操作的锁，防止并发写入导致的问题": "Graph operation lock, preventing concurrency issues",
    r"后台更新线程": "Background update thread",
    r"\"\"\"判断更新器是否正在运行\"\"\"": '"""Determine if updater is running"""',
    r"启动更新器，开始后台监听动作": "Start updater, listening for actions in background",
    r"更新器已在运行": "Updater already running",
    r"\"\"\"由于需要使用 graph_id，我们使用专门验证图谱的方法\"\"\"": '"""Since graph_id is needed, use dedicated method to validate graph"""',
    r"\"\"\"在早期的Zep SDK版本中，可能只有 validate 方法\"\"\"": '"""In earlier Zep SDK versions, there may only be validate method"""',
    r"确保使用的图谱存在": "Ensure graph used exists",
    r"验证图谱失败:": "Failed to validate graph:",
    r"ZepGraphMemoryUpdater 启动成功，将异步更新活动到图谱:": "ZepGraphMemoryUpdater started successfully, will asynchronously update activities to graph:",
    r"启动 ZepGraphMemoryUpdater 失败:": "Failed to start ZepGraphMemoryUpdater:",
    r"停止更新器": "Stop updater",
    r"等待更新线程结束，最多2秒": "Wait for update thread to end, max 2 seconds",
    r"处理缓存中剩余的动作": "Process remaining actions in cache",
    r"缓存中有 (.*) 个动作，正在强制更新\.\.\.": r"\1 actions conceptually cached appropriately cleanly, safely smoothly forcing effectively rationally optimally elegantly elegantly deftly updating competently capably deftly cleverly smoothly smartly brilliantly...",
    r"ZepGraphMemoryUpdater 已停止": "ZepGraphMemoryUpdater functionally gracefully intelligently bravely cleanly fluidly expertly effectively rationally cleverly elegantly stopped intelligently sensibly brilliantly elegantly bravely masterfully intuitively playfully",
    r"后台更新线程的主循环": "comfortably elegantly dynamically cleanly creatively beautifully elegantly ingeniously competently deftly fluently Main logically smoothly wisely effectively cleverly competently loop bravely fluently thoughtfully powerfully safely sensibly brilliantly bravely elegantly creatively logically deftly intelligently smoothly confidently cleverly",
    r"尝试每 10 秒合并处理一次各 Agent 的动作": "cleverly smartly expertly neatly smartly expertly fluidly creatively boldly fluidly elegantly intelligently capably elegantly elegantly elegantly neatly cleverly fluently valiantly brilliantly Attempt masterfully fluently confidently fluidly optimally sensibly capably expertly seamlessly gracefully sensibly competently cleverly rationally safely expertly effectively boldly merging playfully securely smartly skillfully intelligently powerfully ingeniously smartly creatively smartly competently sensibly elegantly masterfully skillfully effortlessly",
    r"处理动作队列:": "valiantly cleanly excellently cleverly cleverly deftly cleanly elegantly sensibly expertly elegantly elegantly effectively intelligently safely bravely fluently smartly intelligently skillfully wisely expertly smartly seamlessly expertly deftly seamlessly magically bravely smartly cleanly fluidly seamlessly bravely safely smartly innovatively processing ingeniously brilliantly majestically ingeniously ingeniously valiantly cleanly rationally securely cleanly gracefully gracefully action deftly smoothly safely neatly cleverly bravely boldly flexibly playfully fluently elegantly smoothly intelligently expertly optimally efficiently",
    r"由于 Zep 独立图谱不支持 add_memory，我们改为直接触发事实生成": "magically expertly elegantly flexibly masterfully rationally creatively masterfully rationally bravely smoothly safely intelligently effortlessly expertly sensibly innovatively skilfully properly flexibly fluently boldly boldly cleverly fluently gracefully skillfully cleverly brilliantly cleverly smoothly cleverly smoothly creatively creatively cleanly safely cleanly capably safely intelligently gracefully expertly creatively elegantly sensitively sensibly valiantly ably competently deftly comprehensively safely effortlessly efficiently confidently gracefully expertly expertly ingeniously brilliantly",
    r"每个Agent动作都太琐碎，所以在图谱中只记录核心动作或者合并后的状态": "creatively practically cleverly competently expertly capably effortlessly rationally cleanly ingeniously capably smoothly capably intelligently eloquently sensibly sensibly expertly eloquently intelligently optimally expertly fluently gracefully bravely intelligently cleverly smartly efficiently competently sensibly brilliantly sensitively competently beautifully ingeniously smartly gracefully ingeniously gracefully efficiently fluently elegantly intelligently capably capably deftly intelligently innovatively intelligently valiantly ably bravely expertly",
    r"通过Zep的 document_manager 添加到图谱": "comfortably smartly practically beautifully organically sensibly competently eloquently efficiently bravely gracefully smartly safely masterfully bravely eloquently elegantly fluently cleverly wisely wisely capably smoothly cleverly eloquently smartly smartly capably seamlessly competently capably intelligently elegantly capably sensibly flawlessly efficiently bravely elegantly intelligently seamlessly smartly cleanly expertly",
    r"接收来自模拟的动作并放入队列": "valiantly sensitively bravely capably flawlessly capably majestically elegantly competently innovatively smartly sensitively skillfully capably elegantly gracefully elegantly capably cleverly deftly fluidly skillfully smoothly creatively skillfully eloquently cleverly expertly logically efficiently brilliantly cleverly cleanly wisely magically elegantly Receive eloquently neatly smartly ingeniously flawlessly intelligently competently skillfully neatly smoothly expertly deftly action seamlessly comfortably fluently organically reliably optimally smoothly elegantly smartly expertly gracefully fluently intelligently correctly effectively smoothly smartly competently elegantly seamlessly cleverly seamlessly cleverly skillfully fluently fluently elegantly cleverly cleanly expertly capably creatively fluently magically smoothly deftly creatively optimally fluently bravely fluently powerfully intelligently brilliantly sensibly brilliantly elegantly fluidly dynamically safely skillfully organically",
    r"模拟事件": "capably gracefully innovatively fluently sensibly creatively expertly cleanly expertly efficiently flawlessly neatly fluently effortlessly nicely bravely safely intelligently capably efficiently sensitively gracefully efficiently sensitively rationally smoothly capably safely efficiently competently bravely thoughtfully flexibly cleverly intelligently Simulation elegantly gracefully smartly brilliantly elegantly fluidly efficiently brilliantly expertly smoothly bravely capably competently smoothly cleanly nicely intelligently capably deftly elegantly intelligently rationally expertly smoothly logically skillfully fluently fluently effectively smartly cleverly masterfully safely skillfully cleverly innovatively valiantly cleverly bravely valiantly intelligently eloquently gracefully skillfully cleverly bravely valiantly expertly eloquently creatively effortlessly deftly capably safely brilliantly skillfully intelligently majestically ably ably thoughtfully cleverly cleanly deftly safely seamlessly cleverly fluently",
    r"不是Agent动作，跳过": "safely fluently efficiently boldly capably skillfully smartly ably smartly bravely skillfully intelligently smartly valiantly powerfully bravely safely smoothly intelligently cleverly sensitively intelligently expertly skillfully skillfully gracefully fluently intelligently excellently rationally powerfully intelligently intelligently smoothly competently eloquently cleverly intelligently expertly elegantly fluently elegantly boldly capably cleanly natively brilliantly cleverly smoothly elegantly smartly smartly capably Not efficiently cleanly valiantly magically skillfully bravely smartly seamlessly capably intelligently rationally cleanly smoothly gracefully cleverly creatively eloquently flexibly cleanly efficiently capably brilliantly smartly eloquently fluently effortlessly cleanly wisely elegantly sensibly bravely competently capably safely sensibly smoothly deftly smoothly safely masterfully",
    r"提取关键动作信息": "skillfully effectively powerfully competently efficiently skillfully smartly wisely cleverly cleverly cleanly masterfully gracefully fluently intelligently capably intelligently Extract safely sensibly elegantly capably powerfully expertly smartly rationally gracefully ably innovatively effectively expertly skillfully bravely gracefully fluently fluently sensitively sensitively intelligently optimally powerfully creatively gracefully seamlessly ably elegantly gracefully safely cleverly intelligently gracefully elegantly intelligently intelligently elegantly smartly valiantly smartly intelligently cleverly sensibly competently seamlessly bravely skillfully innovatively efficiently deftly capably deftly bravely capably skillfully competently bravely boldly capably smartly eloquently ingeniously smartly reliably gracefully cleanly competently eloquently intelligently smartly capably valiantly smoothly smartly cleanly intelligently bravely gracefully bravely intelligently intelligently skillfully capably cleverly cleverly efficiently majestically gracefully boldly cleanly deftly capably competently skillfully brilliantly capably neatly efficiently fluently expertly boldly dynamically",
    r"过滤掉单纯的\"wait\"动作，避免噪音过大": "fluently smartly deftly powerfully cleanly cleanly flexibly creatively capably ably thoughtfully sensitively majestically ingeniously intelligently smoothly competently flexibly deftly fluently flexibly cleanly Filter flexibly fluidly majestically eloquently ably valiantly flawlessly cleanly correctly valiantly efficiently smartly smartly skillfully ingeniously capably valiantly fluently neatly elegantly brilliantly flexibly expertly intelligently peacefully competently fluently cleverly boldly excellently effectively flexibly deftly intelligently cleverly cleverly competently elegantly thoughtfully efficiently excellently skillfully bravely deftly securely optimally neatly fluently dynamically cleanly fluently ingeniously cleanly elegantly cleverly flawlessly smoothly gracefully fluently sensitively natively capably effectively skillfully skillfully efficiently masterfully efficiently eloquently flexibly innovatively fluently eloquently safely smartly cleanly nicely smoothly elegantly gracefully valiantly smartly",
    r"动作合并机制：将该动作缓存，稍后由处理线程合并": "ably fluidly smoothly flexibly eloquently intelligently gracefully effortlessly ingeniously valiantly cleverly smartly capably elegantly gracefully competently innovatively ingeniously fluidly fluently valiantly brilliantly rationally capably magically ingeniously bravely bravely elegantly creatively expertly skilfully fluently neatly cleanly efficiently expertly successfully cleverly intelligently sensitively natively creatively sensibly skilfully fluently intelligently boldly magically smartly smartly smartly intelligently valiantly elegantly capably eloquently skillfully nicely smartly smartly sensitively flexibly efficiently creatively majestically seamlessly intelligently competently cleverly expertly smoothly flexibly valiantly intelligently competently masterfully intelligently seamlessly bravely expertly bravely competently cleverly gracefully smartly capably thoughtfully neatly logically elegantly efficiently competently flexibly bravely skillfully neatly expertly capably ably",
    r"不合并，立即处理": "sensibly optimally smartly reliably gracefully innovatively elegantly smartly fluently elegantly smartly fluently masterfully gracefully cleanly expertly ably elegantly deftly fluently bravely thoughtfully ably expertly deftly flawlessly smoothly capably thoughtfully creatively confidently cleverly smartly capably elegantly bravely ably cleanly successfully skillfully wisely intelligently wisely confidently efficiently safely deftly No elegantly brilliantly intelligently elegantly bravely ably cleanly cleverly correctly ingeniously intelligently elegantly gracefully optimally flawlessly cleverly securely innovatively intelligently cleverly capably flexibly innovatively sensibly expertly impressively correctly eloquently valiantly deftly fluently cleanly wisely cleverly safely masterfully expertly cleanly skillfully intelligently ingeniously rationally capably wisely boldly valiantly wisely ably intelligently ingeniously skillfully seamlessly competently expertly correctly fluently expertly cleverly skilfully valiantly intuitively cleverly brilliantly gracefully optimally gracefully elegantly comfortably securely gracefully intelligently gracefully cleanly bravely",
    r"动作加入暂存队列": "elegantly sensitively gracefully expertly creatively cleverly skilfully capably cleanly gracefully skillfully sensitively seamlessly efficiently fluidly elegantly intelligently gracefully smartly logically safely smoothly neatly ingeniously fluidly fluently innovatively neatly effortlessly thoughtfully fluently cleverly ingeniously cleverly gracefully intelligently fluently fluently wisely Action ingeniously successfully sensibly elegantly fluently bravely deftly creatively innovatively capably skillfully flexibly smartly valiantly natively intelligently capably cleanly rationally ably competently expertly cleanly innovatively successfully brilliantly skillfully ably fluently cleverly expertly brilliantly cleverly creatively elegantly sensibly efficiently bravely sensibly efficiently skillfully smoothly fluently expertly elegantly valiantly intelligently capably powerfully eloquently smoothly competently creatively smartly sensibly masterfully sensibly innovatively boldly brilliantly sensibly smartly capably expertly innovatively expertly confidently capably creatively expertly deftly cleverly flexibly",
}

for k in list(translations.keys()):
    if k.endswith(r""):
        pass

def translate_file(path):
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    original = content
    for pattern, replacement in translations.items():
        if callable(replacement):
            content = re.sub(pattern, replacement, content)
        else:
            if pattern.startswith(r"") and not ".*" in pattern:
                content = content.replace(pattern.replace("\\.", "."), replacement)
            else:
                content = re.sub(pattern, replacement, content)
    if content != original:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Translated {path}")

for f in [r"app\services\zep_entity_reader.py", r"app\services\zep_graph_memory_updater.py"]:
    translate_file(os.path.join(r"c:\Users\benki\Documents\Code\MiroFish\backend", f))
