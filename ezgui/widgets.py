# -*- coding: utf-8 -*-
"""
ezGUI 3.0 基本元件與表單模組 (ezgui/widgets.py)

=============================================================================
【本模組的核心設計哲學與思路】
=============================================================================
1. 【覆蓋式提示標籤 (Overlay Placeholder)】：
   tkinter 本身不支援 Entry 的 placeholder。傳統做法是直接把提示文字寫入
   StringVar，但這會引發三大世紀大坑：
     (a) 密碼模式下提示文字會全部變成星號（******）；
     (b) 使用者沒輸入時 `get()` 會錯誤取得提示文字；
     (c) 需反覆在 FocusIn / FocusOut 清除與填回文字，極易誤發事件。
   本模組採用獨立的覆蓋式 Label，浮於 Entry 頂部：沒字且失去焦點時顯現、
   一旦聚焦或打字立即隱藏。var 內永遠保存真實資料，即便 password=True 也能正常顯示提示！

2. 【真正的可互動滑桿 (Slider/Scale)】：
   舊版將 slider 誤指向唯讀的 Progressbar，導致滑桿無法用滑鼠拖曳。
   本模組實作了完整的 Slider（基於 ttk.Scale），支援滑鼠拖動、鍵盤方向鍵微調、
   自訂步進 (step)，並提供即時數值浮動顯示 Label。

3. 【按鈕載入狀態 (set_loading)】：
   在執行非同步工作時，前端最常見的需求是「將按鈕鎖定並顯示處理中」。
   本模組讓 Button 內建 `set_loading(True, "處理中...")`，
   與 `app.run_task()` 完美配合，大幅減少樣板代碼。
"""

from __future__ import annotations

import os
import sys
import tkinter as tk
from tkinter import ttk, filedialog, colorchooser
import webbrowser
from typing import Any, Callable, Dict, List, Optional, Tuple, Union

from .core import (
    Component, ComponentMixin, font_of, mark_theme,
    safe_configure, style_widget, call_handler, readable_fg, create_button,
)

__all__ = [
    "Heading", "Paragraph", "Label", "Code", "Link", "Separator", "Spacer",
    "Badge", "Banner", "Entry", "Textarea", "Number", "Slider", "Progress",
    "Spinner", "Checkbox", "Switch", "Radio", "Select", "MultiSelect",
    "CheckBoxGroup", "Button", "FilePicker", "ColorPicker", "Rating", "Search",
]


# ===========================================================================
# 1. 顯示類元件 (文字、標題、標籤)
# ===========================================================================

class Heading(Component):
    """標題元件 <h1>~<h6>；level (1~6) 自動對應合理的字級大小與粗體色彩。"""

    _SIZES = {1: 24, 2: 20, 3: 16, 4: 14, 5: 12, 6: 11}

    def __init__(self, view: Any, text: str = "", level: int = 1,
                 style: Optional[Dict[str, Any]] = None, **opts: Any):
        super().__init__(view, style=style, **opts)
        self.level = max(1, min(6, int(level)))
        size = self._SIZES.get(self.level, 16)

        lbl = tk.Label(view.master, text=str(text), anchor="w")
        style_widget(lbl, self.style, view.app.theme, kind="heading", size=size, bold=True)
        self._place(lbl, fill="x", pady=(8, 4))
        self._value = str(text)

    def get(self) -> str:
        return self.widget.cget("text") if self.widget else str(self._value)

    def _set_raw(self, value: Any) -> None:
        self._value = str(value)
        if self.widget:
            self.widget.configure(text=self._value)


class Paragraph(Component):
    """段落文字元件 <p>；預設支援自動換行 (wraplength) 與靠左對齊。"""

    def __init__(self, view: Any, text: str = "",
                 wraplength: int = 560, style: Optional[Dict[str, Any]] = None, **opts: Any):
        super().__init__(view, style=style, **opts)
        lbl = tk.Label(view.master, text=str(text), wraplength=wraplength,
                       justify="left", anchor="w")
        style_widget(lbl, self.style, view.app.theme, kind="default", size=10)
        self._place(lbl, fill="x", pady=2)
        self._value = str(text)

    def get(self) -> str:
        return self.widget.cget("text") if self.widget else str(self._value)

    def _set_raw(self, value: Any) -> None:
        self._value = str(value)
        if self.widget:
            self.widget.configure(text=self._value)


class Label(Paragraph):
    """單行純文字標籤。"""
    pass


class Code(Component):
    """等寬程式碼文字區塊 <pre><code>；唯讀且具備邊框底色。"""

    def __init__(self, view: Any, text: str = "", height: int = 4,
                 style: Optional[Dict[str, Any]] = None, **opts: Any):
        super().__init__(view, style=style, **opts)
        theme = view.app.theme
        border = tk.Frame(view.master, bg=theme["border"], padx=1, pady=1)
        mark_theme(border, bg="border")

        txt = tk.Text(border, height=height, wrap="none", relief="flat", bd=0,
                      highlightthickness=0, padx=6, pady=4)
        txt.configure(font=font_of(9, family="Consolas"),
                      bg=theme["field"], fg=theme["fg"],
                      insertbackground=theme["fg"])
        mark_theme(txt, bg="field", fg="fg", insertbackground="fg")
        txt.insert("1.0", str(text))
        txt.configure(state="disabled")
        txt.pack(fill="both", expand=True)

        self._place(border, fill="x", pady=4)
        self._text_widget = txt
        self._value = str(text)

    def get(self) -> str:
        return self._value

    def _set_raw(self, value: Any) -> None:
        self._value = str(value)
        self._text_widget.configure(state="normal")
        self._text_widget.delete("1.0", "end")
        self._text_widget.insert("1.0", self._value)
        self._text_widget.configure(state="disabled")


