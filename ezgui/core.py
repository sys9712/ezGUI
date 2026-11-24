# -*- coding: utf-8 -*-
"""
ezGUI 3.0 Next-Gen 核心基礎模組 (ezgui/core.py)

=============================================================================
【本模組的核心設計哲學與思路】
=============================================================================
作為 ezGUI 最底層的核心，core.py 不依賴套件內的任何其他模組，負責建立全框架最關鍵的基石：

1. 【WCAG 2.1 色彩無障礙計算】：
   GUI 主題切換最常見的災難是「黑底配黑字」或「白底配白字」。
   本模組實作了國際 W3C WCAG 2.1 相對亮度演算法，精確計算文字與底色對比度（確保達 4.5:1 AA 級標準）。
   任何深淺背景都能自動挑選最佳可讀文字色彩。

2. 【雙向響應式字典 (ValuesDict)】：
   初學者常犯的錯誤是直接對 `app.values['name'] = 'Alice'` 賦值，在傳統字典下這會導致 UI 與資料脫節。
   本模組自訂字典子類別，覆寫 `__setitem__`，透過弱引用與遞迴防護（_syncing_value 旗標），
   使直接賦值也能自動更新對應元件畫面並觸發監聽事件，達成真正的「怎麼寫都對」。

3. 【統一事件契約 (Exactly-Once Change Semantics)】：
   舊版架構中不同元件事件發送次數不一（有的發 0 次，有的發 N 次）。
   本模組規範：任何公開的數值寫入（無論是程式 set() 還是使用者打字），
   均由 Component 基底類別透過 `_silent()` 上下文管理器抑制內部雜訊，保證「恰好觸發一次 change 事件」。

4. 【智慧參數回呼調度 (call_handler)】：
   Python 使用者常以 lambda 傳遞 callback，例如 `lambda: ...`、`lambda val: ...` 或 `lambda val, extra=1: ...`。
   call_handler 運用 inspect.signature 解析目標函式所需的必要位置參數數量，
   精確切片傳入參數，避免拋出常見的 TypeError。
"""

from __future__ import annotations

import contextlib
import inspect
import os
import subprocess
import sys
import weakref
import tkinter as tk
from tkinter import ttk
import tkinter.font as tkfont
from typing import Any, Callable, Dict, List, Optional, Tuple, Union

__all__ = [
    "THEMES", "get_theme", "resolve_theme", "system_theme", "readable_fg",
    "contrast_ratio", "font_of", "safe_configure", "style_widget",
    "mark_theme", "recolor_tree", "call_handler", "ValuesDict",
    "ComponentMixin", "Component", "get_current_app", "set_current_app", "get_active_view",
    "FlatButton", "create_button",
]

_CURRENT_ACTIVE_APP: Optional[Any] = None

def get_current_app() -> Optional[Any]:
    """取得當前全域活躍的 App 實例。"""
    return _CURRENT_ACTIVE_APP

def set_current_app(app: Any) -> None:
    """設定當前全域活躍的 App 實例。"""
    global _CURRENT_ACTIVE_APP
    _CURRENT_ACTIVE_APP = app

def get_active_view() -> Optional[Any]:
    """取得當前堆疊最內層的作用中 View 容器。"""
    if _CURRENT_ACTIVE_APP is not None:
        return getattr(_CURRENT_ACTIVE_APP, "active_view", _CURRENT_ACTIVE_APP)
    return None

# ===========================================================================
# 1. 主題系統與色彩計算
# ===========================================================================

