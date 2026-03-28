import os
import re

translations = {
    # models/project.py
    r"项目上下文管理": "Project context management",
    r"用于在服务端持久化项目状态，避免前端在接口间传递大量数据": "Persists project state server-side, avoiding large payload transfers from frontend",
    r"项目状态": "Project state",
    r"刚创建，文件已上传": "Just created, files uploaded",
    r"本体已生成": "Ontology generated",
    r"图谱构建中": "Graph building",
    r"图谱构建完成": "Graph configured",
    r"失败": "Failed",
    r"项目数据模型": "Project data model",
    r"文件信息": "File info",
    r"本体信息（接口1生成后填充）": "Ontology info (populated after Endpoint 1 generation)",
    r"图谱信息（接口2完成后填充）": "Graph info (populated after Endpoint 2 completion)",
    r"配置": "Config",
    r"错误信息": "Error info",
    r"转换为字典": "Convert to dict",
    r"从字典创建": "Create from dict",
    r"项目管理器 - 负责项目的持久化存储和检索": "Project Manager - Resposible for project persistence storage and retrieval",
    r"项目存储根目录": "Project storage root directory",
    r"确保项目目录存在": "Ensure project directory exists",
    r"获取项目目录路径": "Get project directory path",
    r"获取项目元数据文件路径": "Get project metadata file path",
    r"获取项目文件存储目录": "Get project file storage directory",
    r"获取项目提取文本存储路径": "Get project extracted text storage path",
    r"创建新项目": "Create new project",
    r"项目名称": "Project name",
    r"新创建的Project对象": "Newly created Project object",
    r"创建项目目录结构": "Create project directory structure",
    r"保存项目元数据": "Save project metadata",
    r"获取项目": "Get project",
    r"项目ID": "Project ID",
    r"Project对象，如果不存在返回None": "Project object, returns None if not exists",
    r"列出所有项目": "List all projects",
    r"返回数量限制": "Return count limit",
    r"项目列表，按创建时间倒序": "Project list, sorted by creation time descending",
    r"按创建时间倒序排序": "Sort by creation time descending",
    r"删除项目及其所有文件": "Delete project and all its files",
    r"是否删除成功": "Whether deletion is successful",
    r"保存上传的文件到项目目录": "Save uploaded file to project directory",
    r"Flask的FileStorage对象": "Flask's FileStorage object",
    r"原始文件名": "Original filename",
    r"文件信息字典": "File info dict",
    r"生成安全的文件名": "Generate secure filename",
    r"保存文件": "Save file",
    r"获取文件大小": "Get file size",
    r"保存提取的文本": "Save extracted text",
    r"获取提取的文本": "Get extracted text",

    # models/task.py
    r"异步任务管理": "Async Task Management",
    r"用于在服务端跟踪耗时操作的进度状态": "Used for server-side tracking of long-running operations progress states",
    r"任务状态": "Task Status",
    r"等待中": "Waiting",
    r"运行中": "Running",
    r"完成": "Completed",
    r"失败": "Failed",
    r"任务数据模型": "Task data model",
    r"任务描述": "Task description",
    r"进度 \(": "Progress (",
    r"进度消息": "Progress message",
    r"详细进度信息（可选）": "Detailed progress info (optional)",
    r"错误信息": "Error info",
    r"结果数据（可选）": "Result data (optional)",
    r"转换为字典": "Convert to dict",
    r"任务管理器 - 负责异步任务的状态跟踪（内存中）": "Task Manager - Responsible for tracking async task status (in-memory)",
    r"注意：这里使用内存存储，重启服务器会丢失状态": "Note: In-memory storage used here, server restarts will lose state",
    r"对于生产环境，应该使用Redis或数据库": "For production env, Redis or database should be used",
    r"如果任务已存在，返回现有任务ID": "If task already exists, returns existing task ID",
    r"创建新任务": "Create new task",
    r"description: 任务描述": "description: Task description",
    r"task_id: 可选的自定义任务ID": "task_id: optional custom task ID",
    r"创建的任务ID": "Created task ID",
    r"使用提供的 task_id，或者生成一个新的": "Use provided task_id, or generate a new one",
    r"获取任务状态": "Get task status",
    r"task_id: 任务ID": "task_id: Task ID",
    r"Task对象，如果不存在返回None": "Task object, returns None if not exists",
    r"列出所有任务": "List all tasks",
    r"limit: 返回数量限制": "limit: Return count limit",
    r"任务列表，按创建时间倒序": "Task list, reverse chronological order",
    r"更新任务进度": "Update task progress",
    r"progress: 进度": "progress: Progress",
    r"message: 进度消息": "message: Progress message",
    r"details: 详细进度信息": "details: Detailed progress info",
    r"标记任务完成": "Mark task as completed",
    r"result: 结果数据": "result: Result data",
    r"标记任务失败": "Mark task as failed",
    r"error: 错误信息": "error: Error message",
    r"清理过期任务（可选，可定期调用）": "Cleanup expired tasks (optional, call periodically)",

    # models/__init__.py
    r"数据模型模块": "Data models module",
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

for f in [r"app\models\project.py", r"app\models\task.py", r"app\models\__init__.py"]:
    translate_file(os.path.join(r"c:\Users\benki\Documents\Code\MiroFish\backend", f))
