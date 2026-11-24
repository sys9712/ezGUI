# -*- coding: utf-8 -*-
"""
ezGUI 3.0 Next-Gen

一個極致簡單、穩定、現代且易維護的純 Python 標準庫 GUI 框架。
"""

from .core import (
    THEMES, get_theme, resolve_theme, system_theme, readable_fg,
    contrast_ratio, font_of, Component, ComponentMixin, ValuesDict,
)
from .containers import (
    View, Container, Div, Row, Col, Grid, Card, Form, Fieldset, Group, Tabs, Details,
)
from .widgets import (
    Heading, Paragraph, Label, Code, Link, Separator, Spacer, Badge, Banner,
    Entry, Textarea, Number, Slider, Progress, Spinner, Checkbox, Switch,
    Radio, Select, MultiSelect, CheckBoxGroup, Button, FilePicker, ColorPicker,
    Rating, Search,
)
from .datawidgets import Table, ListBox, TreeView, Image, Canvas
from .dialogs import (
    alert, confirm, prompt, choice, toast, open_file, save_as, form_dialog,
)
from .app import App, Page, enable_high_dpi

__version__ = "3.0.0"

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