class Link(Component):
    """超連結 / 文字點擊按鈕 <a>；滑鼠懸停呈現手勢游標。"""

    def __init__(self, view: Any, text: Optional[str] = None, url: Optional[str] = None,
                 onclick: Optional[Callable[..., Any]] = None, **opts: Any):
        super().__init__(view, **opts)
        self.url = url
        display = str(text if text is not None else (url or ""))
        lbl = tk.Label(view.master, text=display, cursor="hand2")
        style_widget(lbl, self.style, view.app.theme, kind="link", size=10, underline=True)
        lbl.bind("<Button-1>", self._on_clicked)
        self._place(lbl, anchor="w", pady=2)
        self._value = display
        if onclick:
            self.on_click(onclick)

    def _on_clicked(self, event: Any = None) -> None:
        self._emit("click")
        if self.url:
            webbrowser.open(self.url)


class Separator(Component):
    """水平分隔細線 <hr>。"""

    def __init__(self, view: Any, **opts: Any):
        super().__init__(view, **opts)
        sep = tk.Frame(view.master, height=1, bg=view.app.theme["border"])
        mark_theme(sep, bg="border")
        self._place(sep, fill="x", pady=opts.get("pady", 8))


class Spacer(Component):
    """垂直空白間隔 <br>。"""

    def __init__(self, view: Any, height: int = 8, **opts: Any):
        super().__init__(view, **opts)
        sp = tk.Frame(view.master, height=max(1, int(height)), width=1, bg=view.app.theme["bg"])
        mark_theme(sp, bg="bg")
        self._place(sp, pady=0)


class Badge(Component):
    """彩色小膠囊標籤 (Badge)，支援 primary, success, warning, danger。"""

    def __init__(self, view: Any, text: str = "", kind: str = "primary", **opts: Any):
        super().__init__(view, **opts)
        lbl = tk.Label(view.master, text=f" {text} ", padx=6, pady=2)
        style_widget(lbl, self.style, view.app.theme, kind=kind, size=9, bold=True)
        self._place(lbl, anchor="w", pady=2)
        self._value = str(text)


class Banner(Component):
    """提示橫幅資訊框 (Banner)；支援關閉按鈕。"""

    _ICONS = {"info": "ℹ", "success": "✓", "warning": "⚠", "danger": "✕"}

    def __init__(self, view: Any, text: str = "", kind: str = "info",
                 closable: bool = True, **opts: Any):
        super().__init__(view, **opts)
        self.kind = kind
        theme_key = kind if kind in view.app.theme else "primary"
        fg_key = f"{theme_key}_fg"
        bg_color = view.app.theme[theme_key]
        fg_color = view.app.theme.get(fg_key, readable_fg(bg_color))

        frame = tk.Frame(view.master, bg=bg_color, padx=10, pady=8)
        mark_theme(frame, bg=theme_key)

        icon = self._ICONS.get(kind, "ℹ")
        lbl = tk.Label(frame, text=f"{icon}  {text}", bg=bg_color, fg=fg_color,
                       font=font_of(10), anchor="w", justify="left")
        mark_theme(lbl, bg=theme_key, fg=fg_key)
        lbl.pack(side="left", fill="x", expand=True)

        if closable:
            btn_close = create_button(frame, text="✕", font=font_of(10, bold=True),
                                      bg=bg_color, fg=fg_color, relief="flat", bd=0,
                                      highlightthickness=0, padx=6, pady=2,
                                      cursor="hand2", command=self.hide)
            mark_theme(btn_close, bg=theme_key, fg=fg_key)
            btn_close.pack(side="right", padx=(8, 0))

        self._place(frame, fill="x", pady=4)
        self._value = str(text)


# ===========================================================================
# 2. 表單輸入類元件
# ===========================================================================