# 內建預設主題配置（基於 Tailwind CSS Slate 色系調配，符合高對比度規範）
THEMES: Dict[str, Dict[str, str]] = {
    "light": {
        "bg": "#f8fafc",          # 視窗主要背景色 (Slate 50)
        "field": "#ffffff",       # 輸入框/表格/畫布底色 (純白)
        "card": "#ffffff",        # 卡片底色 (純白)
        "fg": "#0f172a",          # 主要內文文字色 (Slate 900)
        "muted": "#64748b",       # 次要/提示文字色 (Slate 500)
        "border": "#cbd5e1",      # 邊框與分隔線顏色 (Slate 300)
        "primary": "#2563eb",     # 主題強調色 (Blue 600)
        "primary_fg": "#ffffff",  # 主題色上的文字色彩
        "success": "#16a34a",     # 成功狀態色 (Green 600)
        "success_fg": "#ffffff",
        "warning": "#d97706",     # 警告狀態色 (Amber 600)
        "warning_fg": "#ffffff",
        "danger": "#dc2626",      # 危險/錯誤狀態色 (Red 600)
        "danger_fg": "#ffffff",
        "heading": "#0f172a",     # 標題色彩 (Slate 900)
        "link": "#2563eb",        # 連結文字色 (Blue 600)
        "stripe_even": "#ffffff", # 表格偶數列斑馬色 (純白)
        "stripe_odd": "#f1f5f9",  # 表格奇數列斑馬色 (Slate 100 柔和灰藍)
    },
    "dark": {
        "bg": "#0f172a",          # 視窗主要背景色 (Slate 900)
        "field": "#1e293b",       # 輸入框/表格/畫布底色 (Slate 800)
        "card": "#1e293b",        # 卡片底色 (Slate 800)
        "fg": "#f8fafc",          # 主要內文文字色 (Slate 50)
        "muted": "#94a3b8",       # 次要/提示文字色 (Slate 400)
        "border": "#334155",      # 邊框與分隔線顏色 (Slate 700)
        "primary": "#3b82f6",     # 主題強調色 (Blue 500)
        "primary_fg": "#ffffff",
        "success": "#22c55e",     # 成功狀態色 (Green 500)
        "success_fg": "#0f172a",
        "warning": "#f59e0b",     # 警告狀態色 (Amber 500)
        "warning_fg": "#0f172a",
        "danger": "#ef4444",      # 危險/錯誤狀態色 (Red 500)
        "danger_fg": "#ffffff",
        "heading": "#f8fafc",     # 標題色彩 (Slate 50)
        "link": "#60a5fa",        # 連結文字色 (Blue 400)
        "stripe_even": "#1e293b", # 表格偶數列斑馬色 (Slate 800)
        "stripe_odd": "#0f172a",  # 表格奇數列斑馬色 (Slate 900)
    },
}


def _parse_rgb(color: str) -> Optional[Tuple[int, int, int]]:
    """
    【思路】：將 '#rgb' 或 '#rrggbb' 十六進位字串解析為 (r, g, b) 整數三元組。
    若無法解析（如色名 'red' 或無效字串）則回傳 None，交由 tkinter 原生處理。
    """
    c = str(color).strip().lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    if len(c) != 6:
        return None
    try:
        return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
    except ValueError:
        return None


def _luminance(color: str) -> Optional[float]:
    """
    【思路】：依據 W3C WCAG 2.1 規範計算相對亮度 (Relative Luminance)。
    人眼對綠色最為敏感、藍色最弱，公式加權：0.2126*R + 0.7152*G + 0.0722*B。
    回傳值介於 0.0（純黑）至 1.0（純白）。
    """
    rgb = _parse_rgb(color)
    if rgb is None:
        return None

    def _channel_lum(val: float) -> float:
        v = val / 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4

    r, g, b = (_channel_lum(v) for v in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(color_a: str, color_b: str) -> Optional[float]:
    """
    【思路】：計算兩種顏色之間的色彩對比率 (Contrast Ratio)。
    公式：(L1 + 0.05) / (L2 + 0.05)，結果範圍在 1.0:1 至 21.0:1 之間。
    WCAG AA 標準要求一般內文至少達到 4.5:1。
    """
    l1, l2 = _luminance(color_a), _luminance(color_b)
    if l1 is None or l2 is None:
        return None
    return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)


def readable_fg(bg: str, dark: str = "#0f172a", light: str = "#ffffff") -> str:
    """
    【重點】：給定背景色 bg，自動計算並回傳對比最高的深色文字或淺色文字。
    保證文字在任何動態底色上都具備極佳的可讀性。
    """
    c_dark = contrast_ratio(bg, dark) or 0
    c_light = contrast_ratio(bg, light) or 0
    return dark if c_dark >= c_light else light


def mix_color(color_a: str, color_b: str, weight: float = 0.5) -> str:
    """
    【思路】：將兩個十六進位顏色依比例線性混合（常用於產生表格斑馬紋或懸停色）。
    weight: color_b 所佔的比例 (0.0 ~ 1.0)。
    """
    ca = _parse_rgb(color_a)
    cb = _parse_rgb(color_b)
    if ca is None or cb is None:
        return color_a
    w = max(0.0, min(1.0, float(weight)))
    r = int(round(ca[0] * (1.0 - w) + cb[0] * w))
    g = int(round(ca[1] * (1.0 - w) + cb[1] * w))
    b = int(round(ca[2] * (1.0 - w) + cb[2] * w))
    return f"#{r:02x}{g:02x}{b:02x}"


