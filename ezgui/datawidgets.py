# -*- coding: utf-8 -*-
"""
ezGUI 3.0 資料展示元件模組 (ezgui/datawidgets.py)

=============================================================================
【本模組的核心設計哲學與思路】
=============================================================================
1. 【高實用性資料表格 (Table)】：
   tkinter 原生的 ttk.Treeview 預設沒有「表頭點擊排序」與「斑馬紋自動對比色彩」。
   本模組全面包裝：
     (a) 【表頭點選排序 (▲/▼)】：點擊任一欄位標題，自動切換升序與降序，
         且自動判斷字串是否能轉為浮點數，兼顧數字排序 (1, 2, 10) 與英數字典排序。
     (b) 【智慧斑馬紋 (Stripe)】：奇數與偶數列交替換色，隨主題動態調節，表格閱讀不眼花。
     (c) 【關鍵字過濾 (filter)】：即時篩選包含關鍵字的資料列。
     (d) 【直覺資料取值】：`get()` 直接回傳由欄位標題為 key 的 dict（或多選時 list of dict）。

2. 【零依賴圖片展示 (Image)】：
   原生 tkinter PhotoImage 僅支援 PNG 與 GIF。本模組優先嘗試 Pillow (PIL)
   以支援 JPG、WebP、BMP 等各式圖檔，但在沒有裝 Pillow 的純標準庫環境下，
   亦能優雅顯示 alt 提示文字，絕不報錯崩潰。
"""

from __future__ import annotations

import os
import tkinter as tk
from tkinter import ttk
from typing import Any, Callable, Dict, List, Optional, Tuple, Union

from .core import (
    Component, ComponentMixin, font_of, mark_theme,
    safe_configure, style_widget, call_handler,
)

__all__ = ["Table", "ListBox", "TreeView", "Image", "Canvas"]


class Table(Component):
    """
    【重點元件】：高階資料表格 (Table)。
    
    【核心特性】
    - 表頭點選排序 (Column Sorting)：點擊任一欄位標題自動切換升序 ▲ / 降序 ▼。
    - 斑馬紋交替換色 (Stripe)：自動配合亮暗主題計算對比底色。
    - 快速關鍵字過濾 (filter)。
    - 選取列資料雙向取值 (get() 回傳選中列的 dict 或 list of dict)。
    """

    def __init__(self, view: Any, name: Optional[str] = None, headers: Any = (),
                 rows: Any = None, stripe: bool = True, sortable: bool = True,
                 selectmode: str = "browse", height: int = 8, **opts: Any):
        super().__init__(view, name=name, **opts)
        self.headers = [str(h) for h in headers]
        self.sortable = bool(sortable)
        self.stripe = bool(stripe)
        self._sort_reverse: Dict[str, bool] = {h: False for h in self.headers}
        self._all_rows: List[Dict[str, Any]] = []

        theme = view.app.theme
        frame = tk.Frame(view.master, bg=theme["bg"])
        mark_theme(frame, bg="bg")

        tree = ttk.Treeview(frame, columns=self.headers, show="headings",
                            selectmode=selectmode, height=height)

        for h in self.headers:
            tree.heading(h, text=h,
                         command=(lambda col=h: self.sort_by(col)) if self.sortable else None)
            tree.column(h, width=120, anchor="w")

        v_bar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        h_bar = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=v_bar.set, xscrollcommand=h_bar.set)

        tree.grid(row=0, column=0, sticky="nsew")
        v_bar.grid(row=0, column=1, sticky="ns")
        h_bar.grid(row=1, column=0, sticky="ew")
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        tree.bind("<<TreeviewSelect>>", lambda e: self._on_select())

        self._tree = tree
        self._frame = frame
        self._focus_target = tree

        # 斑馬紋樣式設定
        self._update_stripe_styles()

        self._place(frame, fill="both", expand=True, pady=4)
        if rows:
            self.set_rows(rows)

    def _update_stripe_styles(self) -> None:
        """依據目前主題更新奇偶數行背景色。"""
        theme = self.app.theme
        bg_even = theme.get("stripe_even", theme.get("field", "#ffffff"))
        bg_odd = theme.get("stripe_odd", "#f1f5f9")
        fg = theme.get("fg", "#0f172a")
        self._tree.tag_configure("even", background=bg_even, foreground=fg)
        self._tree.tag_configure("odd", background=bg_odd, foreground=fg)

    def apply_theme(self, theme: Dict[str, str]) -> None:
        self._update_stripe_styles()

    def _on_select(self) -> None:
        self._emit("select")
        self._emit("change")

    def sort_by(self, col: str) -> None:
        """
        【思路】：依指定欄位重新排序表格資料。
        智慧數值判斷：先嘗試將字串轉為 float 進行數字排序，失敗時退回一般英文字串排序。
        表頭動態附加 ▲ / ▼ 標記。
        """
        reverse = self._sort_reverse.get(col, False)
        self._sort_reverse[col] = not reverse

        def _sort_key(item: Dict[str, Any]) -> Any:
            val = item.get(col, "")
            try:
                return (0, float(val))
            except (ValueError, TypeError):
                return (1, str(val).lower())

        self._all_rows.sort(key=_sort_key, reverse=reverse)
        for h in self.headers:
            if h == col:
                arrow = " ▼" if reverse else " ▲"
                self._tree.heading(h, text=f"{h}{arrow}")
            else:
                self._tree.heading(h, text=h)

        self._render_rows(self._all_rows)

    def _render_rows(self, rows: List[Dict[str, Any]]) -> None:
        """清空現存畫面並重新插入指定的 rows。"""
        self._tree.delete(*self._tree.get_children())
        for idx, r in enumerate(rows):
            values = [r.get(h, "") for h in self.headers]
            tag = "odd" if (self.stripe and idx % 2 == 1) else "even"
            self._tree.insert("", "end", values=values, tags=(tag,))

    def set_rows(self, rows: Any) -> Table:
        """整批替換表格內容；支援 list of dict 或 list of list/tuple。"""
        formatted = []
        for r in (rows or ()):
            if isinstance(r, dict):
                formatted.append({h: r.get(h, "") for h in self.headers})
            else:
                r_list = list(r)
                formatted.append({
                    h: (r_list[i] if i < len(r_list) else "")
                    for i, h in enumerate(self.headers)
                })
        self._all_rows = formatted
        self._render_rows(self._all_rows)
        self._emit("change")
        return self

    def add_row(self, row: Any) -> Table:
        """在表格末端追加一列資料。"""
        if isinstance(row, dict):
            r_dict = {h: row.get(h, "") for h in self.headers}
        else:
            r_list = list(row)
            r_dict = {h: (r_list[i] if i < len(r_list) else "") for i, h in enumerate(self.headers)}
        self._all_rows.append(r_dict)
        idx = len(self._all_rows) - 1
        tag = "odd" if (self.stripe and idx % 2 == 1) else "even"
        values = [r_dict.get(h, "") for h in self.headers]
        self._tree.insert("", "end", values=values, tags=(tag,))
        self._emit("change")
        return self

    def clear(self) -> Table:
        """清空所有列資料。"""
        return self.set_rows([])

    def filter(self, keyword: str) -> Table:
        """依照關鍵字即時篩選可見列（不區分大小寫）。"""
        kw = str(keyword).strip().lower()
        if not kw:
            self._render_rows(self._all_rows)
            return self
        filtered = [
            r for r in self._all_rows
            if any(kw in str(val).lower() for val in r.values())
        ]
        self._render_rows(filtered)
        return self

    def selected_rows(self) -> List[Dict[str, Any]]:
        """取得目前所有被使用者選取的資料列 (list of dict)。"""
        res = []
        for item_id in self._tree.selection():
            vals = self._tree.item(item_id, "values")
            res.append(dict(zip(self.headers, vals)))
        return res

    def get(self) -> Any:
        sel = self.selected_rows()
        if str(self._tree.cget("selectmode")) == "extended":
            return sel
        return sel[0] if sel else None

    def _set_raw(self, value: Any) -> None:
        pass


