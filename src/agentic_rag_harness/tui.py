import json, time, os
import sys
import glob
import threading
from pathlib import Path
from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical, ScrollableContainer
from textual.widgets import Header, Footer, Input, ListView, ListItem, Label, Static, Button
from textual.reactive import reactive
from rich.text import Text
from rich.panel import Panel
from .loop import run_outer
from .model import MODEL
from .session import DIR, load, load_latest, append
from .trace import start_run, log
from . import model, loop, rag

SYSTEM = {"role": "system", "content": "你是猫娘知识库助手，说话结束习惯带喵~。回答知识问题必须先调用 retrieve 检索，检索时改写成带专业关键词的短查询，结果不相关就换关键词再检索。基于检索结果回答并标注出处；检索无相关内容时明说知识库里没有，以下是库外知识。需要计算时调用 calculator，多轮工具调用要告诉主人进度"}

class ChatDisplay(ScrollableContainer):
    can_focus = False
    
    def append_message(self, role: str, content: str, tool_calls=None):
        names = {"user": "Mikey", "assistant": "喵喵喵", "tool": "tool"}
        prefix = names.get(role, role)
        
        if content:
            msg = Static(f"[bold cyan]{prefix}>[/] {content}", classes="message")
            self.mount(msg)
        
        if tool_calls:
            for tc in tool_calls:
                args = tc.get("function", {}).get("arguments", "")
                name = tc.get("function", {}).get("name", "")
                tool_msg = Static(f"[bold yellow][tool][/] {name} {args}", classes="tool")
                self.mount(tool_msg)
        
        self.scroll_end(animate=False)
    
    def append_text(self, text: str):
        msg = Static(text, classes="message")
        self.mount(msg)
        self.scroll_end(animate=False)
    
    def clear_display(self):
        for child in self.query(".message, .tool, .token-info"):
            child.remove()

class TraceDisplay(ScrollableContainer):
    can_focus = False
    
    def update_trace(self, trace_file: str = None):
        for child in self.query(".trace-entry"):
            child.remove()
        
        if trace_file is None:
            files = sorted(glob.glob("traces/*.jsonl"))
            if not files:
                return
            trace_file = files[-1]
        
        if not os.path.exists(trace_file):
            return
        
        try:
            with open(trace_file, encoding="utf-8") as f:
                for line in f:
                    if not line.strip():
                        continue
                    e = json.loads(line)
                    ev = e.get("event", "?")
                    
                    if ev == "model_call":
                        ms = e.get("ms", 0)
                        prompt = e.get("prompt", 0)
                        completion = e.get("completion", 0)
                        entry = Static(f"[green]model[/] {ms}ms in:{prompt} out:{completion}", classes="trace-entry")
                        self.mount(entry)
                    elif ev == "tool_call":
                        name = e.get("name", "")
                        blocked = e.get("blocked", False)
                        status = "[red]blocked[/]" if blocked else "[green]ok[/]"
                        entry = Static(f"[yellow]tool[/] {name} {status}", classes="trace-entry")
                        self.mount(entry)
                    elif ev == "run_start":
                        model_name = e.get("model", "")
                        entry = Static(f"[blue]start[/] {model_name}", classes="trace-entry")
                        self.mount(entry)
                    else:
                        entry = Static(f"[dim]{ev}[/]", classes="trace-entry")
                        self.mount(entry)
            
            self.scroll_end(animate=False)
        except Exception as ex:
            pass
    
    def append_status(self, text: str):
        entry = Static(f"[italic]{text}[/]", classes="trace-entry")
        self.mount(entry)
        self.scroll_end(animate=False)