def system_theme() -> str:
    """
    【重點】：跨平台偵測使用者作業系統目前偏好的亮暗模式 (Light / Dark)。
    支援 macOS (defaults)、Windows (登錄表 Personalize) 及 Linux (GTK / GSettings)。
    若偵測失敗則安全退回 'light'，絕不導致啟動中斷。
    """
    try:
        if sys.platform == "darwin":
            out = subprocess.run(
                ["defaults", "read", "-g", "AppleInterfaceStyle"],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=0.5, check=False,
            )
            if "dark" in out.stdout.decode().lower():
                return "dark"
        elif sys.platform == "win32":
            import winreg
            with winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize",
            ) as key:
                val, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
                return "light" if int(val) else "dark"
        else:
            gtk = os.environ.get("GTK_THEME", "").lower()
            if "dark" in gtk:
                return "dark"
            out = subprocess.run(
                ["gsettings", "get", "org.gnome.desktop.interface", "color-scheme"],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=0.5, check=False,
            )
            if "dark" in out.stdout.decode().lower():
                return "dark"
    except Exception:
        pass
    return "light"


def resolve_theme(theme_spec: Union[str, Dict[str, str]]) -> Tuple[Dict[str, str], str]:
    """
    【思路】：將使用者傳入的 'auto' / 'light' / 'dark' 或自訂 dict 正規化為完整色表。
    回傳 (色表字典, 實際模式 'light' | 'dark' | 'custom')。
    """
    if isinstance(theme_spec, dict):
        base = dict(THEMES["light"])
        base.update(theme_spec)
        return base, "custom"
    mode = str(theme_spec or "auto").strip().lower()
    if mode in ("auto", "system", "自動"):
        mode = system_theme()
    actual_mode = "dark" if mode in ("dark", "暗") else "light"
    return dict(THEMES[actual_mode]), actual_mode


def get_theme(theme_spec: Union[str, Dict[str, str]]) -> Dict[str, str]:
    """便利函式：回傳完整主題顏色字典拷貝。"""
    theme, _ = resolve_theme(theme_spec)
    return theme


# ===========================================================================
# 2. 字型與樣式轉譯
# ===========================================================================

# 優先選用的繁體中文字型清單（由新至舊自動探測）
_PREFERRED_FONTS = (
    "Microsoft JhengHei", "PingFang TC", "Noto Sans CJK TC",
    "Noto Sans TC", "WenQuanYi Micro Hei", "Segoe UI", "Arial",
)
_DETECTED_FAMILY: Optional[str] = None


def font_of(size: int = 10, bold: bool = False, italic: bool = False,
            underline: bool = False, family: Optional[str] = None) -> Tuple[Any, ...]:
    """
    【思路】：產生標準的 tkinter font tuple。
    在 Linux / Windows / macOS 自動搜尋系統中最適合的無襯線繁中字型，
    避免中文字在純英文預設字型下顯示成方框或缺字。
    """
    global _DETECTED_FAMILY
    if family:
        font_family = family
    else:
        if _DETECTED_FAMILY is None:
            try:
                available = set(tkfont.families())
            except Exception:
                available = set()
            _DETECTED_FAMILY = next((f for f in _PREFERRED_FONTS if f in available), "TkDefaultFont")
        font_family = _DETECTED_FAMILY

    specs: List[Any] = [font_family, int(size)]
    if bold:
        specs.append("bold")
    if italic:
        specs.append("italic")
    if underline:
        specs.append("underline")
    return tuple(specs)


def safe_configure(widget: tk.Widget, options: Dict[str, Any]) -> None:
    """
    【重點】：安全套用 widget 支援的參數，自動過濾 widget.keys() 中不存在的選項。
    例如 ttk 元件不收 bg/fg，若強制 configure 會擲出 TclError。
    本函式主動防護，保證樣式設定絕不拋出異常中斷程式。
    """
    if not options or not isinstance(widget, (tk.Misc,)):
        return
    try:
        valid_keys = set(widget.keys())
    except Exception:
        return
    filtered = {k: v for k, v in options.items() if k in valid_keys and v is not None}
    if filtered:
        try:
            widget.configure(**filtered)
        except tk.TclError:
            pass


def mark_theme(widget: tk.Widget, **keys: str) -> None:
    """
    【思路】：在 widget 物件上標記其色彩選項是源自主題的哪一個語意鍵值（例如 fg="heading", bg="card"）。
    當使用者呼叫 app.set_theme() 切換主題時，recolor_tree 就能依照標記精準還原色彩。
    """
    if not hasattr(widget, "_ez_theme_marks"):
        widget._ez_theme_marks = {}
    widget._ez_theme_marks.update(keys)