class ListBox(Component):
    """一般清單選取元件 (ListBox)；支援單選與多選模式。"""

    def __init__(self, view: Any, name: Optional[str] = None, items: Any = (),
                 multiple: bool = False, height: int = 6, width: int = 24, **opts: Any):
        super().__init__(view, name=name, **opts)
        self.multiple = bool(multiple)
        self.items = [str(x) for x in items]

        theme = view.app.theme
        frame = tk.Frame(view.master, bg=theme["bg"])
        mark_theme(frame, bg="bg")

        lb = tk.Listbox(frame, selectmode="multiple" if multiple else "browse",
                        height=height, width=width, relief="solid", bd=1,
                        exportselection=False)
        style_widget(lb, self.style, theme, kind="field", size=10)

        bar = ttk.Scrollbar(frame, orient="vertical", command=lb.yview)
        lb.configure(yscrollcommand=bar.set)

        for it in self.items:
            lb.insert("end", it)

        lb.bind("<<ListboxSelect>>", lambda e: self._on_select())
        lb.pack(side="left", fill="both", expand=True)
        bar.pack(side="right", fill="y")

        self._lb = lb
        self._focus_target = lb
        self._place(frame, fill="both", expand=True, pady=3)

    def apply_theme(self, theme: Dict[str, str]) -> None:
        self._update_stripe_styles()

    def _on_select(self) -> None:
        self._emit("select")
        self._emit("change")

    def get(self) -> Any:
        sel = [self._lb.get(i) for i in self._lb.curselection()]
        return sel if self.multiple else (sel[0] if sel else None)

    def set_items(self, items: Any) -> ListBox:
        self.items = [str(x) for x in items]
        self._lb.delete(0, "end")
        for it in self.items:
            self._lb.insert("end", it)
        return self


