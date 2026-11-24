# -*- coding: utf-8 -*-
"""
ezGUI 3.0 Next-Gen

一個極致簡單、穩定、現代且易維護的純 Python 標準庫 GUI 框架。
本檔案提供最上層套件匯入封裝，確保同時相容 `import ezgui` 與 `import ezGUI`。
"""

from .ezgui import (
    # 核心
    App, Page, enable_high_dpi, THEMES, get_theme, resolve_theme,
    system_theme, Component, ComponentMixin, ValuesDict,
    # 容器
    View, Container, Div, Row, Col, Grid, Card, Form,
    Fieldset, Group, Tabs, Details,
    # 元件
    Heading, Paragraph, Label, Code, Link, Separator, Spacer,
    Badge, Banner, Entry, Textarea, Number, Slider, Progress,
    Spinner, Checkbox, Switch, Radio, Select, MultiSelect,
    CheckBoxGroup, Button, FilePicker, ColorPicker, Rating, Search,
    # 資料展示
    Table, ListBox, TreeView, Image, Canvas,
    # 對話框
    alert, confirm, prompt, choice, toast, open_file, save_as, form_dialog,
    __version__,
)

__all__ = [
    # 核心
    "App", "Page", "enable_high_dpi", "THEMES", "get_theme", "resolve_theme",
    "system_theme", "Component", "ComponentMixin", "ValuesDict",
    # 容器
    "View", "Container", "Div", "Row", "Col", "Grid", "Card", "Form",
    "Fieldset", "Group", "Tabs", "Details",
    # 元件
    "Heading", "Paragraph", "Label", "Code", "Link", "Separator", "Spacer",
    "Badge", "Banner", "Entry", "Textarea", "Number", "Slider", "Progress",
    "Spinner", "Checkbox", "Switch", "Radio", "Select", "MultiSelect",
    "CheckBoxGroup", "Button", "FilePicker", "ColorPicker", "Rating", "Search",
    # 資料展示
    "Table", "ListBox", "TreeView", "Image", "Canvas",
    # 對話框
    "alert", "confirm", "prompt", "choice", "toast", "open_file", "save_as", "form_dialog",
    "__version__",
]