def style_widget(widget: tk.Widget, style: Optional[Dict[str, Any]], theme: Dict[str, str],
                 kind: str = "default", size: int = 10, bold: bool = False,
                 italic: bool = False, underline: bool = False) -> Dict[str, Any]:
    """
    【思路】：將 ezGUI 風格的通用 style dict 轉譯為 tkinter 可接受的具體設定。
    支援 kind: "card", "field", "heading", "link", "primary", "secondary",
    "ghost", "info", "success", "warning", "danger" 等語意色彩。
    """
    style = dict(style or {})
    cfg: Dict[str, Any] = {}
    semantic_kind = "primary" if kind == "info" else kind

    # 背景色彩判定
    if "bg" in style:
        cfg["bg"] = style["bg"]
    elif semantic_kind in ("card", "secondary"):
        cfg["bg"] = theme["card"]
        mark_theme(widget, bg="card")
    elif semantic_kind == "field":
        cfg["bg"] = theme["field"]
        cfg["insertbackground"] = theme["fg"]
        cfg["relief"] = "flat"
        cfg["bd"] = 0
        cfg["highlightthickness"] = 1
        cfg["highlightbackground"] = theme["border"]
        cfg["highlightcolor"] = theme["primary"]
        mark_theme(
            widget,
            bg="field",
            insertbackground="fg",
            highlightbackground="border",
            highlightcolor="primary",
        )
    elif semantic_kind in ("primary", "success", "warning", "danger"):
        cfg["bg"] = theme[semantic_kind]
        mark_theme(widget, bg=semantic_kind)
    else:
        cfg["bg"] = theme["bg"]
        mark_theme(widget, bg="bg")

    # 前景/文字色彩判定
    if "fg" in style:
        cfg["fg"] = style["fg"]
    elif "bg" in style:
        cfg["fg"] = readable_fg(style["bg"])
    elif semantic_kind in ("primary", "success", "warning", "danger"):
        cfg["fg"] = theme.get(f"{semantic_kind}_fg", readable_fg(cfg.get("bg", theme[semantic_kind])))
        mark_theme(widget, fg=f"{semantic_kind}_fg")
    elif semantic_kind == "link":
        cfg["fg"] = theme["link"]
        mark_theme(widget, fg="link")
        underline = True
    elif semantic_kind == "muted":
        cfg["fg"] = theme["muted"]
        mark_theme(widget, fg="muted")
    elif semantic_kind == "heading":
        cfg["fg"] = theme["heading"]
        mark_theme(widget, fg="heading")
    else:
        cfg["fg"] = theme["fg"]
        mark_theme(widget, fg="fg")

    # 字型建構
    font_size = style.get("size", size)
    font_bold = style.get("bold", bold)
    font_italic = style.get("italic", italic)
    font_underline = style.get("underline", underline)
    font_family = style.get("family", None)
    cfg["font"] = font_of(size=font_size, bold=font_bold, italic=font_italic,
                          underline=font_underline, family=font_family)

    safe_configure(widget, cfg)
    return cfg