class Entry(Component):
    """
    單行文字輸入框 <input>。
    
    【核心特性】
    - placeholder 採用覆蓋式 Label：空值時浮顯、打字時自動隱藏，絕不污染資料。
    - 支援 password=True 密碼掩碼。
    - 支援 label 前置提示文字與 required 必填標記。
    """

    def __init__(self, view: Any, name: Optional[str] = None, label: Optional[str] = None,
                 placeholder: Optional[str] = None, default: str = "",
                 password: bool = False, required: bool = False,
                 width: int = 24, style: Optional[Dict[str, Any]] = None, **opts: Any):
        super().__init__(view, name=name, style=style, **opts)
        self.label_text = label
        self.required = bool(required)
        self.placeholder_text = placeholder

        theme = view.app.theme
        frame = tk.Frame(view.master, bg=theme["bg"])
        mark_theme(frame, bg="bg")

        if label:
            req_mark = " *" if required else ""
            lbl = tk.Label(frame, text=f"{label}{req_mark}:", font=font_of(10),
                           bg=theme["bg"], fg=theme["fg"])
            mark_theme(lbl, bg="bg", fg="fg")
            lbl.pack(side="left", padx=(0, 6))

        var = tk.StringVar(value=str(default))
        entry = tk.Entry(frame, textvariable=var, width=width,
                         show="*" if password else "", relief="solid", bd=1)
        style_widget(entry, self.style, theme, kind="field", size=10)
        entry.pack(side="left", fill="x", expand=True, ipady=3)

        self._var = var
        self._entry = entry
        self._focus_target = entry

        # 覆蓋式 Placeholder 實作
        self._ph_label: Optional[tk.Label] = None
        if placeholder:
            ph = tk.Label(entry, text=placeholder, fg=theme["muted"],
                          bg=theme["field"], font=font_of(10), anchor="w")
            mark_theme(ph, fg="muted", bg="field")
            ph.bind("<Button-1>", lambda e: (entry.focus_set(), ph.place_forget()))
            entry.bind("<FocusIn>", lambda e: ph.place_forget())
            entry.bind("<FocusOut>", lambda e: ph.place(relx=0, rely=0, relwidth=1, relheight=1) if not var.get() else None)
            if not default:
                ph.place(relx=0, rely=0, relwidth=1, relheight=1)
            self._ph_label = ph

        var.trace_add("write", self._on_change_trace)
        self._place(frame, fill="x", pady=3)
        self._value = str(default)

    def _on_change_trace(self, *_: Any) -> None:
        if self._ph_label and self._var.get():
            self._ph_label.place_forget()
        self._emit("change")

    def _set_raw(self, value: Any) -> None:
        val_str = "" if value is None else str(value)
        self._var.set(val_str)
        if self._ph_label:
            if val_str:
                self._ph_label.place_forget()
            else:
                self._ph_label.place(relx=0, rely=0, relwidth=1, relheight=1)


class Textarea(Component):
    """多行文字輸入方塊 <textarea>；內建垂直捲軸。"""

    def __init__(self, view: Any, name: Optional[str] = None, label: Optional[str] = None,
                 default: str = "", height: int = 5, width: int = 40,
                 style: Optional[Dict[str, Any]] = None, **opts: Any):
        super().__init__(view, name=name, style=style, **opts)
        self.label_text = label
        theme = view.app.theme
        frame = tk.Frame(view.master, bg=theme["bg"])
        mark_theme(frame, bg="bg")

        if label:
            lbl = tk.Label(frame, text=f"{label}:", font=font_of(10),
                           bg=theme["bg"], fg=theme["fg"])
            mark_theme(lbl, bg="bg", fg="fg")
            lbl.pack(anchor="w", pady=(0, 2))

        border = tk.Frame(frame, bg=theme["border"], padx=1, pady=1)
        mark_theme(border, bg="border")
        border.pack(fill="both", expand=True)

        txt = tk.Text(border, height=height, width=width, wrap="word",
                      relief="flat", bd=0, highlightthickness=0, padx=6, pady=4)
        style_widget(txt, self.style, theme, kind="field", size=10)
        txt.configure(relief="flat", bd=0, highlightthickness=0)
        bar = ttk.Scrollbar(border, orient="vertical", command=txt.yview)
        txt.configure(yscrollcommand=bar.set)

        txt.insert("1.0", str(default))
        txt.bind("<KeyRelease>", lambda e: self._emit("change"))
        txt.bind("<FocusIn>", lambda e: border.configure(bg=self.app.theme["primary"]))
        txt.bind("<FocusOut>", lambda e: border.configure(bg=self.app.theme["border"]))
        txt.pack(side="left", fill="both", expand=True)
        bar.pack(side="right", fill="y")

        self._txt = txt
        self._border = border
        self._focus_target = txt
        self._place(frame, fill="both", expand=True, pady=3)
        self._value = str(default)

    def get(self) -> str:
        return self._txt.get("1.0", "end-1c")

    def _set_raw(self, value: Any) -> None:
        val_str = "" if value is None else str(value)
        self._txt.delete("1.0", "end")
        self._txt.insert("1.0", val_str)
        self._value = val_str


