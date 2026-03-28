import os
import re

file_path = r'c:\Users\benki\Documents\Code\MiroFish\frontend\src\components\Step3Simulation.vue'

if not os.path.exists(file_path):
    print("File not found")
    exit()

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

replacements = {
    "Twitter 平台进度": "Twitter Platform Progress",
    "可用动作提示": "Available Actions Hint",
    "Reddit 平台进度": "Reddit Platform Progress",
    "CREATE_POST: 发布帖子": "CREATE_POST: Create Post",
    "QUOTE_POST: 引用帖子": "QUOTE_POST: Quote Post",
    "REPOST: 转发帖子": "REPOST: Repost",
    "LIKE_POST: 点赞帖子": "LIKE_POST: Like Post",
    "CREATE_COMMENT: 发表评论": "CREATE_COMMENT: Create Comment",
    "SEARCH_POSTS: 搜索帖子": "SEARCH_POSTS: Search Posts",
    "FOLLOW: 关注用户": "FOLLOW: Follow User",
    "DO_NOTHING: 无操作（静默）": "DO_NOTHING: No Operation (Silent)",
    "通用回退：未知类型或有 content 但未被上述处理": "General fallback: unknown type or has content but not handled above",
    "从Step2传入的最大轮数": "Max rounds passed from Step 2",
    "默认每轮30分钟": "Default 30 minutes per round",
    "0: 未开始, 1: 运行中, 2: 已完成": "0: Not started, 1: Running, 2: Completed",
    "所有动作（增量累积）": "All actions (incremental accumulation)",
    "用于去重的动作ID集合": "Action ID set for deduplication",
    "按时间顺序显示动作（最新的在最后面，即底部）": "Display actions in chronological order (newest at the bottom)",
    "各平台动作计数": "Action counts per platform",
    "格式化模拟流逝时间（根据轮次和每轮分钟数计算）": "Format simulated elapsed time (calculated by rounds and minutes per round)",
    "Twitter平台的模拟流逝时间": "Simulated elapsed time for Twitter platform",
    "Reddit平台的模拟流逝时间": "Simulated elapsed time for Reddit platform",
    "重置所有状态（用于重新启动模拟）": "Reset all states (used for restarting simulation)",
    "停止之前可能存在的轮询": "Stop any existing polling",
    "启动模拟": "Start Simulation",
    "先重置所有状态，确保不会受到上一次模拟的影响": "Reset all states first to ensure no influence from previous simulation",
    "强制重新开始": "Force restart",
    "开启动态图谱更新": "Enable dynamic graph update",
    "停止模拟": "Stop Simulation",
    "轮询状态": "Poll Status",
    "轮询定时器": "Polling timer",
    "更新进度和统计": "Update progress and statistics",
    "如果图谱更新完成，提示刷新": "If graph update is complete, prompt to refresh",
    "图谱数据已更新，相关视图将展示最新状态": "Graph data updated, related views will show the latest status",
    "获取新动作并添加到列表": "Fetch new actions and add to list",
    "只添加不重复的动作": "Only add non-duplicate actions",
    "滚动到底部": "Scroll to bottom",
    "状态：已完成": "Status: Completed",
    "错误：": "Error: ",
    "模拟完成，准备生成报告...": "Simulation completed, preparing to generate report...",
    "等待DOM更新后滚动": "Wait for DOM update then scroll",
    "切换自动滚动": "Toggle auto-scroll",
    "如果是开启自动滚动，立即执行一次滚动": "If enabling auto-scroll, execute scroll immediately",
    "处理手动滚动事件": "Handle manual scroll event",
    "如果用户向上滚动，则暂停自动滚动": "If user scrolls up, pause auto-scroll",
    "触发滚动动作": "Trigger scroll action",
    "防抖": "Debounce",
    "返回到初始位置": "Return to initial position",
    "手动滚动中": "Manual scrolling",
    "自动滚动中": "Auto scrolling",
}

for k, v in replacements.items():
    content = content.replace(k, v)

# Also clean any loose scattered Chinese just in case
content = re.sub(r'//(.*?)[\u4e00-\u9fa5]+(.*?)\n', r'// \1 \2\n', content)

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("Translated Step3Simulation.vue")