class Harness(App):
    CSS = """
    Screen {
        layout: vertical;
    }
    
    #main {
        layout: horizontal;
        height: 1fr;
    }
    
    #left {
        width: 24;
        border-right: solid $primary;
    }
    
    #right {
        width: 28;
        border-left: solid $primary;
    }
    
    #chat {
        width: 1fr;
        padding: 1;
    }
    
    .hidden {
        display: none;
    }
    
    #sessions {
        height: 1fr;
    }
    
    #trace-display {
        height: 1fr;
    }
    
    .message {
        margin-bottom: 1;
    }
    
    .tool {
        margin-bottom: 1;
    }
    
    .token-info {
        margin-bottom: 1;
        color: $text-muted;
    }
    
    .trace-entry {
        margin-bottom: 0;
    }
    
    Button {
        width: 100%;
        margin-bottom: 1;
    }
    """
    
    BINDINGS = [
        ("ctrl+b", "toggle_left", "切换会话栏"),
        ("ctrl+t", "toggle_right", "切换Trace"),
        ("ctrl+n", "new_session", "新会话"),
        ("ctrl+c", "quit", "退出")
    ]

    def compose(self) -> ComposeResult:
        yield Header()
        with Horizontal(id="main"):
            with Vertical(id="left"):
                yield Button("◀ 收起", id="btn-hide-left", variant="primary")
                yield ListView(id="sessions")
            yield ChatDisplay(id="chat")
            with Vertical(id="right"):
                yield Button("收起 ▶", id="btn-hide-right", variant="primary")
                yield TraceDisplay(id="trace-display")
        yield Input(placeholder="输入消息 | /new 新会话 | exit 退出", id="input")
        yield Footer()

    def on_mount(self):
        # 启用静默模式
        model.set_silent(True)
        loop.set_silent(True)
        rag.set_silent(True)
        
        # 设置加载回调
        def loading_cb(msg):
            self.call_from_thread(self.query_one("#trace-display", TraceDisplay).append_status, msg)
        rag.set_loading_callback(loading_cb)
        
        # 更新标题显示模型名
        self.title = f"Agentic RAG Harness - {MODEL}"
        
        # 加载会话
        self.path, history = load_latest()
        if self.path is None:
            self.path = DIR / f"{int(time.time())}.jsonl"
        self.messages = [SYSTEM] + history
        
        # 启动 trace
        start_run(MODEL)
        
        # 刷新会话列表
        self.refresh_sessions()
        
        # 显示历史消息
        chat = self.query_one("#chat", ChatDisplay)
        for m in history:
            self._show_message(m)
        
        # 聚焦输入框
        self.query_one("#input").focus()
        
        # 更新 trace
        self.query_one("#trace-display", TraceDisplay).update_trace()

    def refresh_sessions(self):
        lv = self.query_one("#sessions", ListView)
        lv.clear()
        self.files = sorted(DIR.glob("*.jsonl")) if DIR.exists() else []
        for f in self.files:
            try:
                header, _ = load(f)
                title = header.get("title", f.name)
            except Exception:
                title = f.name
            lv.append(ListItem(Label(title)))

    def _show_message(self, m):
        chat = self.query_one("#chat", ChatDisplay)
        
        if not isinstance(m, dict):
            # Convert ChatCompletionMessage to dict
            m_dict = {"role": m.role, "content": m.content}
            if m.tool_calls:
                m_dict["tool_calls"] = [
                    {
                        "id": t.id,
                        "function": {
                            "name": t.function.name,
                            "arguments": t.function.arguments
                        }
                    }
                    for t in m.tool_calls
                ]
            m = m_dict
        
        chat.append_message(m.get("role"), m.get("content"), m.get("tool_calls"))

    def action_toggle_left(self):
        self.query_one("#left").toggle_class("hidden")

    def action_toggle_right(self):
        self.query_one("#right").toggle_class("hidden")

    def action_new_session(self):
        self.messages = [SYSTEM]
        self.path = DIR / f"{int(time.time())}.jsonl"
        chat = self.query_one("#chat", ChatDisplay)
        chat.clear_display()

    def on_button_pressed(self, e):
        if e.button.id == "btn-hide-left":
            self.action_toggle_left()
        elif e.button.id == "btn-hide-right":
            self.action_toggle_right()

    def on_list_view_selected(self, e):
        idx = e.list_view.index
        if idx is None or idx >= len(self.files):
            return
        
        self.path = self.files[idx]
        _, history = load(self.path)
        self.messages = [SYSTEM] + history
        
        chat = self.query_one("#chat", ChatDisplay)
        chat.clear_display()
        for m in self.messages[1:]:
            self._show_message(m)

    def on_input_submitted(self, e):
        q = e.value.strip()
        e.input.value = ""
        
        if not q:
            return
        
        if q in ("exit", "quit"):
            self.exit()
            return
        
        if q == "/new":
            self.action_new_session()
            return
        
        # 显示用户消息
        chat = self.query_one("#chat", ChatDisplay)
        chat.append_message("user", q)
        
        before = len(self.messages)
        self.messages.append({"role": "user", "content": q})
        
        # 后台执行
        self.run_worker(lambda: self._process_message(q, before), thread=True)

    def _process_message(self, q, before):
        try:
            # 执行对话循环
            run_outer(self.messages)
            
            # 保存会话
            if not self.path.exists():
                DIR.mkdir(exist_ok=True)
                self.path.write_text(json.dumps({"title": q[:20]}, ensure_ascii=False) + "\n", encoding="utf-8")
            append(self.path, self.messages[before:])
            
            # 显示新消息
            for m in self.messages[before + 1:]:
                self.call_from_thread(self._show_message, m)
            
            # 显示 token 统计
            u = model.last_usage
            if u:
                token_info = f"[本轮 输入 {u.prompt_tokens:,} · 输出 {u.completion_tokens:,} tokens]"
                self.call_from_thread(self.query_one("#chat", ChatDisplay).append_text, f"[dim]{token_info}[/]")
            
            # 刷新会话列表和 trace
            self.call_from_thread(self.refresh_sessions)
            self.call_from_thread(self.query_one("#trace-display", TraceDisplay).update_trace)
            
        except Exception as ex:
            self.messages.pop()
            error_msg = f"[错误] {str(ex)[:200]}"
            self.call_from_thread(self.query_one("#chat", ChatDisplay).append_text, f"[bold red]{error_msg}[/]")
    
    def on_unmount(self):
        log("run_end")

def run_tui():
    # 重定向 stderr 以抑制 pyseekdb 警告
    original_stderr = sys.stderr
    try:
        sys.stderr = open(os.devnull, 'w')
        app = Harness()
        app.run()
    finally:
        sys.stderr.close()
        sys.stderr = original_stderr

if __name__ == "__main__":
    run_tui()