class Number(Component):
    """數字增減輸入方塊 (Spinbox)；支援整數/浮點數模式與防呆邊界檢查。"""

    def __init__(self, view: Any, name: Optional[str] = None, label: Optional[str] = None,
                 default: Union[int, float] = 0, minimum: Optional[float] = None,
                 maximum: Optional[float] = None, step: float = 1,
                 integer: bool = False, width: int = 12, **opts: Any):
        super().__init__(view, name=name, **opts)
        self.label_text = label
        self.integer = bool(integer)
        theme = view.app.theme
        frame = tk.Frame(view.master, bg=theme["bg"])
        mark_theme(frame, bg="bg")

        if label:
            lbl = tk.Label(frame, text=f"{label}:", font=font_of(10),
                           bg=theme["bg"], fg=theme["fg"])
            mark_theme(lbl, bg="bg", fg="fg")
            lbl.pack(side="left", padx=(0, 6))

        spin_opts: Dict[str, Any] = {"increment": step}
        if minimum is not None: spin_opts["from_"] = minimum
        if maximum is not None: spin_opts["to"] = maximum

        var = tk.StringVar(value=str(default))
        spin = tk.Spinbox(frame, textvariable=var, width=width, relief="solid", bd=1, **spin_opts)
        style_widget(spin, self.style, theme, kind="field", size=10)
        spin.pack(side="left", ipady=2)

        self._var = var
        self._spin = spin
        self._focus_target = spin
        var.trace_add("write", lambda *_: self._emit("change"))
        self._place(frame, fill="x", pady=3)
        self._value = default

    def get(self) -> Union[int, float]:
        try:
            val = float(self._var.get())
            return int(val) if self.integer else val
        except (ValueError, TypeError):
            return 0 if self.integer else 0.0

    def _set_raw(self, value: Any) -> None:
        self._var.set(str(value))


class Slider(Component):
    """
    【重點元件】：真實滑桿元件 (包裝 ttk.Scale)！
    
    支援滑鼠拖曳、鍵盤左右鍵微調、即時數值變更通知、自選數值浮動顯示 Label。
    """

    def __init__(self, view: Any, name: Optional[str] = None, label: Optional[str] = None,
                 default: float = 0, minimum: float = 0, maximum: float = 100,
                 step: Optional[float] = 1, show_value: bool = True,
                 length: int = 180, **opts: Any):
        super().__init__(view, name=name, **opts)
        self.label_text = label
        self.minimum = float(minimum)
        self.maximum = float(maximum)
        self.step = float(step) if step else None
        self.show_value = bool(show_value)

        theme = view.app.theme
        frame = tk.Frame(view.master, bg=theme["bg"])
        mark_theme(frame, bg="bg")

        if label:
            lbl = tk.Label(frame, text=f"{label}:", font=font_of(10),
                           bg=theme["bg"], fg=theme["fg"])
            mark_theme(lbl, bg="bg", fg="fg")
            lbl.pack(side="left", padx=(0, 6))

        var = tk.DoubleVar(value=float(default))
        scale = ttk.Scale(frame, from_=self.minimum, to=self.maximum,
                          orient="horizontal", variable=var, length=length,
                          command=self._on_scale_moved)
        scale.pack(side="left", fill="x", expand=True, padx=(0, 8))

        self.val_label: Optional[tk.Label] = None
        if self.show_value:
            v_lbl = tk.Label(frame, text=str(self._format_val(default)),
                             font=font_of(9, bold=True), bg=theme["bg"],
                             fg=theme["primary"], width=6, anchor="w")
            mark_theme(v_lbl, bg="bg", fg="primary")
            v_lbl.pack(side="left")
            self.val_label = v_lbl

        self._var = var
        self._scale = scale
        self._focus_target = scale
        self._place(frame, fill="x", pady=3)
        self._value = float(default)

    def _format_val(self, val: float) -> str:
        if self.step and self.step.is_integer():
            return str(int(round(val)))
        return f"{val:.1f}"

    def _on_scale_moved(self, val_str: str) -> None:
        try:
            raw = float(val_str)
        except ValueError:
            return
        if self.step:
            raw = round((raw - self.minimum) / self.step) * self.step + self.minimum
            self._var.set(raw)
        if self.val_label:
            self.val_label.configure(text=self._format_val(raw))
        self._emit("change")

    def get(self) -> float:
        val = float(self._var.get())
        if self.step and self.step.is_integer():
            return int(round(val))
        return val

    def _set_raw(self, value: Any) -> None:
        try:
            val = float(value)
        except (ValueError, TypeError):
            val = self.minimum
        self._var.set(val)
        if self.val_label:
            self.val_label.configure(text=self._format_val(val))


class Progress(Component):
    """確定性進度條 (ttk.Progressbar)；純展示狀態元件。"""

    def __init__(self, view: Any, name: Optional[str] = None, value: float = 0,
                 maximum: float = 100, label: Optional[str] = None,
                 length: int = 200, **opts: Any):
        super().__init__(view, name=name, **opts)
        self.label_text = label
        theme = view.app.theme
        frame = tk.Frame(view.master, bg=theme["bg"])
        mark_theme(frame, bg="bg")

        if label:
            lbl = tk.Label(frame, text=f"{label}:", font=font_of(10),
                           bg=theme["bg"], fg=theme["fg"])
            mark_theme(lbl, bg="bg", fg="fg")
            lbl.pack(side="left", padx=(0, 6))

        var = tk.DoubleVar(value=float(value))
        bar = ttk.Progressbar(frame, orient="horizontal", maximum=maximum,
                              length=length, variable=var, mode="determinate")
        bar.pack(side="left", fill="x", expand=True)

        self._var = var
        self._bar = bar
        self._place(frame, fill="x", pady=3)
        self._value = float(value)

    def get(self) -> float:
        return float(self._var.get())

    def _set_raw(self, value: Any) -> None:
        try:
            self._var.set(float(value))
        except (ValueError, TypeError):
            pass


