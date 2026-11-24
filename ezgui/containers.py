# -*- coding: utf-8 -*-
"""
ezGUI 3.0 容器與版面配置模組 (ezgui/containers.py)

=============================================================================
【本模組的核心設計哲學與思路】
=============================================================================
在現代 GUI 設計中，階層巢狀排版是最核心的需求。傳統 tkinter 往往需要開發者手動管理：
`f1 = Frame(root); f2 = Frame(f1); btn = Button(f2) ...` 繁雜且難以閱讀。

本模組帶來兩大革新：
1. 【全容器 Context Manager (with 語法支援)】：
   所有容器皆實作 `__enter__` 與 `__exit__`。搭配 App 的容器堆疊，
   開發者可以寫出與 HTML 結構 1:1 對應的縮排程式碼：
   ```python
   with app.card("會員資料"):
       with app.row():
           app.input("name", label="姓名")
           app.select("gender", ["男", "女"])
   ```
   只要在 `with` 區塊內呼叫 `app.xxx()`，元件就會自動放入該容器中，完全不需要宣告暫存變數（如 `r1`, `c2`）。

2. 【HTML 語意化工廠方法】：
   `View` 定義了全部的元件建立方法（如 `app.h1()`, `app.input()`, `app.table()` 等）。
   因為所有的頁面（Page）與容器（Card, Row, Col, Form, Tabs）都繼承自 `View`，
   所以在任何層級皆享有完全一致且可預測的 API。
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Any, Callable, Dict, List, Optional, Tuple, Union

from .core import (
    Component, ComponentMixin, font_of, mark_theme,
    safe_configure, style_widget, call_handler, create_button,
)

__all__ = [
    "View", "Container", "Div", "Row", "Col", "Grid",
    "Card", "Form", "Fieldset", "Group", "Tabs", "Details",
]


class View:
    """
    【重點基底】：所有「能容納元件的場所」（視窗頁面、版面容器、分頁）的共同基底。
    
    提供所有 HTML 風格的元件工廠方法（h1, input, button, table 等），
    並原生支援 Python 上下文管理器 (`with` 語法)。
    """

    def __init__(self, app: Any, master: Optional[tk.Widget] = None,
                 frame: Optional[tk.Widget] = None, parent: Optional[View] = None,
                 side: str = "top", grid_cols: Optional[int] = None):
        self.app = app
        self.parent = parent
        self._side = side
        self._grid_cols = grid_cols
        self._cursor = 0
        self._children: List[ComponentMixin] = []

        if frame is not None:
            self.frame = frame
        else:
            parent_master = master or (parent.frame if parent else getattr(app, "root", None))
            self.frame = tk.Frame(parent_master, bg=app.theme["bg"])
            mark_theme(self.frame, bg="bg")
        self.master = self.frame

    # ---- 作用域 Context Manager ----
    def __enter__(self) -> View:
        """進入 with 區塊時，自動將自己推入 App 的作用中容器堆疊。"""
        if self.app is not None and hasattr(self.app, "_push_container"):
            self.app._push_container(self)
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> bool:
        """離開 with 區塊時，自動從堆疊中彈出自己，恢復上層作用域。"""
        if self.app is not None and hasattr(self.app, "_pop_container"):
            self.app._pop_container(self)
        return False

    # ---- 排版放置核心邏輯 ----
    def _place(self, widget: tk.Widget, style: Optional[Dict[str, Any]] = None,
               **opts: Any) -> Tuple[str, Dict[str, Any]]:
        """
        【思路】：統一決定以 pack 還是 grid 方式放置 widget，並回傳排版快照供 hide/show 還原。
        - 若容器有指定 `_grid_cols`，則自動依照 `_cursor` 計算 row 與 col。
        - 否則預設使用 pack，垂直由上而下或水平由左至右。
        """
        style = dict(style or {})
        pad = opts.get("pad", style.get("pad", 4))
        if isinstance(pad, (tuple, list)):
            padx, pady = pad[0], pad[1] if len(pad) > 1 else pad[0]
        else:
            padx = pady = pad
        padx = opts.get("padx", padx)
        pady = opts.get("pady", pady)

        # 格狀網格排版 (Grid)
        if self._grid_cols is not None:
            cols = int(self._grid_cols)
            row = opts.get("row")
            col = opts.get("col", opts.get("column"))
            if row is None and col is None:
                r, c = divmod(self._cursor, cols)
                self._cursor += 1
            else:
                r = row or 0
                c = col or 0
            grid_opts = {
                "row": r, "column": c,
                "columnspan": opts.get("columnspan", 1),
                "rowspan": opts.get("rowspan", 1),
                "padx": padx, "pady": pady,
                "sticky": opts.get("sticky", style.get("sticky", "nsew")),
            }
            widget.grid(**grid_opts)
            return "grid", grid_opts

        # 水平/垂直線性排版 (Pack)
        side = opts.get("side", style.get("side", self._side))
        default_fill = "x" if side in ("top", "bottom") else "y"
        pack_opts = {
            "side": side,
            "fill": opts.get("fill", style.get("fill", default_fill)),
            "expand": bool(opts.get("expand", style.get("expand", False))),
            "padx": padx, "pady": pady,
        }
        if "anchor" in opts or "anchor" in style:
            pack_opts["anchor"] = opts.get("anchor", style.get("anchor"))
        widget.pack(**pack_opts)
        return "pack", pack_opts

    def _new(self, cls: Any, *args: Any, **kwargs: Any) -> Any:
        """
        【思路】：所有工廠方法的核心建構入口。
        建立元件實例、記錄於 _children、並執行 _register 將具名元件登錄至全域字典。
        """
        comp = cls(self, *args, **kwargs)
        if isinstance(comp, ComponentMixin):
            self._children.append(comp)
        if hasattr(comp, "_register"):
            comp._register()
        return comp

    def clear(self) -> View:
        """
        【思路】：清空此容器內的所有子元件與重設格狀游標。
        安全的銷毀所有 child widget，不留殘存引用。
        """
        for child in list(self.frame.winfo_children()):
            try:
                child.destroy()
            except tk.TclError:
                pass
        self._children.clear()
        self._cursor = 0
        return self

    # =======================================================================
    # 工廠方法 (HTML 標籤風格)
    # =======================================================================

    # 1. 標題與文字
    def heading(self, text: str = "", level: int = 1, **kw: Any) -> Any:
        """建立標題 <h1>~<h6>；level 支援 1 到 6。"""
        from .widgets import Heading
        return self._new(Heading, text=text, level=level, **kw)

    def h1(self, text: str = "", **kw: Any) -> Any: return self.heading(text, level=1, **kw)
    def h2(self, text: str = "", **kw: Any) -> Any: return self.heading(text, level=2, **kw)
    def h3(self, text: str = "", **kw: Any) -> Any: return self.heading(text, level=3, **kw)
    def h4(self, text: str = "", **kw: Any) -> Any: return self.heading(text, level=4, **kw)
    def h5(self, text: str = "", **kw: Any) -> Any: return self.heading(text, level=5, **kw)
    def h6(self, text: str = "", **kw: Any) -> Any: return self.heading(text, level=6, **kw)

    def p(self, text: str = "", **kw: Any) -> Any:
        """建立自動換行段落文字 <p>。"""
        from .widgets import Paragraph
        return self._new(Paragraph, text=text, **kw)

    def text(self, text: str = "", **kw: Any) -> Any:
        """Paragraph 的別名。"""
        return self.p(text, **kw)

    def label(self, text: str = "", **kw: Any) -> Any:
        """建立單行標籤文字。"""
        from .widgets import Label
        return self._new(Label, text=text, **kw)

    def code(self, text: str = "", **kw: Any) -> Any:
        """建立等寬程式碼區塊 <pre><code>。"""
        from .widgets import Code
        return self._new(Code, text=text, **kw)

    def link(self, text: Optional[str] = None, url: Optional[str] = None,
             onclick: Optional[Callable[..., Any]] = None, **kw: Any) -> Any:
        """建立超連結文字 <a>；可指定點擊 URL 或自訂 callback。"""
        from .widgets import Link
        return self._new(Link, text=text, url=url, onclick=onclick, **kw)

    def hr(self, **kw: Any) -> Any:
        """插入水平分隔線 <hr>。"""
        from .widgets import Separator
        return self._new(Separator, **kw)

    def br(self, height: int = 8, **kw: Any) -> Any:
        """插入垂直空白間隔 <br>。"""
        from .widgets import Spacer
        return self._new(Spacer, height=height, **kw)

    def badge(self, text: str = "", kind: str = "primary", **kw: Any) -> Any:
        """建立彩色小膠囊標籤 (Badge)。"""
        from .widgets import Badge
        return self._new(Badge, text=text, kind=kind, **kw)

    def banner(self, text: str = "", kind: str = "info", closable: bool = True, **kw: Any) -> Any:
        """建立頂端提示橫幅 (Banner)。"""
        from .widgets import Banner
        return self._new(Banner, text=text, kind=kind, closable=closable, **kw)

    # 2. 表單輸入類元件
    def input(self, name: Optional[str] = None, label: Optional[str] = None,
              placeholder: Optional[str] = None, default: str = "",
              password: bool = False, required: bool = False, **kw: Any) -> Any:
        """建立單行文字輸入框；支援浮顯提示 (placeholder) 與必填驗證 (required)。"""
        from .widgets import Entry
        return self._new(Entry, name=name, label=label, placeholder=placeholder,
                         default=default, password=password, required=required, **kw)

    def password(self, name: Optional[str] = None, label: Optional[str] = None,
                 placeholder: Optional[str] = None, **kw: Any) -> Any:
        """建立密碼輸入框（輸入內容顯示為星號）。"""
        return self.input(name=name, label=label, placeholder=placeholder, password=True, **kw)

    def textarea(self, name: Optional[str] = None, label: Optional[str] = None,
                 default: str = "", height: int = 5, **kw: Any) -> Any:
        """建立多行文字輸入方塊 <textarea>；內建垂直捲軸。"""
        from .widgets import Textarea
        return self._new(Textarea, name=name, label=label, default=default, height=height, **kw)

    def number(self, name: Optional[str] = None, label: Optional[str] = None,
               default: Union[int, float] = 0, minimum: Optional[float] = None,
               maximum: Optional[float] = None, step: float = 1,
               integer: bool = False, **kw: Any) -> Any:
        """建立數字棘輪輸入框 (Spinbox)；支援上下微調與邊界防護。"""
        from .widgets import Number
        return self._new(Number, name=name, label=label, default=default,
                         minimum=minimum, maximum=maximum, step=step, integer=integer, **kw)

    def slider(self, name: Optional[str] = None, label: Optional[str] = None,
               default: float = 0, minimum: float = 0, maximum: float = 100,
               step: Optional[float] = 1, show_value: bool = True, **kw: Any) -> Any:
        """建立真正可拖曳互動的滑桿 (Slider/Scale)；支援即時數值變更。"""
        from .widgets import Slider
        return self._new(Slider, name=name, label=label, default=default,
                         minimum=minimum, maximum=maximum, step=step,
                         show_value=show_value, **kw)

    def range(self, *args: Any, **kwargs: Any) -> Any:
        """Slider 的別名（對應 HTML <input type=range>）。"""
        return self.slider(*args, **kwargs)

    def progress(self, name: Optional[str] = None, value: float = 0,
                 maximum: float = 100, label: Optional[str] = None, **kw: Any) -> Any:
        """建立確定進度條 (Progressbar)；純展示狀態元件。"""
        from .widgets import Progress
        return self._new(Progress, name=name, value=value, maximum=maximum, label=label, **kw)

    def spinner(self, label: Optional[str] = None, **kw: Any) -> Any:
        """建立循環忙碌指示器 (Spinner)。"""
        from .widgets import Spinner
        return self._new(Spinner, label=label, **kw)

    def checkbox(self, name: Optional[str] = None, text: str = "",
                 checked: bool = False, **kw: Any) -> Any:
        """建立核取方塊 <input type=checkbox>，回傳 True/False。"""
        from .widgets import Checkbox
        return self._new(Checkbox, name=name, text=text, checked=checked, **kw)

    def switch(self, name: Optional[str] = None, text: str = "",
               checked: bool = False, **kw: Any) -> Any:
        """建立現代化開關按鈕 (Switch)。"""
        from .widgets import Switch
        return self._new(Switch, name=name, text=text, checked=checked, **kw)

    def select(self, name: Optional[str] = None, choices: Any = (),
               default: Optional[str] = None, label: Optional[str] = None, **kw: Any) -> Any:
        """建立下拉單選清單 <select> (Combobox)。"""
        from .widgets import Select
        return self._new(Select, name=name, choices=choices, default=default, label=label, **kw)

    def multiselect(self, name: Optional[str] = None, choices: Any = (),
                    default: Any = (), label: Optional[str] = None, **kw: Any) -> Any:
        """建立多選清單框 <select multiple>，回傳選中項目的 tuple。"""
        from .widgets import MultiSelect
        return self._new(MultiSelect, name=name, choices=choices, default=default, label=label, **kw)

    def radio(self, name: Optional[str] = None, choices: Any = (),
              default: Optional[str] = None, label: Optional[str] = None,
              vertical: bool = True, **kw: Any) -> Any:
        """建立單選按鈕組 <input type=radio>。"""
        from .widgets import Radio
        return self._new(Radio, name=name, choices=choices, default=default,
                         label=label, vertical=vertical, **kw)

    def checkbox_group(self, name: Optional[str] = None, choices: Any = (),
                       default: Any = (), label: Optional[str] = None,
                       vertical: bool = True, **kw: Any) -> Any:
        """建立多選 Checkbox 方塊群組。"""
        from .widgets import CheckBoxGroup
        return self._new(CheckBoxGroup, name=name, choices=choices, default=default,
                         label=label, vertical=vertical, **kw)

    def button(self, text: str = "確定", onclick: Optional[Callable[..., Any]] = None,
               kind: str = "primary", **kw: Any) -> Any:
        """建立按鈕 <button>；支援一鍵 set_loading 載入狀態。"""
        from .widgets import Button
        return self._new(Button, text=text, onclick=onclick, kind=kind, **kw)

    def file(self, name: Optional[str] = None, mode: str = "open",
             default: str = "", label: Optional[str] = None, **kw: Any) -> Any:
        """建立檔案或資料夾選取器。"""
        from .widgets import FilePicker
        return self._new(FilePicker, name=name, mode=mode, default=default, label=label, **kw)

    def color(self, name: Optional[str] = None, default: str = "#2563eb",
              label: Optional[str] = None, **kw: Any) -> Any:
        """建立色彩選取按鈕。"""
        from .widgets import ColorPicker
        return self._new(ColorPicker, name=name, default=default, label=label, **kw)

    def rating(self, name: Optional[str] = None, value: int = 0,
               maximum: int = 5, label: Optional[str] = None, **kw: Any) -> Any:
        """建立星等評分元件 (★ / ☆)。"""
        from .widgets import Rating
        return self._new(Rating, name=name, value=value, maximum=maximum, label=label, **kw)

    def search(self, name: Optional[str] = None, placeholder: str = "搜尋...",
               on_search: Optional[Callable[..., Any]] = None, **kw: Any) -> Any:
        """建立包含輸入框與按鈕的搜尋列。"""
        from .widgets import Search
        return self._new(Search, name=name, placeholder=placeholder, on_search=on_search, **kw)

    # 3. 資料展示類元件
    def table(self, name: Optional[str] = None, headers: Any = (),
              rows: Any = None, stripe: bool = True, sortable: bool = True, **kw: Any) -> Any:
        """建立強大資料表格；支援表頭點選排序 (▲/▼)、斑馬紋與關鍵字過濾。"""
        from .datawidgets import Table
        return self._new(Table, name=name, headers=headers, rows=rows,
                         stripe=stripe, sortable=sortable, **kw)

    def list(self, name: Optional[str] = None, items: Any = (),
             multiple: bool = False, **kw: Any) -> Any:
        """建立項目清單 (ListBox)。"""
        from .datawidgets import ListBox
        return self._new(ListBox, name=name, items=items, multiple=multiple, **kw)

    def tree(self, name: Optional[str] = None, **kw: Any) -> Any:
        """建立階層式樹狀檢視 (TreeView)。"""
        from .datawidgets import TreeView
        return self._new(TreeView, name=name, **kw)

    def image(self, path: Optional[str] = None, width: Optional[int] = None,
              height: Optional[int] = None, **kw: Any) -> Any:
        """建立圖片元件 (Image)。"""
        from .datawidgets import Image
        return self._new(Image, path=path, width=width, height=height, **kw)

    def canvas(self, name: Optional[str] = None, width: int = 300,
               height: int = 200, **kw: Any) -> Any:
        """建立高階繪圖畫布 (Canvas)。"""
        from .datawidgets import Canvas
        return self._new(Canvas, name=name, width=width, height=height, **kw)

    # 4. 版面與容器工廠
    def div(self, name: Optional[str] = None, style: Optional[Dict[str, Any]] = None, **kw: Any) -> Div:
        """建立通用區塊容器 <div>。"""
        return self._new(Div, name=name, style=style, **kw)

    def row(self, name: Optional[str] = None, **kw: Any) -> Row:
        """建立水平橫向排列容器 (Row)。"""
        return self._new(Row, name=name, **kw)

    def col(self, name: Optional[str] = None, **kw: Any) -> Col:
        """建立垂直縱向排列容器 (Col)。"""
        return self._new(Col, name=name, **kw)

    def grid(self, cols: int = 2, name: Optional[str] = None, **kw: Any) -> Grid:
        """建立格狀網格排列容器 (Grid)。"""
        return self._new(Grid, cols=cols, name=name, **kw)

    def card(self, title: Optional[str] = None, subtitle: Optional[str] = None,
             name: Optional[str] = None, **kw: Any) -> Card:
        """建立現代化卡片容器 (Card)，自帶陰影邊框、內距與可選標題。"""
        return self._new(Card, title=title, subtitle=subtitle, name=name, **kw)

    def form(self, name: Optional[str] = None, on_submit: Optional[Callable[..., Any]] = None, **kw: Any) -> Form:
        """建立表單容器 (Form)；支援整組必填驗證與 values 資料打包。"""
        return self._new(Form, name=name, on_submit=on_submit, **kw)

    def fieldset(self, title: str = "", name: Optional[str] = None, **kw: Any) -> Fieldset:
        """建立外框含標題的群組外框 <fieldset>。"""
        return self._new(Fieldset, title=title, name=name, **kw)

    def group(self, title: str = "", name: Optional[str] = None, **kw: Any) -> Fieldset:
        """Fieldset 的別名。"""
        return self.fieldset(title=title, name=name, **kw)

    def tabs(self, name: Optional[str] = None, **kw: Any) -> Tabs:
        """建立分頁標籤控制項 (Tabs)。"""
        return self._new(Tabs, name=name, **kw)

    def details(self, summary: str = "詳細資訊", text: Optional[str] = None,
                name: Optional[str] = None, open_: bool = False, **kw: Any) -> Details:
        """建立可折疊展開的收合區塊 <details>。"""
        return self._new(Details, summary=summary, text=text, name=name, open_=open_, **kw)


# ===========================================================================
# 具體容器實作
# ===========================================================================

class Container(View, ComponentMixin):
    """所有具體容器的共同基底，同時具備放元件的 View 能力與被控制的 Component 能力。"""

    def __init__(self, view: View, style: Optional[Dict[str, Any]] = None,
                 name: Optional[str] = None, side: str = "top",
                 grid_cols: Optional[int] = None, **opts: Any):
        self.style = dict(style or {})
        self.name = str(name) if name is not None else None
        custom_frame = opts.pop("frame", None)
        super().__init__(app=view.app, frame=custom_frame, parent=view, side=side, grid_cols=grid_cols)
        ComponentMixin.__init__(self, view)

        pad = self.style.get("padding", self.style.get("pad"))
        if pad is not None:
            try:
                if isinstance(pad, (tuple, list)):
                    self.frame.configure(padx=pad[0], pady=pad[1])
                else:
                    self.frame.configure(padx=pad, pady=pad)
            except (tk.TclError, AttributeError):
                pass

        self.widget = self.frame
        self._geom = view._place(self.frame, self.style, **opts)

    def _register(self) -> Container:
        if self.name and self.app is not None:
            self.app._register_component(self.name, self)
        return self


class Div(Container):
    """通用區塊容器 <div>。"""
    pass


class Row(Container):
    """
    水平排列容器 (Row)。
    子元件依序由左向右放置。使用 `br()` 強迫換行，使用 `hr()` 插入分隔線。
    """

    def __init__(self, view: View, **opts: Any):
        super().__init__(view, side="left", **opts)
        self._lines: List[tk.Frame] = []
        self._new_line()

    def _new_line(self) -> tk.Frame:
        line = tk.Frame(self.frame, bg=self.app.theme["bg"])
        line.pack(fill="x", anchor="w")
        self._lines.append(line)
        self.master = line
        return line

    def br(self, height: int = 8) -> None:
        """強制在 Row 內部換行，後續元件排列在新的一列。"""
        if height > 0:
            tk.Frame(self.master, width=1, height=height, bg=self.app.theme["bg"]).pack(side="left")
        self._new_line()

    def hr(self, **kw: Any) -> Any:
        """插入水平分隔線並換至新行。"""
        old_master = self.master
        self.master = self.frame
        try:
            from .widgets import Separator
            comp = self._new(Separator, side="top", fill="x", **kw)
        finally:
            self.master = old_master
        self._new_line()
        return comp


class Col(Container):
    """垂直排列容器 (Col)；子元件由上往下堆疊。"""
    def __init__(self, view: View, **opts: Any):
        super().__init__(view, side="top", **opts)


class Grid(Container):
    """
    格狀排列容器 (Grid)。
    自動依照 cols 欄位數量計算 row 與 column 依序排入，亦可手動覆寫。
    """
    def __init__(self, view: View, cols: int = 2, **opts: Any):
        super().__init__(view, grid_cols=int(cols), **opts)


class Card(Container):
    """
    現代化卡片容器 (Card)。
    自帶外框細線、圓潤感底色、邊距，可選配標題 (title) 與副標題 (subtitle)。
    """

    def __init__(self, view: View, title: Optional[str] = None,
                 subtitle: Optional[str] = None, **opts: Any):
        style = opts.pop("style", {}) or {}
        style.setdefault("padding", 14)
        style.setdefault("bg", view.app.theme["card"])
        super().__init__(view, style=style, **opts)

        style_widget(self.frame, self.style, self.app.theme, kind="card")
        self.frame.configure(bd=1, relief="solid")

        if title:
            lbl_title = tk.Label(self.frame, text=title, font=font_of(12, bold=True),
                                 bg=self.app.theme["card"], fg=self.app.theme["heading"],
                                 anchor="w")
            mark_theme(lbl_title, bg="card", fg="heading")
            lbl_title.pack(fill="x", pady=(0, 2))
        if subtitle:
            lbl_sub = tk.Label(self.frame, text=subtitle, font=font_of(9),
                               bg=self.app.theme["card"], fg=self.app.theme["muted"],
                               anchor="w")
            mark_theme(lbl_sub, bg="card", fg="muted")
            lbl_sub.pack(fill="x", pady=(0, 8))
        if title or subtitle:
            sep = tk.Frame(self.frame, height=1, bg=self.app.theme["border"])
            mark_theme(sep, bg="border")
            sep.pack(fill="x", pady=(0, 10))


class Form(Container):
    """
    表單容器 (Form)。
    
    【核心特性】：
    1. 提供 `form.values` 屬性，精準取得此表單內的具名欄位值字典。
    2. 支援 `validate()` 必填檢查（檢查欄位宣告之 required=True）。
    3. `submit()` 送出按鈕自動觸發驗證防呆，並將資料快照傳送至 callback。
    """

    def __init__(self, view: View, on_submit: Optional[Callable[..., Any]] = None, **opts: Any):
        super().__init__(view, **opts)
        self._submit_callbacks: List[Callable[..., Any]] = []
        if on_submit:
            self._submit_callbacks.append(on_submit)

    @property
    def values(self) -> Dict[str, Any]:
        """回傳此表單範圍內所有具名元件的數值字典。"""
        return {
            c.name: c.get()
            for c in self._children
            if getattr(c, "name", None) and hasattr(c, "get")
        }

    def validate(self) -> Tuple[bool, List[str]]:
        """檢查表單內所有 required=True 欄位，回傳 (是否合格, 錯誤訊息清單)。"""
        errors = []
        for c in self._children:
            if getattr(c, "required", False) and hasattr(c, "get"):
                val = c.get()
                if val is None or (isinstance(val, str) and not val.strip()):
                    name = getattr(c, "label_text", None) or getattr(c, "name", "此欄位")
                    errors.append(f"【{name}】為必填項目，尚未填寫！")
        return len(errors) == 0, errors

    def submit(self, text: str = "送出", onclick: Optional[Callable[..., Any]] = None,
               validate: bool = True, **kw: Any) -> Any:
        """建立表單送出按鈕；按下時自動進行防呆驗證並呼叫 callback(values)。"""
        def _on_click():
            if validate:
                ok, errors = self.validate()
                if not ok:
                    msg = "\n".join(errors)
                    if hasattr(self.app, "alert"):
                        self.app.alert(msg, title="表單驗證未通過")
                    return
            vals = self.values
            for fn in list(self._submit_callbacks):
                call_handler(fn, vals)
            if onclick:
                call_handler(onclick, vals)

        return self.button(text, onclick=_on_click, kind=kw.pop("kind", "primary"), **kw)


class Fieldset(Container):
    """外框含標題的群組外框 <fieldset>，底層採用 tk.LabelFrame。"""

    def __init__(self, view: View, title: str = "", **opts: Any):
        self.title_text = str(title)
        frame = tk.LabelFrame(
            view.frame, text=self.title_text,
            bg=view.app.theme["bg"], fg=view.app.theme["fg"],
            font=font_of(10, bold=True), bd=1, relief="groove"
        )
        mark_theme(frame, bg="bg", fg="fg")
        opts["frame"] = frame
        super().__init__(view, **opts)


Group = Fieldset


class Tabs(Container):
    """分頁控制項 (Tabs)；使用 tab(title) 回傳分頁 View 供加入元件。"""

    def __init__(self, view: View, **opts: Any):
        parent_master = getattr(view, "master", None) or getattr(view, "frame", None)
        self._notebook = ttk.Notebook(parent_master)
        opts["frame"] = self._notebook
        opts.setdefault("fill", "both")
        opts.setdefault("expand", True)
        super().__init__(view, **opts)
        self.tab_views: Dict[str, View] = {}

        def _on_tab_switched(event: Any) -> None:
            sel = self._notebook.select()
            if not sel:
                return
            try:
                selected_widget = self.app.root.nametowidget(sel)
                for v in self.tab_views.values():
                    if getattr(v, "outer", None) == selected_widget or getattr(v, "frame", None) == selected_widget:
                        if hasattr(v, "_bind_wheel"):
                            v._bind_wheel()
                        break
            except Exception:
                pass

        self._notebook.bind("<<NotebookTabChanged>>", _on_tab_switched)

    def tab(self, title: str, name: Optional[str] = None, scrollable: bool = True) -> View:
        """新增一個分頁並回傳可放元件的 View（預設支援滑鼠滾輪滾動）。"""
        title = str(title)
        if scrollable:
            outer = tk.Frame(self._notebook, bg=self.app.theme["bg"])
            mark_theme(outer, bg="bg")

            canvas = tk.Canvas(outer, bg=self.app.theme["bg"], bd=0, highlightthickness=0)
            mark_theme(canvas, bg="bg")

            scrollbar = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
            content_frame = tk.Frame(canvas, bg=self.app.theme["bg"])
            mark_theme(content_frame, bg="bg")

            canvas_window = canvas.create_window((0, 0), window=content_frame, anchor="nw")

            def _on_frame_configure(e: Any) -> None:
                canvas.configure(scrollregion=canvas.bbox("all"))

            def _on_canvas_configure(e: Any) -> None:
                canvas.itemconfig(canvas_window, width=e.width)

            content_frame.bind("<Configure>", _on_frame_configure)
            canvas.bind("<Configure>", _on_canvas_configure)
            canvas.configure(yscrollcommand=scrollbar.set)

            def _on_mousewheel(e: Any) -> None:
                if e.num == 4:
                    delta = -2
                elif e.num == 5:
                    delta = 2
                elif getattr(e, "delta", 0):
                    delta = -1 * int(e.delta / 60)
                else:
                    delta = -1
                canvas.yview_scroll(delta, "units")

            def _bind_wheel(e: Any = None) -> None:
                self.app.root.bind_all("<Button-4>", _on_mousewheel)
                self.app.root.bind_all("<Button-5>", _on_mousewheel)
                self.app.root.bind_all("<MouseWheel>", _on_mousewheel)

            outer.bind("<Enter>", _bind_wheel)
            content_frame.bind("<Enter>", _bind_wheel)

            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")

            self._notebook.add(outer, text=title)
            view = View(self.app, frame=content_frame, parent=self)
            view.canvas = canvas
            view.outer = outer
            view._bind_wheel = _bind_wheel
        else:
            page_frame = tk.Frame(self._notebook, bg=self.app.theme["bg"])
            mark_theme(page_frame, bg="bg")
            self._notebook.add(page_frame, text=title)
            view = View(self.app, frame=page_frame, parent=self)

        self.tab_views[title] = view
        if name:
            self.tab_views[name] = view
            self.app._register_component(name, view)
        return view

    def select(self, title_or_name: str) -> Tabs:
        """以標題或名稱切換分頁。"""
        target = self.tab_views.get(title_or_name)
        if target:
            target_widget = getattr(target, "outer", None) or target.frame
            if target_widget:
                self._notebook.select(target_widget)
        return self


class Details(Container):
    """可折疊展開的收合區塊 <details>。"""

    def __init__(self, view: View, summary: str = "詳細資訊",
                 text: Optional[str] = None, open_: bool = False, **opts: Any):
        super().__init__(view, **opts)
        self.summary_text = summary
        self.is_open = bool(open_)

        self.btn_toggle = create_button(
            self.frame, text=("▼ " if self.is_open else "▶ ") + summary,
            command=self.toggle, relief="flat", bd=0, highlightthickness=0,
            anchor="w", padx=4, pady=3,
            font=font_of(10, bold=True), bg=self.app.theme["bg"], fg=self.app.theme["fg"]
        )
        mark_theme(self.btn_toggle, bg="bg", fg="fg")
        self.btn_toggle.pack(fill="x", pady=2)

        self.content_frame = tk.Frame(self.frame, bg=self.app.theme["bg"])
        mark_theme(self.content_frame, bg="bg")
        self.master = self.content_frame
        if text:
            self.p(text)

        if self.is_open:
            self.content_frame.pack(fill="both", expand=True, padx=12, pady=4)

    def toggle(self) -> Details:
        self.is_open = not self.is_open
        if self.is_open:
            self.content_frame.pack(fill="both", expand=True, padx=12, pady=4)
            self.btn_toggle.configure(text=f"▼ {self.summary_text}")
        else:
            self.content_frame.pack_forget()
            self.btn_toggle.configure(text=f"▶ {self.summary_text}")
        return self
