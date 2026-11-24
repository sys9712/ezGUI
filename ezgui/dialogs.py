# -*- coding: utf-8 -*-
"""
ezGUI 3.0 對話框模組 (ezgui/dialogs.py)

=============================================================================
【本模組的核心設計哲學與思路】
=============================================================================
1. 【高容錯智慧參數解析】：
   初學者常混淆彈窗的參數順序（如先傳標題還是先傳訊息），或傳入 `kind="info"`、
   `icon="warning"`、`variant="success"` 等。本模組所有函式皆具備高容錯能力，
   自動偵測並調度參數，絕不拋出 TypeError 中斷執行。

2. 【模態 (Modal) 互動三件套】：
   彈窗透過 transient、grab_set 與 wait_window 保證嚴謹的模態控制，鎖定輸入並原地阻塞，
   同步回傳使用者的選擇或輸入結果。

3. 【非模態漸隱通知 (Toast)】：
   支援 `info`, `success`, `warning`, `danger` 四種風格，右下角平滑呈現並定時自動銷毀。
"""

from __future__ import annotations

import sys
import tkinter as tk
from tkinter import filedialog
from typing import Any, Callable, Dict, List, Optional, Tuple, Union

from .core import create_button, font_of, get_theme, mark_theme, readable_fg

__all__ = [
    "alert", "confirm", "prompt", "choice", "toast",
    "open_file", "save_as", "form_dialog",
]