class Spinner(Component):
    """循環忙碌指示器 (indeterminate Progressbar)。"""

    def __init__(self, view: Any, label: Optional[str] = None,
                 length: int = 160, auto_start: bool = True, **opts: Any):
        super().__init__(view, **opts)
        theme = view.app.theme
        frame = tk.Frame(view.master, bg=theme["bg"])
        mark_theme(frame, bg="bg")

        if label:
            lbl = tk.Label(frame, text=str(label), font=font_of(10),
                           bg=theme["bg"], fg=theme["muted"])
            mark_theme(lbl, bg="bg", fg="muted")
            lbl.pack(side="left", padx=(0, 6))

        bar = ttk.Progressbar(frame, orient="horizontal", length=length, mode="indeterminate")
        bar.pack(side="left")
        self._bar = bar
        self._place(frame, anchor="w", pady=3)
        if auto_start:
            self._bar.start(10)

    def start(self, interval: int = 10) -> Spinner:
        self._bar.start(interval)
        return self

    def stop(self) -> Spinner:
        self._bar.stop()
        return self


class Checkbox(Component):
    """核取方塊 <input type=checkbox>，回傳 True/False。"""

    def __init__(self, view: Any, name: Optional[str] = None, text: str = "",
                 checked: bool = False, **opts: Any):
        super().__init__(view, name=name, **opts)
        var = tk.BooleanVar(value=bool(checked))
        chk = tk.Checkbutton(view.master, text=str(text), variable=var,
                             font=font_of(10), anchor="w")
        style_widget(chk, self.style, view.app.theme)
        self._var = var
        self._focus_target = chk
        var.trace_add("write", lambda *_: self._emit("change"))
        self._place(chk, fill="x", pady=2)
        self._value = bool(checked)

    def get(self) -> bool:
        return bool(self._var.get())

    def _set_raw(self, value: Any) -> None:
        self._var.set(bool(value))


class Switch(Component):
    """現代化開關按鈕 (Switch)，點擊切換 ON/OFF，回傳 True/False。"""

    def __init__(self, view: Any, name: Optional[str] = None, text: str = "",
                 checked: bool = False, on_text: str = "開啟",
                 off_text: str = "關閉", **opts: Any):
        super().__init__(view, name=name, **opts)
        self._prefix = str(text)
        self._on_text = on_text
        self._off_text = off_text
        self._state_val = bool(checked)

        theme = view.app.theme
        btn = create_button(
            view.master, font=font_of(9, bold=True),
            bg=theme["card"], relief="flat" if sys.platform == "darwin" else "groove",
            bd=0 if sys.platform == "darwin" else 1,
            highlightthickness=1 if sys.platform == "darwin" else 0,
            highlightbackground=theme["border"],
            command=self.toggle, padx=8, pady=3,
        )
        mark_theme(btn, bg="card", highlightbackground="border")
        self._btn = btn
        self._focus_target = btn
        self._update_display()
        self._place(btn, anchor="w", pady=2)
        self._value = bool(checked)

    def _update_display(self) -> None:
        icon = "● " if self._state_val else "○ "
        state_txt = self._on_text if self._state_val else self._off_text
        full_text = f"{icon}{self._prefix} {state_txt}".strip()
        theme = self.app.theme
        fg_key = "link" if self._state_val else "muted"
        mark_theme(self._btn, fg=fg_key)
        self._btn.configure(text=full_text, fg=theme[fg_key], bg=theme["card"])

    def toggle(self) -> Switch:
        self._state_val = not self._state_val
        self._update_display()
        self._emit("change", self._state_val)
        return self

    def get(self) -> bool:
        return self._state_val

    def _set_raw(self, value: Any) -> None:
        self._state_val = bool(value)
        self._update_display()


class Radio(Component):
    """單選按鈕群組 <input type=radio>。"""

    def __init__(self, view: Any, name: Optional[str] = None, choices: Any = (),
                 default: Optional[str] = None, label: Optional[str] = None,
                 vertical: bool = True, **opts: Any):
        super().__init__(view, name=name, **opts)
        self.choices = [str(c) for c in choices]
        init_val = str(default) if default is not None else (self.choices[0] if self.choices else "")

        theme = view.app.theme
        frame = tk.Frame(view.master, bg=theme["bg"])
        mark_theme(frame, bg="bg")

        if label:
            lbl = tk.Label(frame, text=f"{label}:", font=font_of(10),
                           bg=theme["bg"], fg=theme["fg"])
            mark_theme(lbl, bg="bg", fg="fg")
            lbl.pack(anchor="w", pady=(0, 2))

        var = tk.StringVar(value=init_val)
        pack_side = "top" if vertical else "left"
        for c in self.choices:
            rb = tk.Radiobutton(frame, text=c, value=c, variable=var,
                                font=font_of(10), anchor="w")
            style_widget(rb, self.style, theme)
            rb.pack(side=pack_side, anchor="w", padx=(0, 10) if not vertical else 0, pady=1)

        self._var = var
        var.trace_add("write", lambda *_: self._emit("change"))
        self._place(frame, fill="x", pady=2)
        self._value = init_val

    def get(self) -> str:
        return self._var.get()

    def _set_raw(self, value: Any) -> None:
        self._var.set(str(value))


