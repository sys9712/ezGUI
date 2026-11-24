# -*- coding: utf-8 -*-
"""
ezGUI 3.0 主應用程式核心模組 (ezgui/app.py)

=============================================================================
【本模組的核心設計哲學與思路】
=============================================================================
1. 【容器作用域堆疊 (Container Scope Stack)】：
   本類別最核心的魔術在於 `_container_stack`：
   當進入任何容器的 `with container:` 區塊時，該容器會被推入 `app._container_stack`。
   `app._new(...)` 永遠轉發至 `self.active_view`（即堆疊頂端的最內層容器），
   讓 `with app.row(): app.button("A")` 能夠全自動歸位，完全消除舊版必須用
   `r = app.row(); r.button("A")` 的繁瑣樣板語法。

2. 【跨執行緒安全幫浦 (Queue Pump)】：
   tkinter 嚴禁在非主執行緒直接觸碰 UI 元件，否則會發生記憶體段錯誤 (Segmentation Fault)。
   `App` 內建一個線程安全的 Queue 與以 `after(40ms)` 定時巡檢的幫浦機制：
   `run_task(task_fn, on_done, on_error)` 將耗時任務交付背景執行緒，
   而 `on_done` 與 `on_error` 回呼則透過隊列自動調度回主執行緒執行，徹底杜絕畫面卡死與多執行緒競態。

3. 【頁面路由與導覽 (Page & Navbar)】：
   支援多頁面系統，每個 `Page` 預設具備畫布捲動區 (ScrollArea)，
   內容超出視窗高度時自動出現捲軸，並支援滑鼠滾輪瀏覽。
"""

from __future__ import annotations

import queue
import sys
import threading
import tkinter as tk
from tkinter import ttk
from typing import Any, Callable, Dict, List, Optional, Tuple, Union

from .core import (
    ValuesDict, font_of, get_theme, mark_theme, recolor_tree,
    resolve_theme, safe_configure, style_widget, call_handler,
    set_current_app, create_button,
)
from .containers import View, Row, Col, Grid, Card, Form, Tabs, Details, Div

__all__ = ["App", "Page", "enable_high_dpi"]


def enable_high_dpi() -> None:
    """
    【思路】：在建立 tk.Tk() 之前通知 Windows 開啟進程 High-DPI 感知。
    使視窗在高解析度螢幕（如 2K / 4K 螢幕）下字體與圖標呈現清晰銳利，不再模糊縮放。
    """
    if sys.platform == "win32":
        try:
            import ctypes
            try:
                ctypes.windll.shcore.SetProcessDpiAwareness(1)
            except Exception:
                ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


class Page(View):
    """
    【重點架構】：可切換的獨立視窗頁面。
    
    預設為可捲動 (`scrollable=True`)：內部包裝 Canvas + Scrollbar，
    內容超出視窗邊界時自動啟用滾動條，並支援滑鼠滾輪上下滾動。
    """

    def __init__(self, app: App, name: str, title: Optional[str] = None,
                 scrollable: bool = True):
        self.name = str(name)
        self.title = str(title or name)
        self.scrollable = bool(scrollable)

        if self.scrollable:
            outer = tk.Frame(app._pages_frame, bg=app.theme["bg"])
            mark_theme(outer, bg="bg")

            canvas = tk.Canvas(outer, bg=app.theme["bg"], bd=0, highlightthickness=0)
            mark_theme(canvas, bg="bg")

            scrollbar = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
            content_frame = tk.Frame(canvas, bg=app.theme["bg"])
            mark_theme(content_frame, bg="bg")

            canvas_window = canvas.create_window((0, 0), window=content_frame, anchor="nw")

            # 當內部內容或視窗大小變更時，自動更新捲動範圍與寬度適配
            def _on_frame_configure(e: Any) -> None:
                canvas.configure(scrollregion=canvas.bbox("all"))

            def _on_canvas_configure(e: Any) -> None:
                canvas.itemconfig(canvas_window, width=e.width)

            content_frame.bind("<Configure>", _on_frame_configure)
            canvas.bind("<Configure>", _on_canvas_configure)
            canvas.configure(yscrollcommand=scrollbar.set)

            # 跨平台滑鼠滾輪支援（Windows/macOS: MouseWheel, Linux: Button-4/5）
            def _on_mousewheel(e: Any) -> None:
                delta = -1 * int(e.delta / 120) if e.delta else (1 if e.num == 5 else -1)
                canvas.yview_scroll(delta, "units")

            canvas.bind_all("<MouseWheel>", _on_mousewheel)
            canvas.bind_all("<Button-4>", _on_mousewheel)
            canvas.bind_all("<Button-5>", _on_mousewheel)

            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")

            self.outer = outer
            self.canvas = canvas
            super().__init__(app=app, frame=content_frame)
        else:
            frame = tk.Frame(app._pages_frame, bg=app.theme["bg"])
            mark_theme(frame, bg="bg")
            self.outer = frame
            super().__init__(app=app, frame=frame)

    def to_top(self) -> Page:
        """滾動至頁面頂端。"""
        if self.scrollable and hasattr(self, "canvas"):
            self.canvas.yview_moveto(0.0)
        return self

    def to_bottom(self) -> Page:
        """滾動至頁面底端。"""
        if self.scrollable and hasattr(self, "canvas"):
            self.canvas.yview_moveto(1.0)
        return self