class FlatButton(tk.Label):
    """
    【重點元件】：跨平台高對比自繪扁平按鈕（基於 tk.Label 實作）。

    【為什麼需要它】：
    macOS 的 Aqua 原生 tk.Button 會強制忽略 bg/background 設定，永遠以系統淺灰/白色
    底色繪製按鈕，卻同時套用 fg/foreground。當按鈕設定為深色背景配白色文字（如 primary、
    success、danger，或深色主題按鈕）時，在 macOS 上會出現「白底配白字」完全看不清的災難。
    tk.Label 在 macOS/Windows/Linux 上皆 100% 忠實呈現 bg/fg/邊框，因此以 FlatButton
    封裝完整按鈕互動（Hover、Press、Disabled、拖離取消、鍵盤焦點與空白鍵/Enter 觸發），
    並完整相容 tk.Button 的 configure/cget/invoke 介面與即時主題切換。
    """

    _EXTRA_KEYS = ("command", "activebackground", "activeforeground")

    def __init__(self, master: Optional[tk.Misc] = None, **kw: Any):
        self._command: Optional[Callable[[], Any]] = kw.pop("command", None)
        self._custom_active_bg: Optional[str] = kw.pop("activebackground", None)
        self._custom_active_fg: Optional[str] = kw.pop("activeforeground", None)
        self._custom_disabled_fg: Optional[str] = kw.get("disabledforeground")
        kw.pop("default", None)
        kw.pop("overrelief", None)

        kw.setdefault("cursor", "hand2")
        kw.setdefault("takefocus", 1)
        kw.setdefault("anchor", "center")

        self._normal_cursor: str = str(kw.get("cursor", "hand2"))
        self._hovered: bool = False
        self._pressed: bool = False
        self._is_disabled: bool = str(kw.get("state", "normal")).lower() == "disabled"

        super().__init__(master, **kw)

        self._normal_bg: str = str(super().cget("bg"))
        self._normal_fg: str = str(super().cget("fg"))
        self._sync_disabled_fg()
        if self._is_disabled:
            super().configure(cursor="")

        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)
        self.bind("<space>", self._on_key_activate)
        self.bind("<Return>", self._on_key_activate)

    def _compute_hover_bg(self) -> str:
        if self._custom_active_bg:
            return self._custom_active_bg
        lum = _luminance(self._normal_bg)
        if lum is None:
            return self._normal_bg
        if lum < 0.5:
            return mix_color(self._normal_bg, "#ffffff", 0.14)
        return mix_color(self._normal_bg, "#0f172a", 0.08)

    def _compute_press_bg(self) -> str:
        base = self._custom_active_bg or self._normal_bg
        lum = _luminance(base)
        if lum is None:
            return base
        if lum < 0.5:
            return mix_color(base, "#000000", 0.18)
        return mix_color(base, "#0f172a", 0.16)

    def _sync_disabled_fg(self) -> None:
        if self._custom_disabled_fg:
            return
        if _parse_rgb(self._normal_bg) and _parse_rgb(self._normal_fg):
            muted = mix_color(self._normal_fg, self._normal_bg, 0.42)
            try:
                super().configure(disabledforeground=muted)
            except tk.TclError:
                pass

    def _apply_visual_state(self) -> None:
        if self._is_disabled:
            super().configure(bg=self._normal_bg, fg=self._normal_fg, cursor="")
            return
        if self._pressed and self._hovered:
            bg = self._compute_press_bg()
            fg = self._custom_active_fg or self._normal_fg
        elif self._hovered:
            bg = self._compute_hover_bg()
            fg = self._custom_active_fg or self._normal_fg
        else:
            bg = self._normal_bg
            fg = self._normal_fg
        super().configure(bg=bg, fg=fg, cursor=self._normal_cursor)

    def _on_enter(self, _event: Any = None) -> None:
        self._hovered = True
        if not self._is_disabled:
            self._apply_visual_state()

    def _on_leave(self, _event: Any = None) -> None:
        self._hovered = False
        if not self._is_disabled:
            self._apply_visual_state()

    def _on_press(self, _event: Any = None) -> None:
        if self._is_disabled:
            return
        self._pressed = True
        try:
            self.focus_set()
        except tk.TclError:
            pass
        self._apply_visual_state()

    def _on_release(self, event: Any = None) -> None:
        if not self._pressed:
            return
        self._pressed = False
        inside = self._hovered
        if event is not None:
            try:
                inside = (0 <= event.x <= self.winfo_width() and 0 <= event.y <= self.winfo_height())
            except tk.TclError:
                pass
        self._hovered = inside
        self._apply_visual_state()
        if inside and not self._is_disabled:
            self.invoke()

    def _on_key_activate(self, _event: Any = None) -> None:
        if not self._is_disabled:
            self.invoke()

    def invoke(self) -> Any:
        """觸發按鈕指令（若按鈕未停用）。"""
        if not self._is_disabled and callable(self._command):
            return self._command()
        return None

    def keys(self) -> List[str]:
        base = list(super().keys())
        for k in self._EXTRA_KEYS:
            if k not in base:
                base.append(k)
        return base

    def cget(self, key: str) -> Any:
        if key == "command":
            return self._command
        if key == "activebackground":
            return self._custom_active_bg or self._compute_hover_bg()
        if key == "activeforeground":
            return self._custom_active_fg or self._normal_fg
        if key in ("bg", "background"):
            return self._normal_bg
        if key in ("fg", "foreground"):
            return self._normal_fg
        return super().cget(key)

    def configure(self, cnf: Optional[Dict[str, Any]] = None, **kw: Any) -> Any:
        if cnf:
            kw = {**cnf, **kw}
        if not kw:
            return super().configure()

        if "command" in kw:
            self._command = kw.pop("command")
        if "activebackground" in kw:
            self._custom_active_bg = kw.pop("activebackground")
        if "activeforeground" in kw:
            self._custom_active_fg = kw.pop("activeforeground")
        if "disabledforeground" in kw:
            self._custom_disabled_fg = kw["disabledforeground"]
        kw.pop("default", None)
        kw.pop("overrelief", None)

        bg_updated = False
        if "bg" in kw:
            self._normal_bg = str(kw.pop("bg"))
            bg_updated = True
        if "background" in kw:
            self._normal_bg = str(kw.pop("background"))
            bg_updated = True

        fg_updated = False
        if "fg" in kw:
            self._normal_fg = str(kw.pop("fg"))
            fg_updated = True
        if "foreground" in kw:
            self._normal_fg = str(kw.pop("foreground"))
            fg_updated = True

        cursor_updated = False
        if "cursor" in kw:
            self._normal_cursor = str(kw.pop("cursor"))
            cursor_updated = True

        state_updated = False
        if "state" in kw:
            self._is_disabled = str(kw["state"]).lower() == "disabled"
            if self._is_disabled:
                self._pressed = False
            state_updated = True

        res = super().configure(**kw) if kw else None
        if bg_updated or fg_updated:
            self._sync_disabled_fg()
        if bg_updated or fg_updated or state_updated or cursor_updated:
            self._apply_visual_state()
        return res

    config = configure