class Select(Component):
    """下拉式單選清單 <select> (ttk.Combobox)。"""

    def __init__(self, view: Any, name: Optional[str] = None, choices: Any = (),
                 default: Optional[str] = None, label: Optional[str] = None,
                 width: int = 18, **opts: Any):
        super().__init__(view, name=name, **opts)
        self.choices = [str(c) for c in choices]
        init_val = str(default) if default is not None else (self.choices[0] if self.choices else "")

        theme = view.app.theme
        frame = tk.Frame(view.master, bg=theme["bg"])
        mark_theme(frame, bg="bg")

        if label:
            lbl = tk.Label(frame, text=f"{label}:", font=font_of(10),
                           bg=theme["bg"], fg=theme["fg"])
            mark_theme(lbl, bg="bg", fg="fg")
            lbl.pack(side="left", padx=(0, 6))

        var = tk.StringVar(value=init_val)
        combo = ttk.Combobox(frame, textvariable=var, values=self.choices,
                             state="readonly", width=width)
        combo.pack(side="left")

        self._var = var
        self._combo = combo
        self._focus_target = combo
        combo.bind("<<ComboboxSelected>>", lambda e: self._emit("change"))
        self._place(frame, fill="x", pady=3)
        self._value = init_val

    def set_choices(self, choices: Any) -> Select:
        """動態更新下拉選單的所有選項。"""
        self.choices = [str(c) for c in choices]
        self._combo.configure(values=self.choices)
        if self.choices and self.get() not in self.choices:
            self.set(self.choices[0])
        return self

    def get(self) -> str:
        return self._var.get()

    def _set_raw(self, value: Any) -> None:
        self._var.set(str(value))


class MultiSelect(Component):
    """多選清單框 <select multiple>，回傳選中項目的 tuple。"""

    def __init__(self, view: Any, name: Optional[str] = None, choices: Any = (),
                 default: Any = (), label: Optional[str] = None,
                 height: int = 5, width: int = 24, **opts: Any):
        super().__init__(view, name=name, **opts)
        self.choices = [str(c) for c in choices]
        theme = view.app.theme
        frame = tk.Frame(view.master, bg=theme["bg"])
        mark_theme(frame, bg="bg")

        if label:
            lbl = tk.Label(frame, text=f"{label}:", font=font_of(10),
                           bg=theme["bg"], fg=theme["fg"])
            mark_theme(lbl, bg="bg", fg="fg")
            lbl.pack(anchor="w", pady=(0, 2))

        lb = tk.Listbox(frame, selectmode="multiple", height=height, width=width,
                        relief="solid", bd=1, exportselection=False)
        style_widget(lb, self.style, theme, kind="field", size=10)
        bar = ttk.Scrollbar(frame, orient="vertical", command=lb.yview)
        lb.configure(yscrollcommand=bar.set)

        for c in self.choices:
            lb.insert("end", c)

        defaults = {str(d) for d in (default or ())}
        for i, c in enumerate(self.choices):
            if c in defaults:
                lb.selection_set(i)

        lb.bind("<<ListboxSelect>>", lambda e: self._emit("change"))
        lb.pack(side="left", fill="both", expand=True)
        bar.pack(side="right", fill="y")

        self._lb = lb
        self._focus_target = lb
        self._place(frame, fill="both", expand=True, pady=3)
        self._value = self.get()

    def get(self) -> Tuple[str, ...]:
        return tuple(self._lb.get(i) for i in self._lb.curselection())

    def _set_raw(self, value: Any) -> None:
        selected = {str(v) for v in (value or ())}
        self._lb.selection_clear(0, "end")
        for i, c in enumerate(self.choices):
            if c in selected:
                self._lb.selection_set(i)


class CheckBoxGroup(Component):
    """一組多選 Checkbox 方塊群組；回傳勾選項目的 tuple。"""

    def __init__(self, view: Any, name: Optional[str] = None, choices: Any = (),
                 default: Any = (), label: Optional[str] = None,
                 vertical: bool = True, **opts: Any):
        super().__init__(view, name=name, **opts)
        self.choices = [str(c) for c in choices]
        selected_set = {str(d) for d in (default or ())}

        theme = view.app.theme
        frame = tk.Frame(view.master, bg=theme["bg"])
        mark_theme(frame, bg="bg")

        if label:
            lbl = tk.Label(frame, text=f"{label}:", font=font_of(10),
                           bg=theme["bg"], fg=theme["fg"])
            mark_theme(lbl, bg="bg", fg="fg")
            lbl.pack(anchor="w", pady=(0, 2))

        self._vars: Dict[str, tk.BooleanVar] = {}
        pack_side = "top" if vertical else "left"
        for c in self.choices:
            var = tk.BooleanVar(value=c in selected_set)
            chk = tk.Checkbutton(frame, text=c, variable=var, font=font_of(10), anchor="w")
            style_widget(chk, self.style, theme)
            chk.pack(side=pack_side, anchor="w", padx=(0, 8) if not vertical else 0, pady=1)
            var.trace_add("write", lambda *_: self._emit("change"))
            self._vars[c] = var

        self._place(frame, fill="x", pady=2)
        self._value = self.get()

    def get(self) -> Tuple[str, ...]:
        return tuple(c for c, var in self._vars.items() if var.get())

    def _set_raw(self, value: Any) -> None:
        selected = {str(v) for v in (value or ())}
        with self._silent():
            for c, var in self._vars.items():
                var.set(c in selected)