class App(View):
    """
    【重點核心】：ezGUI 頂層應用程式。
    
    【核心特色】
    1. 雙向響應式字典：直接指派 `app.values['name'] = x` 即可同步更新畫面與觸發事件。
    2. 容器作用域堆疊：`with app.row(): app.button()` 自動歸位。
    3. 執行緒安全任務：`run_task()` 安全在背景執行並回到主執行緒。
    4. 直覺的多頁面路由：`app.page("name")`, `app.navbar()`, `app.go("name")`。
    """

    def __init__(self, title: str = "ezGUI 應用程式", width: int = 800,
                 height: int = 600, size: Optional[Tuple[int, int]] = None,
                 min_size: Optional[Tuple[int, int]] = None, theme: str = "auto",
                 resizable: Union[bool, Tuple[bool, bool]] = True,
                 icon: Optional[str] = None, status: str = "",
                 dpi_aware: bool = True, high_dpi: Optional[bool] = None,
                 scrollable: bool = False):
        use_dpi = high_dpi if high_dpi is not None else dpi_aware
        if use_dpi:
            enable_high_dpi()

        if size is not None and len(size) == 2:
            width, height = size

        self.root = tk.Tk()
        self.root.title(str(title))
        self.root.geometry(f"{width}x{height}")
        
        if min_size is not None and len(min_size) == 2:
            self.root.minsize(min_size[0], min_size[1])

        if isinstance(resizable, (tuple, list)) and len(resizable) == 2:
            self.root.resizable(bool(resizable[0]), bool(resizable[1]))
        else:
            self.root.resizable(bool(resizable), bool(resizable))

        if icon:
            try:
                self.root.iconphoto(False, tk.PhotoImage(file=icon))
            except Exception:
                pass

        # 主題色彩解析
        try:
            ttk_style = ttk.Style()
            if "clam" in ttk_style.theme_names():
                ttk_style.theme_use("clam")
        except Exception:
            pass

        self._theme, self._theme_mode = resolve_theme(theme)
        self.root.configure(bg=self._theme["bg"])

        # 核心內部資料表
        set_current_app(self)
        self.pages: Dict[str, Page] = {}
        self.current_page: Optional[Page] = None
        self._components: Dict[str, Any] = {}
        self._bind_handlers: Dict[str, List[Callable[..., Any]]] = {}
        self._container_stack: List[View] = []
        self._syncing_value: Optional[str] = None
        self._closed = False

        # 雙向響應式 values 字典
        self.values = ValuesDict(self)

        # 跨執行緒調度佇列與計時器
        self._task_queue: queue.Queue[Tuple[Callable[..., Any], Tuple[Any, ...]]] = queue.Queue()
        self._queue_timer: Optional[str] = None

        # 生命週期與全域錯誤回呼
        self._on_close_callbacks: List[Callable[[App], Any]] = []
        self._error_handlers: List[Callable[[Exception], Any]] = []

        # 頂部導覽列容器與底部狀態列
        self._nav_frame = tk.Frame(self.root, bg=self._theme["bg"])
        self._nav_frame.pack(side="top", fill="x")
        self._nav_buttons: Dict[str, tk.Widget] = {}

        self._status_label = tk.Label(self.root, text=str(status), font=font_of(9),
                                      bg=self._theme["bg"], fg=self._theme["muted"], anchor="w")
        self._status_label.pack(side="bottom", fill="x", padx=8, pady=2)

        self._pages_frame = tk.Frame(self.root, bg=self._theme["bg"])
        self._pages_frame.pack(fill="both", expand=True)

        # 初始化 View 基底
        super().__init__(app=self, frame=self._pages_frame)

        # 建立預設首頁
        self.page("main", title="首頁", scrollable=scrollable)
        self.go("main")

        if icon:
            self.icon(icon)

        # 註冊視窗關閉協議 WM_DELETE_WINDOW 與排程幫浦
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self._start_queue_pump()

    # ---- 屬性與主題 ----
    @property
    def theme(self) -> Dict[str, str]:
        """目前主題設定色彩字典。"""
        return dict(self._theme)

    def set_theme(self, theme_spec: Union[str, Dict[str, str]]) -> App:
        """動態切換主題 ('light', 'dark', 'auto' 或自訂色彩 dict)。"""
        new_theme, mode = resolve_theme(theme_spec)
        self._theme = new_theme
        self._theme_mode = mode
        recolor_tree(self.root, self._theme)
        return self

    # ---- 作用域堆疊 (Scope Stack) ----
    def _push_container(self, container: View) -> None:
        """將容器推入活躍作用域堆疊。"""
        self._container_stack.append(container)

    def _pop_container(self, container: View) -> None:
        """自作用域堆疊彈出容器。"""
        if self._container_stack and self._container_stack[-1] is container:
            self._container_stack.pop()

    @property
    def active_view(self) -> View:
        """回傳目前活躍的容器；若目前無 with 容器則回傳當前頁面。"""
        if self._container_stack:
            return self._container_stack[-1]
        return self.current_page or self

    def _new(self, cls: Any, *args: Any, **kwargs: Any) -> Any:
        """工廠方法統一路由至當前活躍的容器。"""
        return self.active_view._new(cls, *args, **kwargs)

    # ---- 頁面與導覽 ----
    def page(self, name: str, title: Optional[str] = None, scrollable: bool = True) -> Page:
        """建立（或取得）一個頁面。"""
        name = str(name)
        if name in self.pages:
            p = self.pages[name]
            if title:
                p.title = str(title)
            return p
        p = Page(self, name=name, title=title, scrollable=scrollable)
        self.pages[name] = p
        if self.current_page is None:
            self.current_page = p
        return p

    def go(self, name_or_page: Union[str, Page]) -> Page:
        """切換顯示指定的頁面。"""
        target_name = name_or_page.name if isinstance(name_or_page, Page) else str(name_or_page)
        if target_name not in self.pages:
            raise KeyError(f"頁面 [{target_name}] 不存在！可用頁面：{list(self.pages.keys())}")

        target = self.pages[target_name]
        for p in self.pages.values():
            if p is not target:
                p.outer.pack_forget()

        target.outer.pack(fill="both", expand=True)
        self.current_page = target

        # 更新導覽列高亮按鈕樣式
        for name, btn in self._nav_buttons.items():
            is_active = (name == target_name)
            btn.configure(
                relief="solid" if is_active else "flat",
                fg=self.theme["primary"] if is_active else self.theme["fg"]
            )
        return target

    def navbar(self, items: Optional[Union[List[str], Dict[str, str]]] = None) -> App:
        """
        在視窗頂端建立固定導覽列。
        若不傳入 items 參數，將自動為目前所有已建立的頁面產生對應按鈕。
        """
        for w in self._nav_frame.winfo_children():
            w.destroy()
        self._nav_buttons.clear()

        pages_to_show = []
        if items is None:
            pages_to_show = [(p.title, name) for name, p in self.pages.items()]
        elif isinstance(items, dict):
            pages_to_show = list(items.items())
        else:
            for it in items:
                pages_to_show.append((it, it))

        for label, page_name in pages_to_show:
            btn = create_button(
                self._nav_frame, text=label, font=font_of(10, bold=True),
                relief="flat", bd=0, highlightthickness=0,
                padx=12, pady=4, cursor="hand2",
                command=lambda p=page_name: self.go(p)
            )
            style_widget(btn, None, self.theme)
            btn.pack(side="left", padx=4, pady=4)
            self._nav_buttons[str(page_name)] = btn

        if self.current_page:
            self.go(self.current_page.name)
        return self

    # ---- 雙向資料與元件註冊 ----
    def _register_component(self, name: str, comp: Any) -> None:
        self._components[name] = comp

    def _on_component_value_changed(self, name: str, value: Any) -> None:
        """當元件數值改變時，同步寫入 values 字典並觸發所有綁定監聽器。"""
        self._syncing_value = name
        try:
            self.values[name] = value
        finally:
            self._syncing_value = None

        for fn in list(self._bind_handlers.get(name, ())):
            call_handler(fn, value)

    def set_value(self, name: str, value: Any) -> App:
        """設定具名元件的值，自動連動畫面與發布事件。"""
        self._syncing_value = name
        try:
            comp = self._components.get(name)
            if comp and hasattr(comp, "set"):
                comp.set(value)
            else:
                self._on_component_value_changed(name, value)
        finally:
            self._syncing_value = None
        return self

    def value(self, name: str, default: Any = None) -> Any:
        """取得具名元件目前的值。"""
        return self.values.get(name, default)

    def bind(self, name: str, fn: Callable[[Any], None], once: bool = False) -> App:
        """監聽具名欄位的值變更。once=True 表示觸發一次後自動解除。"""
        if once:
            def _once_wrapper(val: Any):
                self.unbind(name, _once_wrapper)
                call_handler(fn, val)
            target_fn = _once_wrapper
        else:
            target_fn = fn
        self._bind_handlers.setdefault(name, []).append(target_fn)
        return self

    def unbind(self, name: Optional[str] = None, fn: Optional[Callable[..., Any]] = None) -> App:
        """解除欄位監聽回呼。"""
        if name is None:
            self._bind_handlers.clear()
        elif fn is None:
            self._bind_handlers.pop(name, None)
        else:
            lst = self._bind_handlers.get(name, [])
            if fn in lst:
                lst.remove(fn)
        return self

    # ---- 視窗控制 ----
    def title(self, text: Optional[str] = None) -> Union[str, App]:
        """讀取或設定視窗標題。"""
        if text is None:
            return self.root.title()
        self.root.title(str(text))
        return self

    def status(self, text: str = "") -> App:
        """更新視窗底部狀態列文字。"""
        self._status_label.configure(text=str(text))
        return self

    def center(self) -> App:
        """將主視窗搬移至螢幕正中央。"""
        self.root.update_idletasks()
        w, h = self.root.winfo_width(), self.root.winfo_height()
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        self.root.geometry(f"+{max(0, (sw - w) // 2)}+{max(0, (sh - h) // 2)}")
        return self

    def icon(self, path: str) -> App:
        """設定視窗圖示。"""
        try:
            img = tk.PhotoImage(file=path)
            self.root.iconphoto(True, img)
            self._icon_cache = img
        except Exception:
            pass
        return self

    def fullscreen(self, enable: bool = True) -> App:
        """切換全螢幕模式。"""
        self.root.attributes("-fullscreen", bool(enable))
        return self

    # ---- 跨執行緒調度與背景任務 ----
    def _pump_task_queue(self) -> None:
        """排空當前背景任務隊列中的所有回呼。"""
        while True:
            try:
                fn, args = self._task_queue.get_nowait()
            except queue.Empty:
                break
            try:
                fn(*args)
            except Exception as exc:
                self._dispatch_error(exc)

    def _start_queue_pump(self) -> None:
        """定時在主執行緒排空背景任務回呼隊列。"""
        def _pump():
            self._pump_task_queue()
            if not self._closed:
                self._queue_timer = self.root.after(40, _pump)

        self._queue_timer = self.root.after(40, _pump)

    def call_soon(self, fn: Callable[..., Any], *args: Any) -> None:
        """執行緒安全地將函式呼叫排入 Tk 主執行緒執行。"""
        self._task_queue.put((fn, args))

    def run_task(self, task_fn: Callable[..., Any],
                 on_done: Optional[Callable[[Any], Any]] = None,
                 on_error: Optional[Callable[[Exception], Any]] = None) -> threading.Thread:
        """
        【重點】：在背景 Daemon 執行緒非同步執行耗時工作，不卡死 UI 介面，
        完成時安全回到主執行緒呼叫 `on_done(result)` 或 `on_error(exception)`。
        """
        def _worker():
            try:
                res = task_fn()
            except Exception as exc:
                if on_error:
                    self.call_soon(on_error, exc)
                else:
                    self._dispatch_error(exc)
            else:
                if on_done:
                    self.call_soon(on_done, res)

        th = threading.Thread(target=_worker, daemon=True)
        th.start()
        return th

    # ---- 錯誤處理與生命週期 ----
    def on_error(self, fn: Callable[[Exception], Any]) -> App:
        """註冊全域錯誤監聽器。"""
        self._error_handlers.append(fn)
        return self

    def _dispatch_error(self, exc: Exception) -> None:
        if self._error_handlers:
            for h in self._error_handlers:
                call_handler(h, exc)
        else:
            import traceback
            traceback.print_exception(type(exc), exc, exc.__traceback__)
            sys.stderr.write(f"[ezGUI 未處理錯誤] {type(exc).__name__}: {exc}\n")

    def on_close(self, fn: Callable[[App], Any]) -> App:
        """註冊視窗關閉時的回呼函式。"""
        self._on_close_callbacks.append(fn)
        return self

    def close(self) -> None:
        """安全關閉應用程式並銷毀視窗與計時器。"""
        if self._closed:
            return
        self._closed = True
        for fn in self._on_close_callbacks:
            call_handler(fn, self)
        try:
            self.root.destroy()
        except tk.TclError:
            pass

    def run(self) -> None:
        """將視窗置中並進入 tkinter 事件主迴圈。"""
        self.center()
        self.root.mainloop()

    # ---- 對話框快捷方法 ----
    def alert(self, *args: Any, **kwargs: Any) -> None:
        from .dialogs import alert
        kwargs.setdefault("parent", self.root)
        kwargs.setdefault("theme", self.theme)
        return alert(*args, **kwargs)

    def confirm(self, *args: Any, **kwargs: Any) -> bool:
        from .dialogs import confirm
        kwargs.setdefault("parent", self.root)
        kwargs.setdefault("theme", self.theme)
        return confirm(*args, **kwargs)

    def prompt(self, *args: Any, **kwargs: Any) -> Optional[str]:
        from .dialogs import prompt
        kwargs.setdefault("parent", self.root)
        kwargs.setdefault("theme", self.theme)
        return prompt(*args, **kwargs)

    def choice(self, *args: Any, **kwargs: Any) -> Optional[str]:
        from .dialogs import choice
        kwargs.setdefault("parent", self.root)
        kwargs.setdefault("theme", self.theme)
        return choice(*args, **kwargs)

    def toast(self, *args: Any, **kwargs: Any) -> Any:
        from .dialogs import toast
        kwargs.setdefault("parent", self.root)
        kwargs.setdefault("theme", self.theme)
        return toast(*args, **kwargs)

    def open_file(self, *args: Any, **kw: Any) -> Any:
        from .dialogs import open_file
        kw.setdefault("parent", self.root)
        return open_file(*args, **kw)

    def save_as(self, *args: Any, **kw: Any) -> Any:
        from .dialogs import save_as
        kw.setdefault("parent", self.root)
        return save_as(*args, **kw)

    def form_dialog(self, *args: Any, **kw: Any) -> Optional[Dict[str, Any]]:
        from .dialogs import form_dialog
        kw.setdefault("parent", self.root)
        kw.setdefault("theme", self.theme)
        return form_dialog(*args, **kw)

    # ---- Context Manager ----
    def __enter__(self) -> App:
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> bool:
        self.close()
        return False