def create_button(master: Optional[tk.Misc] = None, **kw: Any) -> tk.Widget:
    """
    【重點工廠】：跨平台建立按鈕控制項。
    在 macOS 上使用 FlatButton 以解決 Aqua 原生 tk.Button 忽略背景色、造成淺色字看不清的問題；
    在 Windows / Linux 上使用標準 tk.Button。
    """
    if sys.platform == "darwin":
        return FlatButton(master, **kw)
    return tk.Button(master, **kw)


def recolor_tree(widget: tk.Widget, theme: Dict[str, str]) -> None:
    """
    【重點】：遞迴巡訪整個視窗樹，依據 mark_theme 標記即時更新所有元件顏色。
    不必銷毀視窗或重建模組，達成毫秒級無閃爍即時換主題。
    """
    seen = set()

    def _walk(w: tk.Widget) -> None:
        if not isinstance(w, tk.Misc):
            return
        wid = str(w)
        if wid in seen:
            return
        seen.add(wid)
        try:
            if not w.winfo_exists():
                return
        except tk.TclError:
            return

        marks = getattr(w, "_ez_theme_marks", {})
        cfg = {}
        for opt, theme_key in marks.items():
            if theme_key in theme:
                cfg[opt] = theme[theme_key]

        # 若無明確標記，依照原生 class 推測合適的預設背景/文字
        if not marks:
            w_class = w.winfo_class()
            if w_class in ("Frame", "Canvas", "Toplevel"):
                cfg["bg"] = theme["bg"]
            elif w_class in ("Label", "Checkbutton", "Radiobutton"):
                cfg["bg"] = theme["bg"]
                cfg["fg"] = theme["fg"]

        if cfg:
            safe_configure(w, cfg)

        try:
            for child in w.winfo_children():
                _walk(child)
        except (tk.TclError, RuntimeError):
            pass

    _walk(widget)


# ===========================================================================
# 3. 雙向響應式字典 (ValuesDict)
# ===========================================================================

class ValuesDict(dict):
    """
    【重點架構】：雙向響應式資料字典。
    
    傳統 GUI 函式庫中，使用者直接操作全域資料字典通常無效。
    ValuesDict 透過繼承 dict 並重寫 __setitem__：
      1. 使用者寫入 `app.values['name'] = 'Tom'` 時，自動通知對應元件更新畫面；
      2. 使用弱引用 (weakref) 指向 App，避免循環引用導致記憶體洩漏；
      3. 配合 `_syncing_value` 旗標消除「字典更新元件 -> 元件觸發字典」的無限遞迴。
    """

    def __init__(self, app: Any, *args: Any, **kwargs: Any):
        super().__init__(*args, **kwargs)
        self._app = weakref.ref(app)

    def __setitem__(self, key: str, value: Any) -> None:
        super().__setitem__(key, value)
        app = self._app()
        # 僅在非內部同步狀態下主動驅動 App.set_value
        if app is not None and getattr(app, "_syncing_value", None) != key:
            app.set_value(key, value)

    def __delitem__(self, key: str) -> None:
        super().__delitem__(key)
        app = self._app()
        if app is not None:
            comp = app._components.pop(key, None)
            if comp and getattr(comp, "widget", None):
                try:
                    comp.widget.destroy()
                except Exception:
                    pass

    def snapshot(self) -> Dict[str, Any]:
        """
        【思路】：回傳目前全域資料字典的一份乾淨副本。
        適合在按鈕送出時作為資料快照輸出或除錯使用。
        """
        return dict(self)