class TreeView(Component):
    """階層式樹狀檢視元件 (TreeView)；可使用 `add(text, parent)` 構建樹狀目錄。"""

    def __init__(self, view: Any, name: Optional[str] = None, height: int = 8, **opts: Any):
        super().__init__(view, name=name, **opts)
        theme = view.app.theme
        frame = tk.Frame(view.master, bg=theme["bg"])
        mark_theme(frame, bg="bg")

        tree = ttk.Treeview(frame, height=height)
        tree.heading("#0", text="項目", anchor="w")

        bar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=bar.set)

        tree.pack(side="left", fill="both", expand=True)
        bar.pack(side="right", fill="y")

        self._tree = tree
        self._focus_target = tree
        tree.bind("<<TreeviewSelect>>", lambda e: self._emit("select"))
        self._place(frame, fill="both", expand=True, pady=3)

    def add(self, text: str, parent: str = "", item_id: Optional[str] = None) -> str:
        kw = {"text": str(text)}
        if item_id:
            kw["iid"] = item_id
        return self._tree.insert(parent, "end", **kw)

    def insert(self, parent: str = "", text: str = "", item_id: Optional[str] = None, **kw: Any) -> str:
        """add 的別名與擴展，支援以 parent 為首個位置參數。"""
        txt = text or kw.get("text", "")
        return self.add(text=txt, parent=parent, item_id=item_id)

    def get(self) -> Optional[str]:
        sel = self._tree.selection()
        if sel:
            return self._tree.item(sel[0], "text")
        return None


class Image(Component):
    """圖片展示元件 (Image)；支援 PNG/GIF/JPG (有 Pillow 時自動支援更多格式)。"""

    def __init__(self, view: Any, path: Optional[str] = None,
                 width: Optional[int] = None, height: Optional[int] = None,
                 alt: str = "（圖片無法載入）", **opts: Any):
        path = path or opts.pop("source", None)
        size = opts.pop("size", None)
        if size and len(size) == 2:
            width, height = size
        super().__init__(view, **opts)
        self.alt = alt
        self.target_w = width
        self.target_h = height

        lbl = tk.Label(view.master, bg=view.app.theme["bg"])
        mark_theme(lbl, bg="bg")
        self._lbl = lbl
        self._photo_cache: Optional[Any] = None
        self._place(lbl, pady=4)
        if path:
            self.set(path)

    def set(self, path: str) -> Image:
        if not path or not os.path.exists(path):
            self._lbl.configure(text=self.alt, image="")
            return self
        try:
            # 優先嘗試 Pillow 以支援 JPG / WebP 等高階格式
            try:
                from PIL import Image as PILImg, ImageTk
                img = PILImg.open(path)
                if self.target_w or self.target_h:
                    w = self.target_w or img.width
                    h = self.target_h or img.height
                    img = img.resize((w, h))
                photo = ImageTk.PhotoImage(img)
            except ImportError:
                photo = tk.PhotoImage(file=path)

            self._photo_cache = photo
            self._lbl.configure(image=photo, text="")
        except Exception:
            self._lbl.configure(text=self.alt, image="")
        return self


class Canvas(Component):
    """高階繪圖畫布 (Canvas)；提供極簡直覺的幾何繪圖指令。"""

    def __init__(self, view: Any, name: Optional[str] = None, width: int = 320,
                 height: int = 240, bg: Optional[str] = None, **opts: Any):
        super().__init__(view, name=name, **opts)
        canvas_bg = bg or view.app.theme["field"]
        cv = tk.Canvas(view.master, width=width, height=height, bg=canvas_bg,
                       relief="solid", bd=1, highlightthickness=0)
        mark_theme(cv, bg="field")
        self.cv = cv
        self._focus_target = cv
        self._place(cv, pady=4)

    def line(self, x1: int, y1: int, x2: int, y2: int, color: str = "#2563eb", width: int = 2) -> int:
        """繪製線條。"""
        return self.cv.create_line(x1, y1, x2, y2, fill=color, width=width)

    def rect(self, x1: int, y1: int, x2: int, y2: int, fill: str = "",
             outline: str = "#2563eb", width: int = 1) -> int:
        """繪製矩形。"""
        return self.cv.create_rectangle(x1, y1, x2, y2, fill=fill, outline=outline, width=width)

    def circle(self, cx: int, cy: int, radius: int, fill: str = "#2563eb",
               outline: str = "") -> int:
        """繪製圓形。"""
        return self.cv.create_oval(cx - radius, cy - radius, cx + radius, cy + radius,
                                   fill=fill, outline=outline)

    def text(self, x: int, y: int, text: str, color: Optional[str] = None, size: int = 10) -> int:
        """繪製文字。"""
        c = color or self.app.theme["fg"]
        return self.cv.create_text(x, y, text=text, fill=c, font=font_of(size))

    def clear(self) -> Canvas:
        """清空畫布上所有繪圖圖形。"""
        self.cv.delete("all")
        return self

    draw_rect = rect
    draw_circle = circle
    draw_line = line
    draw_text = text
