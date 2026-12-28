# TUI 使用说明

## 启动方式

```bash
# 方式 1：直接运行模块
python -m agentic_rag_harness.tui

# 方式 2：使用入口函数
python -c "from agentic_rag_harness import tui; tui()"
```

## 界面布局

```
┌─────────────────────────────────────────────────────────────┐
│  Header: Agentic RAG Harness - [模型名]                      │
├─────────┬──────────────────────────────┬────────────────────┤
│ 会话列表 │        对话区域              │   Trace 日志       │
│ (24列)  │        (主区域)              │   (28列)          │
│         │                              │                   │
│ ◀ 收起  │  Mikey> 你好                 │   收起 ▶          │
│ 会话1   │  喵喵喵> 你好喵~             │   model 150ms     │
│ 会话2   │                              │   in:20 out:15    │
│ ...     │  [tool] retrieve {...}       │   tool retrieve   │
│         │                              │   ok              │
│         │  [本轮 输入 50 · 输出 30]     │                   │
├─────────┴──────────────────────────────┴────────────────────┤
│  输入框: 输入消息 | /new 新会话 | exit 退出                  │
├─────────────────────────────────────────────────────────────┤
│  Footer: 快捷键提示                                          │
└─────────────────────────────────────────────────────────────┘
```

## 快捷键

- `Ctrl+B` - 切换左侧会话列表显示/隐藏
- `Ctrl+T` - 切换右侧 Trace 日志显示/隐藏
- `Ctrl+N` - 创建新会话
- `Ctrl+C` - 退出程序
- `Enter` - 发送消息

## 功能说明

### 会话管理

1. **启动恢复**：自动加载最新会话
2. **切换会话**：点击左侧列表切换到其他会话
3. **新建会话**：输入 `/new` 或按 `Ctrl+N`
4. **会话标题**：每个会话的标题是第一条消息的前20个字符

### 对话显示

- `Mikey>` - 用户消息
- `喵喵喵>` - 助手回复
- `[tool] 工具名 参数` - 工具调用
- `[本轮 输入 X · 输出 Y tokens]` - Token 统计

### Trace 日志

右侧显示实时执行跟踪：

- `model 150ms in:20 out:15` - 模型调用耗时和 token 数
- `tool 工具名 ok/blocked` - 工具调用状态
- `start 模型名` - 运行开始
- 嵌入模型加载状态也会显示

### 命令

- `/new` - 新会话
- `exit` 或 `quit` - 退出（会正常恢复终端）

## 技术特性

### 静默模式

TUI 启动时自动启用所有模块的静默模式：
- `model.set_silent(True)` - 流式输出不打印到终端
- `loop.set_silent(True)` - Token 统计不打印
- `rag.set_silent(True)` - Spinner 不显示

### 后台执行

- 消息处理在后台线程执行，不阻塞 UI
- 使用 `call_from_thread` 安全更新界面
- 实时显示助手回复和工具调用

### 文件处理

- 会话文件：`sessions/*.jsonl` - append-only 格式
- Trace 文件：`traces/*.jsonl` - 执行日志
- 首行 header：`{"title": "会话标题"}`

### 退出清理

- `stderr` 重定向抑制 `pyseekdb nanobind leaked` 警告
- 正常退出恢复终端状态（不使用 `os._exit`）
- 自动记录 `run_end` 事件

## 已知问题处理

### ✅ assistant 消息对象转换

自动处理 SDK 返回的 `ChatCompletionMessage` 对象：

```python
if not isinstance(m, dict):
    m_dict = {"role": m.role, "content": m.content}
    if m.tool_calls:
        m_dict["tool_calls"] = [...]
```

### ✅ ListView 索引映射

使用索引映射而非 ListItem id：

```python
idx = e.list_view.index
self.path = self.files[idx]
```

### ✅ 输出污染

所有终端输出都通过静默模式关闭。

### ✅ RAG Spinner

通过回调机制在 Trace 区显示加载状态：

```python
rag.set_loading_callback(lambda msg: ...)
```

## 验收清单

- [x] 启动恢复最新会话
- [x] 发送消息并显示回复
- [x] 工具调用显示
- [x] 切换会话
- [x] 新建会话
- [x] Ctrl+B 收起左栏
- [x] Ctrl+T 收起右栏
- [x] Trace 日志实时更新
- [x] Token 统计显示
- [x] 退出恢复终端
- [x] 静默模式无污染
- [x] 嵌入模型加载状态显示