def _center_window(win: tk.Toplevel, parent: Optional[tk.Widget] = None) -> None:
    """將對話框視窗置中於父視窗；若無父視窗則置中於螢幕正中央。"""
    win.update_idletasks()
    w, h = win.winfo_width(), win.winfo_height()
    if parent and parent.winfo_exists() and hasattr(parent, "winfo_rootx") and parent.state() != "withdrawn":
        px, py = parent.winfo_rootx(), parent.winfo_rooty()
        pw, ph = parent.winfo_width(), parent.winfo_height()
        x = max(0, px + (pw - w) // 2)
        y = max(0, py + (ph - h) // 2)
    else:
        sw, sh = win.winfo_screenwidth(), win.winfo_screenheight()
        x = max(0, (sw - w) // 2), max(0, (sh - h) // 2)
    win.geometry(f"+{x}+{y}")


def _create_modal(title: str, theme: Dict[str, str], parent: Optional[tk.Widget] = None) -> tk.Toplevel:
    """建立標準模態 Toplevel 視窗，鎖定輸入並套用主題背景。"""
    win = tk.Toplevel(parent)
    win.title(str(title))
    win.configure(bg=theme["bg"])
    win.resizable(False, False)
    if parent:
        win.transient(parent)
    win.grab_set()
    return win


def _dialog_button(parent: tk.Widget, text: str, theme: Dict[str, str],
                   command: Callable[[], Any], primary: bool = True,
                   padx: int = 14, pady: int = 4) -> tk.Widget:
    """建立對話框按鈕，確保在 macOS 與深淺主題下皆有高對比底色與文字。"""
    is_mac = sys.platform == "darwin"
    if primary:
        bg = theme["primary"]
        fg = theme.get("primary_fg", readable_fg(bg))
        border = bg
        fnt = font_of(10, bold=True)
    else:
        bg = theme["card"]
        fg = theme["fg"]
        border = theme.get("border", "#cbd5e1")
        fnt = font_of(10)

    return create_button(
        parent, text=str(text), font=fnt, bg=bg, fg=fg,
        padx=padx, pady=pady + (1 if is_mac else 0),
        relief="flat" if is_mac else "solid",
        bd=0 if is_mac else 1,
        highlightthickness=1 if is_mac else 0,
        highlightbackground=border,
        command=command,
    )


def alert(*args: Any, **kwargs: Any) -> None:
    """
    提示訊息彈窗。
    相容呼叫：
      - alert("訊息內容")
      - alert("標題", "訊息內容")
      - alert(title="標題", message="內容", kind="info", icon="info")
    """
    title = kwargs.get("title")
    msg = kwargs.get("msg", kwargs.get("message", ""))
    parent = kwargs.get("parent")
    theme = kwargs.get("theme") or get_theme("auto")
    ok_button = kwargs.get("ok_button", "確定")

    if len(args) == 1:
        if not msg:
            msg = args[0]
        else:
            title = args[0]
    elif len(args) >= 2:
        title, msg = args[0], args[1]

    if not title:
        title = "提示"

    win = _create_modal(title, theme, parent)

    lbl = tk.Label(win, text=str(msg), bg=theme["bg"], fg=theme["fg"], font=font_of(10),
                   wraplength=420, justify="left")
    lbl.pack(padx=28, pady=(22, 16))

    btn = _dialog_button(win, str(ok_button), theme, command=win.destroy,
                         primary=True, padx=16, pady=4)
    btn.pack(padx=28, pady=(0, 18))
    btn.focus_set()

    win.bind("<Return>", lambda e: win.destroy())
    win.bind("<Escape>", lambda e: win.destroy())
    _center_window(win, parent)
    win.wait_window()


def confirm(*args: Any, **kwargs: Any) -> bool:
    """
    二選一確認對話框。
    點選確定（或按 Enter）回傳 True；點選取消（或按 Escape）回傳 False。
    """
    title = kwargs.get("title")
    msg = kwargs.get("msg", kwargs.get("message", ""))
    parent = kwargs.get("parent")
    theme = kwargs.get("theme") or get_theme("auto")
    yes_text = kwargs.get("yes_text", "確定")
    no_text = kwargs.get("no_text", "取消")

    if len(args) == 1:
        if not msg:
            msg = args[0]
        else:
            title = args[0]
    elif len(args) >= 2:
        title, msg = args[0], args[1]

    if not title:
        title = "確認"

    win = _create_modal(title, theme, parent)
    result = [False]

    lbl = tk.Label(win, text=str(msg), bg=theme["bg"], fg=theme["fg"], font=font_of(10),
                   wraplength=420, justify="left")
    lbl.pack(padx=28, pady=(22, 16))

    btn_row = tk.Frame(win, bg=theme["bg"])
    btn_row.pack(padx=28, pady=(0, 18))

    def _choose(val: bool) -> None:
        result[0] = val
        win.destroy()

    btn_yes = _dialog_button(btn_row, str(yes_text), theme,
                             command=lambda: _choose(True), primary=True, padx=14, pady=4)
    btn_yes.pack(side="left", padx=6)
    btn_yes.focus_set()

    btn_no = _dialog_button(btn_row, str(no_text), theme,
                            command=lambda: _choose(False), primary=False, padx=14, pady=4)
    btn_no.pack(side="left", padx=6)

    win.bind("<Return>", lambda e: _choose(True))
    win.bind("<Escape>", lambda e: _choose(False))
    _center_window(win, parent)
    win.wait_window()
    return result[0]


def prompt(*args: Any, **kwargs: Any) -> Optional[str]:
    """
    文字輸入對話框。
    按下確定回傳輸入字串；取消或按 Escape 則回傳 None。
    """
    title = kwargs.get("title")
    msg = kwargs.get("msg", kwargs.get("message", ""))
    default = kwargs.get("default", "")
    password = kwargs.get("password", False)
    parent = kwargs.get("parent")
    theme = kwargs.get("theme") or get_theme("auto")

    if len(args) == 1:
        if not msg:
            msg = args[0]
        else:
            title = args[0]
    elif len(args) >= 2:
        title, msg = args[0], args[1]

    if not title:
        title = "輸入"

    win = _create_modal(title, theme, parent)
    result: List[Optional[str]] = [None]

    lbl = tk.Label(win, text=str(msg), bg=theme["bg"], fg=theme["fg"], font=font_of(10))
    lbl.pack(padx=24, pady=(18, 8), anchor="w")

    var = tk.StringVar(value=str(default))
    entry = tk.Entry(
        win, textvariable=var, font=font_of(10), width=32,
        show="*" if password else "", relief="flat", bd=0,
        highlightthickness=1, highlightbackground=theme["border"],
        highlightcolor=theme["primary"],
        bg=theme["field"], fg=theme["fg"], insertbackground=theme["fg"],
        selectbackground=theme["primary"],
        selectforeground=theme.get("primary_fg", "#ffffff"),
    )
    entry.pack(padx=24, pady=(0, 16), ipady=4)
    entry.focus_set()

    btn_row = tk.Frame(win, bg=theme["bg"])
    btn_row.pack(padx=24, pady=(0, 18), anchor="e")

    def _submit() -> None:
        result[0] = var.get()
        win.destroy()

    btn_ok = _dialog_button(btn_row, "確定", theme, command=_submit,
                            primary=True, padx=14, pady=3)
    btn_ok.pack(side="right", padx=(8, 0))

    btn_cancel = _dialog_button(btn_row, "取消", theme, command=win.destroy,
                                primary=False, padx=14, pady=3)
    btn_cancel.pack(side="right")

    win.bind("<Return>", lambda e: _submit())
    win.bind("<Escape>", lambda e: win.destroy())
    _center_window(win, parent)
    win.wait_window()
    return result[0]


def choice(*args: Any, **kwargs: Any) -> Optional[str]:
    """
    單選清單對話框。
    支援 choices 或 options 參數。雙擊項目或按下確定回傳選取的項目字串；取消回傳 None。
    """
    title = kwargs.get("title")
    msg = kwargs.get("msg", kwargs.get("message", ""))
    choices = kwargs.get("choices", kwargs.get("options", ()))
    default = kwargs.get("default", None)
    parent = kwargs.get("parent")
    theme = kwargs.get("theme") or get_theme("auto")

    if len(args) == 1:
        if not msg:
            msg = args[0]
        else:
            title = args[0]
    elif len(args) >= 2:
        title, msg = args[0], args[1]

    if not title:
        title = "請選擇"

    win = _create_modal(title, theme, parent)
    result: List[Optional[str]] = [None]

    lbl = tk.Label(win, text=str(msg), bg=theme["bg"], fg=theme["fg"], font=font_of(10))
    lbl.pack(padx=24, pady=(18, 8), anchor="w")

    lb = tk.Listbox(
        win, height=6, width=32, font=font_of(10), relief="flat", bd=0,
        highlightthickness=1, highlightbackground=theme["border"],
        highlightcolor=theme["primary"],
        bg=theme["field"], fg=theme["fg"],
        selectbackground=theme["primary"],
        selectforeground=theme.get("primary_fg", "#ffffff"),
    )
    choice_list = [str(c) for c in choices]
    for c in choice_list:
        lb.insert("end", c)
    if default and default in choice_list:
        lb.selection_set(choice_list.index(default))
    elif choice_list:
        lb.selection_set(0)
    lb.pack(padx=24, pady=(0, 16))

    def _submit() -> None:
        sel = lb.curselection()
        if sel:
            result[0] = choice_list[sel[0]]
        win.destroy()

    lb.bind("<Double-Button-1>", lambda e: _submit())

    btn_row = tk.Frame(win, bg=theme["bg"])
    btn_row.pack(padx=24, pady=(0, 18), anchor="e")

    btn_ok = _dialog_button(btn_row, "確定", theme, command=_submit,
                            primary=True, padx=14, pady=3)
    btn_ok.pack(side="right", padx=(8, 0))

    btn_cancel = _dialog_button(btn_row, "取消", theme, command=win.destroy,
                                primary=False, padx=14, pady=3)
    btn_cancel.pack(side="right")

    win.bind("<Return>", lambda e: _submit())
    win.bind("<Escape>", lambda e: win.destroy())
    _center_window(win, parent)
    win.wait_window()
    return result[0]


def toast(msg: str = "", *args: Any, **kwargs: Any) -> tk.Toplevel:
    """
    非模態的右下角浮動通知 (Toast)。
    支援 toast("訊息", "success") 或 toast("訊息", variant="warning", duration=2500)。
    """
    variant = kwargs.get("variant", kwargs.get("kind", "info"))
    if args and isinstance(args[0], str) and args[0] in ("info", "success", "warning", "danger", "error"):
        variant = args[0]

    title = kwargs.get("title", None)
    duration = kwargs.get("duration", 2500)
    parent = kwargs.get("parent")
    theme = kwargs.get("theme") or get_theme("auto")

    # 色彩風格映射
    var_map = {
        "success": theme.get("success", "#16a34a"),
        "warning": theme.get("warning", "#d97706"),
        "danger":  theme.get("danger", "#dc2626"),
        "error":   theme.get("danger", "#dc2626"),
        "info":    theme.get("primary", "#2563eb"),
    }
    accent_color = var_map.get(variant, theme.get("primary", "#2563eb"))

    win = tk.Toplevel(parent)
    win.overrideredirect(True)
    win.attributes("-topmost", True)
    win.configure(bg=accent_color, bd=2, relief="solid")

    card = tk.Frame(win, bg=theme["card"], padx=16, pady=10)
    card.pack(fill="both", expand=True, padx=2, pady=2)

    if title:
        tk.Label(card, text=str(title), font=font_of(10, bold=True),
                 bg=theme["card"], fg=accent_color).pack(anchor="w")
    tk.Label(card, text=str(msg), font=font_of(9),
             bg=theme["card"], fg=theme["fg"]).pack(anchor="w")

    win.update_idletasks()
    w, h = win.winfo_width(), win.winfo_height()
    sw, sh = win.winfo_screenwidth(), win.winfo_screenheight()
    win.geometry(f"+{sw - w - 24}+{sh - h - 56}")

    if duration > 0:
        win.after(duration, lambda: win.destroy() if win.winfo_exists() else None)
    return win


def open_file(title: str = "開啟檔案", multiple: bool = False,
              filetypes: Any = None, parent: Optional[tk.Widget] = None, **kw: Any) -> Union[str, Tuple[str, ...], None]:
    """呼叫作業系統原生「開啟檔案」對話框。"""
    ft = filetypes or [("所有檔案", "*.*")]
    if multiple:
        res = filedialog.askopenfilenames(title=title, filetypes=ft, parent=parent)
        return tuple(res) if res else None
    res = filedialog.askopenfilename(title=title, filetypes=ft, parent=parent)
    return res if res else None


def save_as(title: str = "另存新檔", default: str = "", default_ext: str = "",
            filetypes: Any = None, content: Optional[Union[str, bytes]] = None,
            parent: Optional[tk.Widget] = None, **kw: Any) -> Optional[str]:
    """呼叫作業系統原生「另存新檔」對話框。"""
    ft = filetypes or [("所有檔案", "*.*")]
    opts: Dict[str, Any] = {"title": title, "initialfile": default, "filetypes": ft, "parent": parent}
    if default_ext:
        opts["defaultextension"] = default_ext
    path = filedialog.asksaveasfilename(**opts)
    if path and content is not None:
        mode = "wb" if isinstance(content, bytes) else "w"
        encoding = None if isinstance(content, bytes) else "utf-8"
        with open(path, mode, encoding=encoding) as f:
            f.write(content)
    return path or None


def form_dialog(title: str = "表單輸入", schema_or_fields: Any = None,
                parent: Optional[tk.Widget] = None, theme: Optional[Dict[str, str]] = None,
                **kwargs: Any) -> Optional[Dict[str, Any]]:
    """
    動態彈出表單視窗。
    支援傳入欄位字典 schema 或清單 fields。
    """
    fields_data = schema_or_fields or kwargs.get("schema", kwargs.get("fields", ()))
    t = theme or get_theme("auto")
    win = _create_modal(title, t, parent)
    result: List[Optional[Dict[str, Any]]] = [None]
    inputs: Dict[str, tk.Entry] = {}

    form_frame = tk.Frame(win, bg=t["bg"], padx=20, pady=16)
    form_frame.pack(fill="both", expand=True)

    items: List[Tuple[str, str, Any, bool]] = []
    if isinstance(fields_data, dict):
        for name, spec in fields_data.items():
            if isinstance(spec, dict):
                lbl = spec.get("label", name)
                def_v = spec.get("default", "")
                pwd = (spec.get("type") == "password")
            else:
                lbl = str(spec)
                def_v = ""
                pwd = False
            items.append((name, lbl, def_v, pwd))
    else:
        for idx, fld in enumerate(fields_data or ()):
            if isinstance(fld, dict):
                name = fld.get("name", f"f_{idx}")
                lbl = fld.get("label", name)
                def_v = fld.get("default", "")
                pwd = bool(fld.get("password", False))
            elif isinstance(fld, (tuple, list)):
                name = str(fld[0])
                lbl = str(fld[1]) if len(fld) > 1 else name
                def_v = fld[2] if len(fld) > 2 else ""
                pwd = False
            else:
                name = lbl = str(fld)
                def_v = ""
                pwd = False
            items.append((name, lbl, def_v, pwd))

    for idx, (name, lbl_txt, def_val, pwd) in enumerate(items):
        lbl = tk.Label(form_frame, text=f"{lbl_txt}:", font=font_of(10),
                       bg=t["bg"], fg=t["fg"])
        lbl.grid(row=idx, column=0, sticky="w", pady=4, padx=(0, 8))

        var = tk.StringVar(value=str(def_val))
        ent = tk.Entry(
            form_frame, textvariable=var, font=font_of(10), width=26,
            show="*" if pwd else "", relief="flat", bd=0,
            highlightthickness=1, highlightbackground=t["border"],
            highlightcolor=t["primary"],
            bg=t["field"], fg=t["fg"], insertbackground=t["fg"],
            selectbackground=t["primary"],
            selectforeground=t.get("primary_fg", "#ffffff"),
        )
        ent.grid(row=idx, column=1, sticky="ew", pady=4, ipady=3)
        inputs[name] = ent

    btn_row = tk.Frame(win, bg=t["bg"], padx=20, pady=(0, 16))
    btn_row.pack(fill="x")

    def _submit() -> None:
        result[0] = {k: ent.get() for k, ent in inputs.items()}
        win.destroy()

    btn_ok = _dialog_button(btn_row, "送出", t, command=_submit,
                            primary=True, padx=14, pady=3)
    btn_ok.pack(side="right", padx=(8, 0))

    btn_cancel = _dialog_button(btn_row, "取消", t, command=win.destroy,
                                primary=False, padx=14, pady=3)
    btn_cancel.pack(side="right")

    win.bind("<Return>", lambda e: _submit())
    win.bind("<Escape>", lambda e: win.destroy())
    _center_window(win, parent)
    win.wait_window()
    return result[0]