# ===========================================================================
# 4. 安全回呼調度 (call_handler)
# ===========================================================================

def call_handler(fn: Optional[Callable[..., Any]], *args: Any) -> Any:
    """
    【重點架構】：智慧呼叫使用者提供的 callback 函式。
    
    【為什麼需要它】：
    使用者撰寫 callback 時習慣不一：
      - 有人寫無參函式：`def on_submit(): ...`
      - 有人寫帶值函式：`def on_change(val): ...`
      - 有人寫帶預設值：`lambda val, extra=1: ...`
    本函式利用 inspect.signature 動態檢查參數需求，
    僅傳遞「無預設值的必要參數」數量，徹底消除因參數數量不符引發的 TypeError。
    """
    if fn is None or not callable(fn):
        return None
    try:
        sig = inspect.signature(fn)
    except (TypeError, ValueError):
        try:
            return fn(*args)
        except TypeError:
            return fn()

    params = list(sig.parameters.values())
    if any(p.kind == p.VAR_POSITIONAL for p in params):
        return fn(*args)

    pos_params = [
        p for p in params
        if p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD)
    ]
    # 關鍵：只計算沒有預設值的必要參數，避免覆蓋使用者的預設設定
    required = [p for p in pos_params if p.default is inspect.Parameter.empty]
    count = min(len(args), len(required))
    return fn(*args[:count])


# ===========================================================================
# 5. 元件基礎類別 (Component & ComponentMixin)
# ===========================================================================

class ComponentMixin:
    """
    所有「看得見的畫面單元」（包含普通元件與佈局容器）共用的混入類別。
    提供顯示/隱藏、焦點獲取、啟用/停用與唯讀狀態切換。
    """

    def __init__(self, view: Any, **opts: Any):
        self.view = view
        self.app = getattr(view, "app", None)
        self.widget: Optional[tk.Widget] = None
        self._focus_target: Optional[tk.Widget] = None
        self._geom: Optional[Tuple[str, Dict[str, Any]]] = None

    def show(self) -> ComponentMixin:
        """還原元件顯示（使用隱藏前記錄的 pack/grid 排版快照）。"""
        if self.widget is not None and self._geom is not None:
            mode, opts = self._geom
            if mode == "pack":
                self.widget.pack(**opts)
            elif mode == "grid":
                self.widget.grid(**opts)
            self.widget.tkraise()
        return self

    def hide(self) -> ComponentMixin:
        """暫時隱藏元件（不銷毀 DOM 節點，可隨時還原）。"""
        if self.widget is not None:
            self.widget.pack_forget()
            self.widget.grid_forget()
        return self

    def focus(self) -> ComponentMixin:
        """使此元件獲得輸入焦點。"""
        target = self._focus_target or self.widget
        if target is not None:
            try:
                target.focus_set()
            except tk.TclError:
                pass
        return self

    def _set_state(self, state: str) -> None:
        """遞迴更新此元件及其所有子元件的狀態 (normal / disabled / readonly)。"""
        state = str(state).lower()
        if self.widget is None:
            return

        def _apply(w: tk.Widget) -> None:
            try:
                keys = set(w.keys())
                if "state" in keys:
                    current = w.cget("state")
                    if state == "readonly" and "readonly" in getattr(w, "states", ()):
                        w.configure(state="readonly")
                    elif state == "normal" and current == "disabled":
                        w.configure(state="normal")
                    elif state == "disabled":
                        w.configure(state="disabled")
            except tk.TclError:
                pass
            for child in w.winfo_children():
                _apply(child)

        _apply(self.widget)

    def enable(self) -> ComponentMixin:
        """啟用元件（恢復可點選與輸入狀態）。"""
        self._set_state("normal")
        return self

    def disable(self) -> ComponentMixin:
        """停用元件（呈現灰階並禁用一切操作）。"""
        self._set_state("disabled")
        return self

    def readonly(self, enabled: bool = True) -> ComponentMixin:
        """切換為唯讀狀態（僅供瀏覽，不可編輯）。"""
        self._set_state("readonly" if enabled else "normal")
        return self

    @property
    def enabled(self) -> bool:
        """回傳目前元件是否處於啟用狀態。"""
        if self.widget is None:
            return True
        try:
            return str(self.widget.cget("state")) != "disabled"
        except tk.TclError:
            return True


