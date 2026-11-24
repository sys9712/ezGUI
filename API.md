# 📚 ezGUI 3.0 Next-Gen 完整 API 規格參考手冊

> 本手冊完整記錄 **ezGUI 3.0**（`__version__ = "3.0.0"`）所有公開與核心模組之類別、HTML 標籤風格工廠方法、函式簽名、參數預設值、屬性、方法、事件契約與回傳型別。所有規格均與實際原始碼完全同步。

---

## 📑 目錄

1. [套件總覽與全域導出](#1-套件總覽與全域導出)
2. [HTML 標籤風格工廠方法總表 (`View`)](#2-html-標籤風格工廠方法總表-view)
3. [核心應用模組 (`ezgui.app`)](#3-核心應用模組-ezguiapp)
   - [App](#app)
   - [Page](#page)
   - [enable_high_dpi](#enable_high_dpi)
4. [核心基礎模組 (`ezgui.core`)](#4-核心基礎模組-ezguicore)
   - [主題與色彩演算法](#主題與色彩演算法)
   - [字型、樣式與即時換膚](#字型樣式與即時換膚)
   - [跨平台高對比按鈕 (`FlatButton`, `create_button`)](#跨平台高對比按鈕-flatbutton-create_button)
   - [響應式字典 (`ValuesDict`)](#響應式字典-valuesdict)
   - [事件調度與全域狀態 (`call_handler`, `get_current_app` 等)](#事件調度與全域狀態)
   - [元件基底 (`ComponentMixin`, `Component`) 與排版/樣式參數](#元件基底-componentmixin-component)
5. [排版容器模組 (`ezgui.containers`)](#5-排版容器模組-ezguicontainers)
6. [基礎與表單元件模組 (`ezgui.widgets`)](#6-基礎與表單元件模組-ezguiwidgets)
7. [資料展示與視覺互動模組 (`ezgui.datawidgets`)](#7-資料展示與視覺互動模組-ezguidatawidgets)
8. [對話框與通知系統 (`ezgui.dialogs`)](#8-對話框與通知系統-ezguidialogs)

---

## 1. 套件總覽與全域導出

同時支援 `from ezgui import ...`（套件內部）與 `from ezGUI import ...`（專案根目錄封裝）。頂層 `__all__` 導出清單如下：

```python
from ezgui import (
    # 核心與主題
    App, Page, enable_high_dpi, THEMES, get_theme, resolve_theme,
    system_theme, Component, ComponentMixin, ValuesDict, __version__,
    # 容器
    View, Container, Div, Row, Col, Grid, Card, Form,
    Fieldset, Group, Tabs, Details,
    # 基礎與表單元件（26 款）
    Heading, Paragraph, Label, Code, Link, Separator, Spacer,
    Badge, Banner, Entry, Textarea, Number, Slider, Progress,
    Spinner, Checkbox, Switch, Radio, Select, MultiSelect,
    CheckBoxGroup, Button, FilePicker, ColorPicker, Rating, Search,
    # 資料展示與圖形（5 款）
    Table, ListBox, TreeView, Image, Canvas,
    # 對話框與通知（8 個函式）
    alert, confirm, prompt, choice, toast, open_file, save_as, form_dialog,
)
```

> 進階核心工具（如 `FlatButton`, `create_button`, `contrast_ratio`, `readable_fg`, `mix_color`, `font_of`, `safe_configure`, `style_widget`, `mark_theme`, `recolor_tree`, `call_handler`, `get_current_app`, `set_current_app`, `get_active_view`）可從 `ezgui.core` 匯入。

---

## 2. HTML 標籤風格工廠方法總表 (`View`)

`App`、`Page` 以及所有 `Container` 子類別（`Div`, `Row`, `Col`, `Grid`, `Card`, `Form`, `Fieldset`, `Group`, `Tabs`, `Details`）皆繼承自 `View`，因此在任意容器或 `with` 作用域中，皆可使用下列 HTML 語意風格方法建立元件並自動排版與登錄至 `app.values`：

### 2.1 標題、文字與裝飾
| 工廠方法 | HTML 對應 | 建立之類別 | 說明 |
| :--- | :--- | :--- | :--- |
| `heading(text="", level=1, **kw)` | `<h1>`~`<h6>` | `Heading` | 階層標題，`level` 範圍 `1`~`6` |
| `h1()`、`h2()`、`h3()`、`h4()`、`h5()`、`h6()` | `<h1>`~`<h6>` | `Heading` | `heading(text, level=1..6)` 語意捷徑 |
| `p(text="", **kw)` | `<p>` | `Paragraph` | 自動換行段落文字 |
| `text(text="", **kw)` | `<p>` | `Paragraph` | `p()` 的別名 |
| `label(text="", **kw)` | `<label>` / `<span>` | `Label` | 單行純文字標籤 |
| `code(text="", **kw)` | `<pre><code>` | `Code` | 等寬唯讀程式碼區塊 |
| `link(text=None, url=None, onclick=None, **kw)` | `<a>` | `Link` | 超連結文字（開瀏覽器或觸發回呼） |
| `hr(**kw)` | `<hr>` | `Separator` | 水平分隔細線（`Row.hr()` 會同時換行） |
| `br(height=8, **kw)` | `<br>` | `Spacer` | 垂直空白間隔（`Row.br()` 會強制換行） |
| `badge(text="", kind="primary", **kw)` | Badge | `Badge` | 彩色小膠囊標籤 |
| `banner(text="", kind="info", closable=True, **kw)` | Alert Banner | `Banner` | 整行提示橫幅（可選關閉鈕） |

### 2.2 表單與輸入控制項
| 工廠方法 | HTML 對應 | 建立之類別 | 說明 |
| :--- | :--- | :--- | :--- |
| `input(name=None, label=None, placeholder=None, default="", password=False, required=False, **kw)` | `<input type="text">` | `Entry` | 單行文字輸入框（覆蓋式 placeholder） |
| `password(name=None, label=None, placeholder=None, **kw)` | `<input type="password">` | `Entry` | 密碼遮罩輸入框（`password=True`） |
| `textarea(name=None, label=None, default="", height=5, **kw)` | `<textarea>` | `Textarea` | 多行文字輸入框（附垂直捲軸） |
| `number(name=None, label=None, default=0, minimum=None, maximum=None, step=1, integer=False, **kw)` | `<input type="number">` | `Number` | 數字微調輸入框（Spinbox） |
| `slider(name=None, label=None, default=0, minimum=0, maximum=100, step=1, show_value=True, **kw)` | `<input type="range">` | `Slider` | 互動式滑桿（`ttk.Scale`） |
| `range(*args, **kwargs)` | `<input type="range">` | `Slider` | `slider()` 的 HTML 別名 |
| `progress(name=None, value=0, maximum=100, label=None, **kw)` | `<progress>` | `Progress` | 確定性進度條 |
| `spinner(label=None, **kw)` | Spinner | `Spinner` | 循環忙碌指示器 |
| `checkbox(name=None, text="", checked=False, **kw)` | `<input type="checkbox">` | `Checkbox` | 單一核取方塊 |
| `switch(name=None, text="", checked=False, **kw)` | Toggle Switch | `Switch` | ON/OFF 開關按鈕 |
| `select(name=None, choices=(), default=None, label=None, **kw)` | `<select>` | `Select` | 下拉式單選清單（Combobox） |
| `multiselect(name=None, choices=(), default=(), label=None, **kw)` | `<select multiple>` | `MultiSelect` | 多選清單框 |
| `radio(name=None, choices=(), default=None, label=None, vertical=True, **kw)` | `<input type="radio">` | `Radio` | 單選按鈕群組 |
| `checkbox_group(name=None, choices=(), default=(), label=None, vertical=True, **kw)` | Checkbox Group | `CheckBoxGroup` | 多選方塊群組 |
| `button(text="確定", onclick=None, kind="primary", **kw)` | `<button>` | `Button` | 語意按鈕（支援 `set_loading()`） |
| `file(name=None, mode="open", default="", label=None, **kw)` | `<input type="file">` | `FilePicker` | 檔案／資料夾選取器 |
| `color(name=None, default="#2563eb", label=None, **kw)` | `<input type="color">` | `ColorPicker` | 系統調色盤按鈕 |
| `rating(name=None, value=0, maximum=5, label=None, **kw)` | Rating | `Rating` | 星等評分（★ / ☆） |
| `search(name=None, placeholder="搜尋...", on_search=None, **kw)` | `<input type="search">` | `Search` | 輸入框＋搜尋按鈕組合 |

### 2.3 資料展示與圖形
| 工廠方法 | HTML 對應 | 建立之類別 | 說明 |
| :--- | :--- | :--- | :--- |
| `table(name=None, headers=(), rows=None, stripe=True, sortable=True, **kw)` | `<table>` | `Table` | 支援排序、篩選與斑馬紋的表格 |
| `list(name=None, items=(), multiple=False, **kw)` | List | `ListBox` | 單／多選清單框 |
| `tree(name=None, **kw)` | Tree | `TreeView` | 階層樹狀檢視 |
| `image(path=None, width=None, height=None, **kw)` | `<img>` | `Image` | 圖片展示（亦接受 `source=`、`size=`、`alt=`） |
| `canvas(name=None, width=300, height=200, **kw)` | `<canvas>` | `Canvas` | 向量幾何繪圖畫布 |

### 2.4 版面與語意容器（全支援 `with` 上下文管理器）
| 工廠方法 | HTML 對應 | 建立之類別 | 說明 |
| :--- | :--- | :--- | :--- |
| `div(name=None, style=None, **kw)` | `<div>` | `Div` | 通用區塊容器 |
| `row(name=None, **kw)` | Flex Row | `Row` | 水平排列容器 |
| `col(name=None, **kw)` | Flex Column | `Col` | 垂直排列容器 |
| `grid(cols=2, name=None, **kw)` | CSS Grid | `Grid` | 固定欄數格狀網格容器 |
| `card(title=None, subtitle=None, name=None, **kw)` | Card | `Card` | 含外框、內距與選配標題的卡片容器 |
| `form(name=None, on_submit=None, **kw)` | `<form>` | `Form` | 表單容器（驗證與資料收集） |
| `fieldset(title="", name=None, **kw)` | `<fieldset>` | `Fieldset` | 帶外框與標題的群組框 |
| `group(title="", name=None, **kw)` | `<fieldset>` | `Fieldset` | `fieldset()` 的別名 |
| `tabs(name=None, **kw)` | Tabs | `Tabs` | 多分頁導覽控制項 |
| `details(summary="詳細資訊", text=None, name=None, open_=False, **kw)` | `<details>` | `Details` | 可折疊展開收合區塊 |

---

## 3. 核心應用模組 (`ezgui.app`)

### `App(View)`
頂層應用程式與主視窗類別。支援 `with App(...) as app:` 上下文管理器（離開時自動呼叫 `close()`）。

#### 建構子簽名
```python
App(
    title: str = "ezGUI 應用程式",
    width: int = 800,
    height: int = 600,
    size: Optional[Tuple[int, int]] = None,
    min_size: Optional[Tuple[int, int]] = None,
    theme: str = "auto",
    resizable: Union[bool, Tuple[bool, bool]] = True,
    icon: Optional[str] = None,
    status: str = "",
    dpi_aware: bool = True,
    high_dpi: Optional[bool] = None,
    scrollable: bool = False,
)
```
- `size`：若提供 `(w, h)`，會覆蓋 `width` 與 `height`。
- `min_size`：視窗最小 `(w, h)`。
- `theme`：`"light"`、`"dark"`、`"auto"`（亦接受 `"system"`、`"自動"` 或自訂色票 `dict`）。
- `resizable`：傳入 `bool` 同時控制雙軸，或傳 `(bool, bool)` 分別控制水平／垂直。
- `high_dpi` / `dpi_aware`：是否於建立 `tk.Tk()` 前呼叫 `enable_high_dpi()`（`high_dpi` 優先）。
- `scrollable`：預設首頁 `"main"` 是否啟用垂直捲動區。

#### 公開屬性
- `app.root: tk.Tk`：底層 Tk 主視窗。
- `app.values: ValuesDict`：全域雙向響應式資料字典。
- `app.theme: Dict[str, str]`：目前主題色票字典副本（唯讀屬性）。
- `app.active_view: View`：目前容器堆疊最內層之作用中容器；無 `with` 區塊時為 `current_page`。
- `app.pages: Dict[str, Page]`：所有已建立頁面字典（初始化時自動建立 `"main"`）。
- `app.current_page: Optional[Page]`：目前顯示的頁面。

#### 主題、頁面與導覽方法
- `set_theme(theme_spec: Union[str, Dict[str, str]]) -> App`：即時無閃爍切換主題並遞迴重繪整棵元件樹。
- `page(name: str, title: Optional[str] = None, scrollable: bool = True) -> Page`：建立或取得指定名稱的頁面。
- `go(name_or_page: Union[str, Page]) -> Page`：切換顯示指定頁面並高亮導覽列對應按鈕；頁面不存在時拋出 `KeyError`。
- `navbar(items: Optional[Union[List[str], Dict[str, str]]] = None) -> App`：於視窗頂端建立固定導覽列。`items=None` 時自動依 `app.pages` 生成；`dict` 為 `{顯示文字: 頁面名}`；`list` 為 `[頁面名, ...]`。

#### 資料與綁定方法
- `set_value(name: str, value: Any) -> App`：設定具名元件數值並觸發綁定回呼。
- `value(name: str, default: Any = None) -> Any`：讀取具名元件目前值。
- `bind(name: str, fn: Callable[[Any], None], once: bool = False) -> App`：監聽欄位值變更；`once=True` 觸發一次後自動解除。
- `unbind(name: Optional[str] = None, fn: Optional[Callable[..., Any]] = None) -> App`：解除指定回呼、指定欄位全部回呼或全部監聽。

#### 視窗控制、非同步任務與生命週期方法
- `title(text: Optional[str] = None) -> Union[str, App]`：不帶參數回傳目前標題；傳入字串則更新標題並回傳 `self`。
- `status(text: str = "") -> App`：更新底部狀態列文字。
- `center() -> App`：將主視窗移至螢幕正中央。
- `icon(path: str) -> App`：設定視窗圖示（PNG/GIF）。
- `fullscreen(enable: bool = True) -> App`：切換全螢幕模式。
- `call_soon(fn: Callable[..., Any], *args: Any) -> None`：執行緒安全地將函式排入 Tk 主執行緒佇列（每 40ms 排空一次）。
- `run_task(task_fn: Callable[..., Any], on_done: Optional[Callable[[Any], Any]] = None, on_error: Optional[Callable[[Exception], Any]] = None) -> threading.Thread`：於背景 Daemon 執行緒執行 `task_fn()`，完成或出錯時自動回到主執行緒呼叫 `on_done(result)` / `on_error(exc)`。
- `on_error(fn: Callable[[Exception], Any]) -> App`：註冊全域未處理錯誤回呼。
- `on_close(fn: Callable[[App], Any]) -> App`：註冊視窗關閉前回呼。
- `close() -> None`：執行關閉回呼並安全銷毀視窗。
- `run() -> None`：自動置中視窗並進入 `mainloop()`。

#### 對話框快捷方法
自動帶入 `parent=self.root` 與 `theme=self.theme` 並轉發至 `ezgui.dialogs`：
- `app.alert(*args, **kwargs) -> None`
- `app.confirm(*args, **kwargs) -> bool`
- `app.prompt(*args, **kwargs) -> Optional[str]`
- `app.choice(*args, **kwargs) -> Optional[str]`
- `app.toast(*args, **kwargs) -> tk.Toplevel`
- `app.open_file(*args, **kw) -> Union[str, Tuple[str, ...], None]`
- `app.save_as(*args, **kw) -> Optional[str]`
- `app.form_dialog(*args, **kw) -> Optional[Dict[str, Any]]`

---

### `Page(View)`
可切換的獨立頁面，繼承 `View` 全部工廠方法。
- **建構子**：`Page(app: App, name: str, title: Optional[str] = None, scrollable: bool = True)`
- **屬性**：`name`, `title`, `scrollable`, `outer`, `canvas`（`scrollable=True` 時存在）
- **方法**：
  - `to_top() -> Page`：捲動至頁面頂端。
  - `to_bottom() -> Page`：捲動至頁面底端。

---

### `enable_high_dpi() -> None`
在 Windows 平台呼叫 `SetProcessDpiAwareness(1)`（或退回 `SetProcessDPIAware()`），避免高解析度螢幕模糊。

---

## 4. 核心基礎模組 (`ezgui.core`)

### 主題與色彩演算法
- **`THEMES: Dict[str, Dict[str, str]]`**：內建 `"light"` 與 `"dark"` 兩套 Tailwind Slate 色系色票，完整鍵值包含：
  `bg`, `field`, `card`, `fg`, `muted`, `border`, `primary`, `primary_fg`, `success`, `success_fg`, `warning`, `warning_fg`, `danger`, `danger_fg`, `heading`, `link`, `stripe_even`, `stripe_odd`。
- `system_theme() -> str`：跨平台偵測系統亮暗模式（macOS `defaults`、Windows 登錄檔 `AppsUseLightTheme`、Linux `GTK_THEME`/`gsettings`），失敗時回傳 `"light"`。
- `resolve_theme(theme_spec: Union[str, Dict[str, str]]) -> Tuple[Dict[str, str], str]`：回傳 `(色票字典, 模式)`，模式為 `"light"` | `"dark"` | `"custom"`。
- `get_theme(theme_spec: Union[str, Dict[str, str]]) -> Dict[str, str]`：回傳完整色票字典拷貝。
- `contrast_ratio(color_a: str, color_b: str) -> Optional[float]`：依 W3C WCAG 2.1 公式計算相對亮度對比率（`1.0`～`21.0`）。
- `readable_fg(bg: str, dark: str = "#0f172a", light: str = "#ffffff") -> str`：依對比度自動選擇最佳深色或淺色前景色。
- `mix_color(color_a: str, color_b: str, weight: float = 0.5) -> str`：依權重線性混合兩個 `#RRGGBB` 色碼。

### 字型、樣式與即時換膚
- `font_of(size: int = 10, bold: bool = False, italic: bool = False, underline: bool = False, family: Optional[str] = None) -> Tuple[Any, ...]`：自動偵測系統繁體中文字型（`Microsoft JhengHei`、`PingFang TC`、`Noto Sans CJK TC`、`Noto Sans TC`、`WenQuanYi Micro Hei`、`Segoe UI`、`Arial`）。
- `safe_configure(widget: tk.Widget, options: Dict[str, Any]) -> None`：過濾 widget 不支援的選項後安全套用，不拋出 `TclError`。
- `mark_theme(widget: tk.Widget, **keys: str) -> None`：於 widget 上標記色彩屬性與主題語意鍵值（如 `bg="card", fg="heading"`）。
- `style_widget(widget, style, theme, kind="default", size=10, bold=False, italic=False, underline=False) -> Dict[str, Any]`：將 `style` 字典與語意 `kind`（`card`, `field`, `primary`, `secondary`, `info`, `success`, `warning`, `danger`, `link`, `muted`, `heading`, `ghost`, `default`）轉譯並套用至 widget。若 `style` 僅指定 `bg` 未指定 `fg`，自動以 `readable_fg(bg)` 計算文字色。
- `recolor_tree(widget: tk.Widget, theme: Dict[str, str]) -> None`：遞迴走訪整個視窗樹並依 `mark_theme` 標記即時重新上色。

### 跨平台高對比按鈕 (`FlatButton`, `create_button`)
- **`FlatButton(tk.Label)`**：基於 `tk.Label` 封裝的跨平台自繪扁平按鈕，解決 macOS Aqua 原生 `tk.Button` 忽略 `bg` 造成淺色字看不清的問題。
  - 相容 `tk.Button` 之 `command`、`activebackground`、`activeforeground`、`disabledforeground`、`state`、`bg`/`fg`、`configure()`、`cget()`、`keys()`、`invoke()`。
  - 內建 Hover／Press 自動調色、滑鼠拖離取消點擊、`disabled` 狀態防觸發與自動低對比文字色、`takefocus=1` 與 `<space>`／`<Return>` 鍵盤觸發。
- **`create_button(master=None, **kw) -> tk.Widget`**：在 macOS (`sys.platform == "darwin"`) 回傳 `FlatButton`；在 Windows / Linux 回傳原生 `tk.Button`。

### 響應式字典 (`ValuesDict`)
繼承自 `dict`，透過弱引用連結 `App`：
- `app.values[key] = val`：自動呼叫 `app.set_value(key, val)` 同步介面與觸發監聽（具 `_syncing_value` 防遞迴保護）。
- `del app.values[key]`：移除鍵值並自動銷毀對應介面元件。
- `app.values.snapshot() -> Dict[str, Any]`：回傳普通 `dict` 淺拷貝。

### 事件調度與全域狀態
- `call_handler(fn: Optional[Callable[..., Any]], *args: Any) -> Any`：利用 `inspect.signature` 動態檢查必要位置參數數量並安全呼叫回呼。
- `get_current_app() -> Optional[Any]` / `set_current_app(app: Any) -> None` / `get_active_view() -> Optional[Any]`：取得或設定目前全域活躍 `App` 與作用中 `View`。

### 元件基底 (`ComponentMixin`, `Component`)

#### `ComponentMixin`
所有元件與容器皆繼承：
- `show() -> Self` / `hide() -> Self`：依排版快照還原顯示或暫時隱藏（不銷毀元件）。
- `focus() -> Self`：使焦點目標獲得輸入焦點。
- `enable() -> Self` / `disable() -> Self` / `readonly(enabled: bool = True) -> Self`：遞迴更新元件及子元件狀態。
- `enabled: bool`（唯讀屬性）：回傳目前是否非 `"disabled"`。

#### `Component(ComponentMixin)`
所有資料／控制項元件之基底類別：
- 統一讀寫：`get()`, `set(value)`, `get_value()`, `set_value(value)`, 屬性 `.value`（讀寫皆可）。
- 事件契約：`set()` 透過 `_silent()` 保證外部 `change` 事件**恰好觸發一次**。
- 事件註冊：`on_change(fn)`（收 `new_value`）、`on_click(fn)`（收 `component`）、`on_select(fn)`（收 `component`）。
- **支援的排版參數 (`layout_opts`)**：`row`, `col`, `column`, `columnspan`, `rowspan`, `side`, `fill`, `expand`, `anchor`, `padx`, `pady`, `pad`, `sticky`, `ipadx`, `ipady`, `grid`。
- **支援的樣式字典鍵值 (`style`)**：`bg`, `fg`, `size`, `bold`, `italic`, `underline`, `family`, `padding`/`pad`, `side`, `fill`, `expand`, `anchor`, `sticky`。

---

## 5. 排版容器模組 (`ezgui.containers`)

所有容器皆支援 `with container:` 語法與 `clear() -> View`（銷毀容器內所有子元件並重設格狀游標）。

| 類別 | 建構子簽名（省略首參數 `view`） | 專屬屬性與方法 |
| :--- | :--- | :--- |
| **`View`** | `(app, master=None, frame=None, parent=None, side="top", grid_cols=None)` | 全部 40+ HTML 工廠方法、`clear()`、`__enter__`/`__exit__` |
| **`Container`** | `(style=None, name=None, side="top", grid_cols=None, **opts)` | 同時繼承 `View` 與 `ComponentMixin`；支援 `style={"padding": n \| (x, y)}` |
| **`Div`** | `(style=None, name=None, **opts)` | 通用 `<div>` 容器 |
| **`Row`** | `(name=None, **opts)` | 水平排列（`side="left"`）；`br(height=8)` 強制換行、`hr(**kw)` 分隔線並換行 |
| **`Col`** | `(name=None, **opts)` | 垂直堆疊（`side="top"`） |
| **`Grid`** | `(cols=2, name=None, **opts)` | 固定 `cols` 欄自動計算 `(row, column)`；子元件可覆寫 `row`/`col`/`columnspan`/`rowspan`/`sticky` |
| **`Card`** | `(title=None, subtitle=None, name=None, **opts)` | 預設 `padding=14`、`bg=theme["card"]`、1px 外框；有標題時自動加分隔線 |
| **`Form`** | `(name=None, on_submit=None, **opts)` | 屬性 `values -> Dict[str, Any]`；`validate() -> Tuple[bool, List[str]]`（檢查直接子元件之 `required=True`）；`submit(text="送出", onclick=None, validate=True, **kw) -> Button` |
| **`Fieldset`** / **`Group`** | `(title="", name=None, **opts)` | 帶標題外框（`tk.LabelFrame`）；`Group` 為 `Fieldset` 別名 |
| **`Tabs`** | `(name=None, **opts)` | `tab(title, name=None, scrollable=True) -> View`（預設支援滾輪滾動）；`select(title_or_name) -> Tabs`；屬性 `tab_views` |
| **`Details`** | `(summary="詳細資訊", text=None, name=None, open_=False, **opts)` | 可折疊面板；`toggle() -> Details`；屬性 `is_open` |

---

## 6. 基礎與表單元件模組 (`ezgui.widgets`)

> 透過 `app.xxx(...)` 或 `container.xxx(...)` 建立時不需手動傳入第一個參數 `view`。

### 6.1 顯示與裝飾元件
| 類別 | HTML 工廠方法 | 參數簽名（不含 `view`） | `get()` 回傳 / 專屬方法 |
| :--- | :--- | :--- | :--- |
| **`Heading`** | `h1()`~`h6()`, `heading()` | `(text="", level=1, style=None, **opts)` | `str`；字級：`{1:24, 2:20, 3:16, 4:14, 5:12, 6:11}` |
| **`Paragraph`** | `p()`, `text()` | `(text="", wraplength=560, style=None, **opts)` | `str` |
| **`Label`** | `label()` | 同 `Paragraph` | `str` |
| **`Code`** | `code()` | `(text="", height=4, style=None, **opts)` | `str`；等寬字型唯讀區塊，`set(val)` 可更新內容 |
| **`Link`** | `link()` | `(text=None, url=None, onclick=None, **opts)` | `str`；點擊觸發 `click` 並開啟 `url` |
| **`Separator`** | `hr()` | `(**opts)` | 1px 水平分隔線 |
| **`Spacer`** | `br()` | `(height=8, **opts)` | 垂直空白間隔 |
| **`Badge`** | `badge()` | `(text="", kind="primary", **opts)` | `str`；`kind`: `primary`/`info`/`success`/`warning`/`danger`/`default` |
| **`Banner`** | `banner()` | `(text="", kind="info", closable=True, **opts)` | `str`；內建圖示與可關閉按鈕（呼叫 `hide()`） |

### 6.2 表單與輸入控制項
| 類別 | HTML 工廠方法 | 參數簽名（不含 `view`） | `get()` 回傳 / 專屬方法 |
| :--- | :--- | :--- | :--- |
| **`Entry`** | `input()`, `password()` | `(name=None, label=None, placeholder=None, default="", password=False, required=False, width=24, style=None, **opts)` | `str`；覆蓋式 placeholder 不污染 `get()` |
| **`Textarea`** | `textarea()` | `(name=None, label=None, default="", height=5, width=40, style=None, **opts)` | `str`；內建垂直捲軸 |
| **`Number`** | `number()` | `(name=None, label=None, default=0, minimum=None, maximum=None, step=1, integer=False, width=12, **opts)` | `int`（`integer=True`）或 `float` |
| **`Slider`** | `slider()`, `range()` | `(name=None, label=None, default=0, minimum=0, maximum=100, step=1, show_value=True, length=180, **opts)` | `int`（整數 `step`）或 `float` |
| **`Progress`** | `progress()` | `(name=None, value=0, maximum=100, label=None, length=200, **opts)` | `float` |
| **`Spinner`** | `spinner()` | `(label=None, length=160, auto_start=True, **opts)` | `start(interval=10) -> Spinner`、`stop() -> Spinner` |
| **`Checkbox`** | `checkbox()` | `(name=None, text="", checked=False, **opts)` | `bool` |
| **`Switch`** | `switch()` | `(name=None, text="", checked=False, on_text="開啟", off_text="關閉", **opts)` | `bool`；`toggle() -> Switch` |
| **`Radio`** | `radio()` | `(name=None, choices=(), default=None, label=None, vertical=True, **opts)` | `str` |
| **`Select`** | `select()` | `(name=None, choices=(), default=None, label=None, width=18, **opts)` | `str`；`set_choices(choices) -> Select` |
| **`MultiSelect`** | `multiselect()` | `(name=None, choices=(), default=(), label=None, height=5, width=24, **opts)` | `Tuple[str, ...]` |
| **`CheckBoxGroup`** | `checkbox_group()` | `(name=None, choices=(), default=(), label=None, vertical=True, **opts)` | `Tuple[str, ...]` |
| **`Button`** | `button()` | `(text="確定", onclick=None, kind="primary", style=None, **opts)` | `kind`: `primary`/`secondary`/`success`/`warning`/`danger`/`ghost`/`default`；`set_loading(loading=True, text="處理中...") -> Button` |
| **`FilePicker`** | `file()` | `(name=None, mode="open", default="", label=None, **opts)` | `str`；`mode`: `"open"` \| `"save"` \| `"folder"` |
| **`ColorPicker`** | `color()` | `(name=None, default="#2563eb", label=None, **opts)` | `str`（`#RRGGBB`） |
| **`Rating`** | `rating()` | `(name=None, value=0, maximum=5, label=None, **opts)` | `int`（再次點擊相同星數歸零） |
| **`Search`** | `search()` | `(name=None, placeholder="搜尋...", on_search=None, **opts)` | `str`；按 Enter 或點搜尋鈕觸發 `change` |

---

## 7. 資料展示與視覺互動模組 (`ezgui.datawidgets`)

### `Table`（工廠方法：`table()`）
```python
Table(
    view,
    name: Optional[str] = None,
    headers: Any = (),
    rows: Any = None,
    stripe: bool = True,
    sortable: bool = True,
    selectmode: str = "browse",  # "browse" 單選 | "extended" 多選
    height: int = 8,
    **opts,
)
```
- `set_rows(rows) -> Table`：整批替換資料，接受 `list[dict]` 或 `list[list/tuple]`。
- `add_row(row) -> Table`：末尾追加一列（支援 `dict` 或 `list/tuple`）。
- `clear() -> Table`：清空所有列。
- `sort_by(col: str) -> None`：依指定欄位切換升降序（自動嘗試 `float` 數值排序，失敗退回字串排序，表頭附加 `▲`/`▼`）。
- `filter(keyword: str) -> Table`：不區分大小寫即時篩選可見列；空字串還原全部。
- `selected_rows() -> List[Dict[str, Any]]`：回傳所有選取列之字典清單。
- `get() -> Union[Dict[str, Any], List[Dict[str, Any]], None]`：多選模式回傳 `list[dict]`，單選模式回傳 `dict | None`。
- `apply_theme(theme: Dict[str, str]) -> None`：更新斑馬紋顏色。

### `ListBox`（工廠方法：`list()`）
```python
ListBox(view, name=None, items=(), multiple=False, height=6, width=24, **opts)
```
- `get() -> Union[List[str], str, None]`：`multiple=True` 回傳 `list[str]`，否則回傳 `str | None`。
- `set_items(items) -> ListBox`：替換清單項目。

### `TreeView`（工廠方法：`tree()`）
```python
TreeView(view, name=None, height=8, **opts)
```
- `add(text: str, parent: str = "", item_id: Optional[str] = None) -> str`：新增節點並回傳節點 ID。
- `insert(parent: str = "", text: str = "", item_id: Optional[str] = None, **kw) -> str`：`add()` 的別名（以 `parent` 為首個位置參數）。
- `get() -> Optional[str]`：回傳目前選取節點的文字。

### `Image`（工廠方法：`image()`）
```python
Image(view, path=None, width=None, height=None, alt="（圖片無法載入）", **opts)
```
- 亦接受 `source=`（`path` 別名）與 `size=(w, h)`。
- 優先使用 `Pillow (PIL)` 支援 JPG/WebP/BMP 與縮放；未安裝 Pillow 時退回原生 `tk.PhotoImage`（PNG/GIF），載入失敗顯示 `alt`。
- `set(path: str) -> Image`：動態載入圖片。

### `Canvas`（工廠方法：`canvas()`）
```python
Canvas(view, name=None, width=320, height=240, bg=None, **opts)
```
- `line(x1, y1, x2, y2, color="#2563eb", width=2) -> int`（別名 `draw_line`）
- `rect(x1, y1, x2, y2, fill="", outline="#2563eb", width=1) -> int`（別名 `draw_rect`）
- `circle(cx, cy, radius, fill="#2563eb", outline="") -> int`（別名 `draw_circle`）
- `text(x, y, text, color=None, size=10) -> int`（別名 `draw_text`）
- `clear() -> Canvas`：清空所有圖形。

---

## 8. 對話框與通知系統 (`ezgui.dialogs`)

所有模態對話框均具備**高容錯位置參數解析**（單一位置參數視為訊息內容；兩個位置參數視為 `(title, msg)`），並支援 `Enter` 確認、`Esc` 取消、自動置中於父視窗與跨平台高對比按鈕。

### `alert(*args, **kwargs) -> None`
- 支援呼叫：`alert("訊息")`、`alert("標題", "訊息")`、`alert(title="...", message="...", ok_button="確定", parent=None, theme=None)`（亦接受 `msg=`）。

### `confirm(*args, **kwargs) -> bool`
- 支援呼叫：`confirm("訊息")`、`confirm("標題", "訊息")`、`confirm(..., yes_text="確定", no_text="取消", parent=None, theme=None)`。
- 回傳：`True`（確定 / Enter）或 `False`（取消 / Esc）。

### `prompt(*args, **kwargs) -> Optional[str]`
- 支援呼叫：`prompt("標題", "提示文字", default="", password=False, parent=None, theme=None)`。
- 回傳：輸入字串，取消時回傳 `None`。

### `choice(*args, **kwargs) -> Optional[str]`
- 支援呼叫：`choice("標題", "說明", choices=[...], default=None, parent=None, theme=None)`（亦接受 `options=`）。雙擊項目或按確定回傳選取字串，取消回傳 `None`。

### `toast(msg="", *args, **kwargs) -> tk.Toplevel`
- 參數：`variant` / `kind`（`"info"` \| `"success"` \| `"warning"` \| `"danger"` \| `"error"`；亦可直接作為第二個位置參數傳入）、`title: Optional[str] = None`、`duration: int = 2500`（毫秒，設 `0` 不自動關閉）、`parent`、`theme`。

### `form_dialog(title="表單輸入", schema_or_fields=None, parent=None, theme=None, **kwargs) -> Optional[Dict[str, Any]]`
- `schema_or_fields`（亦接受 `schema=`、`fields=`）支援：
  1. `dict`：`{"field_name": {"label": "顯示名稱", "default": "", "type": "password"|"entry"}}` 或 `{"field_name": "顯示名稱"}`
  2. `list`：元素可為 `dict`（`name`, `label`, `default`, `password`）、`tuple/list`（`(name, label, default)`）或純字串。
- 回傳：`Dict[str, str]`，取消回傳 `None`。

### `open_file(title="開啟檔案", multiple=False, filetypes=None, parent=None, **kw) -> Union[str, Tuple[str, ...], None]`
- 開啟系統原生檔案選取視窗。`multiple=True` 回傳 `tuple[str, ...] | None`；否則回傳 `str | None`。

### `save_as(title="另存新檔", default="", default_ext="", filetypes=None, content=None, parent=None, **kw) -> Optional[str]`
- 開啟系統原生另存新檔視窗。若傳入 `content`（`str` 或 `bytes`），會自動將內容寫入目標路徑並回傳路徑字串。

---

© 2026 ezGUI Team. Released under the MIT License.