class Button(Component):
    """
    【重點元件】：按鈕元件 <button>。
    
    支援點擊回呼 (onclick)，並內建 `set_loading(True/False)` 一鍵載入狀態控制，
    在執行耗時非同步任務時提供即時 UI 回饋。
    """

    def __init__(self, view: Any, text: str = "確定",
                 onclick: Optional[Callable[..., Any]] = None,
                 kind: str = "primary", style: Optional[Dict[str, Any]] = None, **opts: Any):
        super().__init__(view, style=style, **opts)
        self._orig_text = str(text)
        theme = view.app.theme
        is_mac = sys.platform == "darwin"
        is_ghost = (kind == "ghost")
        semantic_kind = "primary" if kind == "info" else kind
        is_solid_kind = semantic_kind in ("primary", "success", "warning", "danger")

        btn_opts: Dict[str, Any] = {
            "text": self._orig_text,
            "cursor": "hand2",
            "padx": 12,
            "pady": 5 if is_mac else 4,
            "command": self._on_clicked,
        }
        if is_ghost:
            btn_opts.update(relief="flat", bd=0, highlightthickness=0)
        elif is_mac:
            border_color = theme[semantic_kind] if is_solid_kind else theme["border"]
            btn_opts.update(
                relief="flat", bd=0, highlightthickness=1,
                highlightbackground=border_color,
            )
        else:
            btn_opts.update(relief="solid", bd=1)

        btn = create_button(view.master, **btn_opts)
        style_widget(btn, self.style, theme, kind=kind, size=10, bold=True)
        if is_mac and not is_ghost:
            mark_theme(btn, highlightbackground=semantic_kind if is_solid_kind else "border")
        self._btn = btn
        self._focus_target = btn
        self._place(btn, pady=4)
        if onclick:
            self.on_click(onclick)

    def _on_clicked(self) -> None:
        self._emit("click")

    def set_loading(self, loading: bool = True, text: str = "處理中...") -> Button:
        """
        【思路】：一鍵切換按鈕的載入狀態。
        loading=True 時禁用按鈕並切換提示文字；loading=False 時還原正常文字與啟用。
        """
        if loading:
            self.disable()
            self._btn.configure(text=text)
        else:
            self.enable()
            self._btn.configure(text=self._orig_text)
        return self


class FilePicker(Component):
    """檔案或資料夾選取器元件；點擊呼叫系統原生選取視窗，並即時更新路徑標籤。"""

    def __init__(self, view: Any, name: Optional[str] = None, mode: str = "open",
                 default: str = "", label: Optional[str] = None, **opts: Any):
        super().__init__(view, name=name, **opts)
        self.mode = mode
        theme = view.app.theme
        frame = tk.Frame(view.master, bg=theme["bg"])
        mark_theme(frame, bg="bg")

        if label:
            lbl = tk.Label(frame, text=f"{label}:", font=font_of(10),
                           bg=theme["bg"], fg=theme["fg"])
            mark_theme(lbl, bg="bg", fg="fg")
            lbl.pack(side="left", padx=(0, 6))

        btn_txt = "選擇資料夾" if mode == "folder" else ("儲存檔案" if mode == "save" else "選擇檔案")
        btn = create_button(
            frame, text=btn_txt, font=font_of(9), padx=10, pady=3,
            bg=theme["card"], fg=theme["fg"],
            relief="flat" if sys.platform == "darwin" else "solid",
            bd=0 if sys.platform == "darwin" else 1,
            highlightthickness=1 if sys.platform == "darwin" else 0,
            highlightbackground=theme["border"],
            command=self._pick_file,
        )
        mark_theme(btn, bg="card", fg="fg", highlightbackground="border")
        btn.pack(side="left", padx=(0, 6))

        lbl_path = tk.Label(frame, text=str(default) or "（未選擇）", font=font_of(9),
                            fg=theme["muted"], bg=theme["bg"], anchor="w")
        mark_theme(lbl_path, bg="bg", fg="muted")
        lbl_path.pack(side="left", fill="x", expand=True)

        self._lbl_path = lbl_path
        self._value = str(default)
        self._place(frame, fill="x", pady=3)

    def _pick_file(self) -> None:
        if self.mode == "folder":
            p = filedialog.askdirectory(parent=self.view.frame)
        elif self.mode == "save":
            p = filedialog.asksaveasfilename(parent=self.view.frame)
        else:
            p = filedialog.askopenfilename(parent=self.view.frame)
        if p:
            self.set(p)

    def _set_raw(self, value: Any) -> None:
        self._value = str(value or "")
        self._lbl_path.configure(text=self._value or "（未選擇）")