class Component(ComponentMixin):
    """
    【重點核心】：資料/表單輸入元件的頂層基底類別。
    
    【三大統一契約】：
    1. 【取值與設值】：統一提供 `get()`、`set(val)` 與 `.value` 屬性。
    2. 【靜默寫入機制】：內部寫入底層 Variable 時，透過 `with self._silent():`
       抑制底層 trace 觸發，確保外部發送的 change 事件恰好一次。
    3. 【名字驅動】：只要建構時給予 name，值即自動進入 `app.values[name]`。
    """

    def __init__(self, view: Any, name: Optional[str] = None,
                 style: Optional[Dict[str, Any]] = None, **opts: Any):
        super().__init__(view)
        self.name = str(name) if name is not None else None
        self.style = dict(style or {})
        self.layout_opts: Dict[str, Any] = {}
        self.extra_opts: Dict[str, Any] = {}
        self._split_opts(opts)

        self._var: Optional[tk.Variable] = None
        self._value: Any = None
        self._suppress_emit = 0
        self._handlers: Dict[str, List[Callable[..., Any]]] = {
            "change": [], "click": [], "select": []
        }

    def _split_opts(self, opts: Dict[str, Any]) -> None:
        """將使用者傳入的 **opts 拆分為排版參數 (layout_opts) 與元件參數 (extra_opts)。"""
        layout_keys = {
            "row", "col", "column", "columnspan", "rowspan", "side",
            "fill", "expand", "anchor", "padx", "pady", "pad", "sticky",
            "ipadx", "ipady", "grid"
        }
        for k, v in opts.items():
            if k in layout_keys:
                self.layout_opts[k] = v
            else:
                self.extra_opts[k] = v

    @contextlib.contextmanager
    def _silent(self):
        """
        【重點】：暫時屏蔽 change 事件發送。
        在執行程式化批次更新或內部賦值時使用，避免引發重複事件風暴。
        """
        self._suppress_emit += 1
        try:
            yield
        finally:
            self._suppress_emit -= 1

    def _set_raw(self, value: Any) -> None:
        """底層寫入方法；子類別應覆寫此方法操作各自的 tk.Widget 或 tk.Variable。"""
        if self._var is not None:
            self._var.set(value)
        else:
            self._value = value

    def get(self) -> Any:
        """取得元件目前數值。"""
        if self._var is not None:
            return self._var.get()
        return self._value

    def set(self, value: Any) -> Component:
        """設定元件數值，並保證恰好發布一次 change 事件並同步更新 app.values。"""
        with self._silent():
            self._set_raw(value)
        self._emit("change")
        return self

    def set_value(self, value: Any) -> Component:
        """set 的別名。"""
        return self.set(value)

    def get_value(self) -> Any:
        """get 的別名。"""
        return self.get()

    @property
    def value(self) -> Any:
        return self.get()

    @value.setter
    def value(self, val: Any) -> None:
        self.set(val)

    def on_change(self, fn: Callable[..., Any]) -> Component:
        """註冊數值變更監聽器，fn 收到 (new_value)。"""
        self._handlers["change"].append(fn)
        return self

    def on_click(self, fn: Callable[..., Any]) -> Component:
        """註冊點擊監聽器，fn 收到 (component)。"""
        self._handlers["click"].append(fn)
        return self

    def on_select(self, fn: Callable[..., Any]) -> Component:
        """註冊選取監聽器，fn 收到 (component)。"""
        self._handlers["select"].append(fn)
        return self

    def _emit(self, event: str = "change", value: Any = None) -> None:
        """發布事件並通知所有監聽者。"""
        if self._suppress_emit > 0:
            return

        if event == "change":
            payload = self.get() if value is None else value
            self._value = payload
            if self.name and self.app is not None:
                self.app._on_component_value_changed(self.name, payload)
        else:
            payload = self

        for fn in list(self._handlers.get(event, ())):
            try:
                call_handler(fn, payload)
            except Exception as exc:
                if self.app is not None and hasattr(self.app, "_dispatch_error"):
                    self.app._dispatch_error(exc)
                else:
                    sys.stderr.write(f"[ezGUI 回呼錯誤] {exc}\n")

    def _register(self) -> Component:
        """
        【重點】：將元件初值寫入全域 values 字典。
        直接使用 dict.__setitem__ 避免初次註冊時觸發多餘的 set 與 emit。
        """
        if self.name and self.app is not None:
            self.app._register_component(self.name, self)
            dict.__setitem__(self.app.values, self.name, self.get())
        return self

    def _place(self, widget: tk.Widget, **overrides: Any) -> tk.Widget:
        """交由父級 View._place 進行定位放置，並儲存排版快照。"""
        self.widget = widget
        layout = dict(self.layout_opts)
        layout.update(overrides)
        self._geom = self.view._place(widget, self.style, **layout)
        return widget