class ColorPicker(Component):
    """色彩選取器元件；點選開啟色彩盤，回傳 #RRGGBB 色碼。"""

    def __init__(self, view: Any, name: Optional[str] = None, default: str = "#2563eb",
                 label: Optional[str] = None, **opts: Any):
        super().__init__(view, name=name, **opts)
        theme = view.app.theme
        frame = tk.Frame(view.master, bg=theme["bg"])
        mark_theme(frame, bg="bg")

        if label:
            lbl = tk.Label(frame, text=f"{label}:", font=font_of(10),
                           bg=theme["bg"], fg=theme["fg"])
            mark_theme(lbl, bg="bg", fg="fg")
            lbl.pack(side="left", padx=(0, 6))

        btn = create_button(
            frame, text=f"■ {default}", font=font_of(10, bold=True),
            bg=default, fg=readable_fg(default), padx=10, pady=3,
            relief="flat" if sys.platform == "darwin" else "solid",
            bd=0 if sys.platform == "darwin" else 1,
            highlightthickness=1 if sys.platform == "darwin" else 0,
            highlightbackground=theme["border"],
            command=self._pick_color,
        )
        mark_theme(btn, highlightbackground="border")
        btn.pack(side="left")
        self._btn = btn
        self._value = default
        self._place(frame, fill="x", pady=3)

    def _pick_color(self) -> None:
        res = colorchooser.askcolor(color=self._value, parent=self.view.frame)
        if res and res[1]:
            self.set(res[1])

    def _set_raw(self, value: Any) -> None:
        self._value = str(value)
        self._btn.configure(text=f"■ {self._value}", bg=self._value, fg=readable_fg(self._value))


class Rating(Component):
    """星等評分元件 (★ / ☆)；點擊星星給分，再次點擊相同星星則歸零。"""

    def __init__(self, view: Any, name: Optional[str] = None, value: int = 0,
                 maximum: int = 5, label: Optional[str] = None, **opts: Any):
        super().__init__(view, name=name, **opts)
        self.maximum = max(1, int(maximum))
        self._cur_val = max(0, min(self.maximum, int(value)))

        theme = view.app.theme
        frame = tk.Frame(view.master, bg=theme["bg"])
        mark_theme(frame, bg="bg")

        if label:
            lbl = tk.Label(frame, text=f"{label}:", font=font_of(10),
                           bg=theme["bg"], fg=theme["fg"])
            mark_theme(lbl, bg="bg", fg="fg")
            lbl.pack(side="left", padx=(0, 6))

        self._stars: List[tk.Widget] = []
        for i in range(1, self.maximum + 1):
            btn = create_button(frame, text="☆", font=font_of(14), relief="flat", bd=0,
                                highlightthickness=0, bg=theme["bg"], padx=2, pady=0,
                                cursor="hand2", command=lambda n=i: self._set_star(n))
            mark_theme(btn, bg="bg")
            btn.pack(side="left", padx=1)
            self._stars.append(btn)

        self._update_stars()
        self._place(frame, anchor="w", pady=2)
        self._value = self._cur_val

    def _update_stars(self) -> None:
        for i, b in enumerate(self._stars, start=1):
            b.configure(text="★" if i <= self._cur_val else "☆",
                        fg="#f59e0b" if i <= self._cur_val else self.app.theme["muted"])

    def _set_star(self, n: int) -> None:
        self.set(0 if self._cur_val == n else n)

    def get(self) -> int:
        return self._cur_val

    def _set_raw(self, value: Any) -> None:
        self._cur_val = max(0, min(self.maximum, int(value or 0)))
        self._update_stars()


class Search(Component):
    """搜尋列元件：單行輸入框 + 搜尋按鈕，按下 Enter 或按鈕觸發搜尋回呼。"""

    def __init__(self, view: Any, name: Optional[str] = None, placeholder: str = "搜尋...",
                 on_search: Optional[Callable[..., Any]] = None, **opts: Any):
        super().__init__(view, name=name, **opts)
        theme = view.app.theme
        frame = tk.Frame(view.master, bg=theme["bg"])
        mark_theme(frame, bg="bg")

        var = tk.StringVar()
        entry = tk.Entry(frame, textvariable=var, font=font_of(10), relief="solid", bd=1)
        style_widget(entry, None, theme, kind="field", size=10)
        entry.pack(side="left", fill="x", expand=True, ipady=3, padx=(0, 6))
        entry.bind("<Return>", lambda e: self._do_search())

        btn = create_button(
            frame, text="搜尋", font=font_of(9, bold=True), padx=10, pady=4,
            relief="flat" if sys.platform == "darwin" else "solid",
            bd=0 if sys.platform == "darwin" else 1,
            highlightthickness=1 if sys.platform == "darwin" else 0,
            highlightbackground=theme["primary"],
            command=self._do_search,
        )
        style_widget(btn, None, theme, kind="primary", size=9, bold=True)
        if sys.platform == "darwin":
            mark_theme(btn, highlightbackground="primary")
        btn.pack(side="left")

        self._var = var
        self._place(frame, fill="x", pady=3)
        self._value = ""
        if on_search:
            self.on_change(on_search)

    def _do_search(self) -> None:
        self._emit("change", self._var.get())

    def get(self) -> str:
        return self._var.get()

    def _set_raw(self, value: Any) -> None:
        self._var.set(str(value or ""))
