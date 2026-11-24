# 📚 ezGUI 3.0 Next-Gen 完整 API 規格參考手冊

> 本手冊詳細記錄 ezGUI 3.0 中所有公開類別、容器、元件、對話框與輔助函式之完整參數規格、預設值、方法與回傳型別。

---

## 📑 目錄

1. [套件總覽與全域導出](#1-套件總覽與全域導出)
2. [核心應用模組 (ezgui.app)](#2-核心應用模組-ezguiapp)
   - [App](#app)
   - [Page](#page)
   - [enable_high_dpi](#enable_high_dpi)
3. [核心基礎模組 (ezgui.core)](#3-核心基礎模組-ezguicore)
   - [ValuesDict (雙向綁定代理字典)](#valuesdict)
   - [Component 與 ComponentMixin 基底類別](#component-與-componentmixin)
   - [色彩與無障礙演算法](#色彩與無障礙演算法)
4. [排版容器模組 (ezgui.containers)](#4-排版容器模組-ezguicontainers)
   - [View (滾動視圖)](#view)
   - [Row (水平排版)](#row)
   - [Col (垂直分欄)](#col)
   - [Grid (等寬網格)](#grid)
   - [Card (卡片外框)](#card)
   - [Form (表單驗證容器)](#form)
   - [Fieldset (分組標題框)](#fieldset)
   - [Details (可折疊面板)](#details)
   - [Tabs (多分頁容器)](#tabs)
5. [表單與基礎元件模組 (ezgui.widgets)](#5-表單與基礎元件模組-ezguiwidgets)
   - [文字與提示元件 (Heading, Paragraph, Label, Code, Link, Badge, Banner)](#文字與提示元件)
   - [分隔與間距元件 (Separator, Spacer)](#分隔與間距元件)
   - [輸入控制項 (Entry, Textarea, Number, Slider)](#輸入控制項)
   - [開關與單複選 (Switch, Checkbox, Radio, Select, MultiSelect, CheckBoxGroup)](#開關與單複選)
   - [進階控制元件 (Button, FilePicker, ColorPicker, Rating, Search, Progress, Spinner)](#進階控制元件)
6. [資料展示與視覺互動模組 (ezgui.datawidgets)](#6-資料展示與視覺互動模組-ezguidatawidgets)
   - [Table (現代資料表格)](#table)
   - [ListBox (列表選擇框)](#listbox)
   - [TreeView (階層樹狀目錄)](#treeview)
   - [Image (本機與快取圖像)](#image)
   - [Canvas (向量幾何畫布)](#canvas)
7. [對話框與通知系統 (ezgui.dialogs)](#7-對話框與通知系統-ezguidialogs)
   - [alert, confirm, prompt, choice](#標準模態對話框)
   - [toast (輕量浮動通知)](#toast)
   - [form_dialog (動態表單視窗)](#form_dialog)
   - [open_file, save_as (檔案選擇器)](#檔案選擇對話框)

---

## 1. 套件總覽與全域導出

使用者可直接透過頂層套件匯入所有常用類別與函式：
```python
from ezgui import (
    App, Page, View, Row, Col, Grid, Card, Form, Fieldset, Details, Tabs,
    Heading, Paragraph, Label, Code, Link, Separator, Spacer, Badge, Banner,
    Entry, Textarea, Number, Slider, Switch, Checkbox, Radio, Select,
    MultiSelect, CheckBoxGroup, Button, FilePicker, ColorPicker, Rating, Search,
    Progress, Spinner, Table, ListBox, TreeView, Image, Canvas,
    alert, confirm, prompt, choice, toast, form_dialog, open_file, save_as,
)
```

---

## 2. 核心應用模組 (ezgui.app)

### `App`
應用程式主視窗實例，管理全域事件迴圈、主題樣式、雙向資料字典與非同步任務佇列。

#### 建構子參數
```python
App(
    title: str = "ezGUI 應用程式",
    size: tuple[int, int] = (900, 650),
    min_size: tuple[int, int] = (600, 450),
    resizable: tuple[bool, bool] = (True, True),
    theme: str = "light",
    high_dpi: bool = True,
    icon: str | None = None,
)
```
- `title` (*str*)：視窗頂部標題文字。
- `size` (*tuple[int, int]*)：初始視窗寬度與高度（以像素為單位）。
- `min_size` (*tuple[int, int]*)：允許使用者縮放的最小寬度與高度。
- `resizable` (*tuple[bool, bool]*)：是否允許橫向與縱向調整視窗大小。
- `theme` (*str*)：介面色彩主題，可選 `"light"`（淺色）、`"dark"`（深色）或 `"auto"`（跟隨系統）。
- `high_dpi` (*bool*)：是否啟用高解析度 (High-DPI) 螢幕縮放支援。
- `icon` (*str | None*)：視窗圖示路徑 (.ico 或 .png)。

#### 公開屬性
- `app.values` (*ValuesDict*)：響應式雙向資料字典，讀取或寫入將自動同步介面欄位。
- `app.root` (*tk.Tk*)：底層 Tkinter 主視窗實例（進階使用者使用）。
- `app.theme_mode` (*str*)：當前主題設定字串。
- `app.theme` (*dict*)：當前生效之色票字典（包含 bg, fg, primary, border 等色碼）。

#### 主要方法
- `app.run()` -> `None`
  啟動應用程式主迴圈。視窗將自動居中顯示於螢幕中央。
- `app.set_theme(mode: str)` -> `None`
  即時切換介面主題。支援 `"light"`, `"dark"`, `"auto"`。
- `app.run_task(worker_fn: Callable[[], Any], on_finish: Callable[[Any], None] | None = None)` -> `threading.Thread`
  在背景執行緒中安全執行耗時操作，避免阻塞 UI 介面。
- `app.call_soon(callback: Callable[[], Any])` -> `None`
  將回呼函式排入主執行緒事件幫浦，確保執行緒安全的 UI 更新。
- `app.close()` -> `None`
  優雅關閉視窗並終止主事件迴圈。

---

### `Page`
獨立的多頁面檢視容器，可配合路由或切換功能建置多畫面應用。

```python
Page(name: str, title: str = "", padding: int = 12)
```

---

### `enable_high_dpi`
```python
enable_high_dpi() -> None
```
自動向 Windows/Linux 作業系統宣告 DPI 感知度，防止在高解析度 4K 螢幕上產生字體模糊。

---

## 3. 核心基礎模組 (ezgui.core)

### `ValuesDict`
繼承自 `dict` 的雙向資料連動代理字典。

- **讀取值**：`app.values["username"]`
  若底層元件已向代理註冊，會即時從該元件讀取最新值。
- **寫入值**：`app.values["username"] = "新數值"`
  將值寫入字典的同時，會自動觸發對應元件的 `set_value()`，將介面更新至最新狀態。

---

### `Component` 與 `ComponentMixin`
所有 ezGUI 視覺元件之抽象基底類別。

#### 生命週期與通用方法
- `component.get_value()` -> `Any`
  取得該元件當前的資料值。
- `component.set_value(value: Any)` -> `None`
  設定該元件的資料值並更新外觀。
- `component.set_enabled(enabled: bool)` -> `None`
  切換元件之可用/禁用 (disabled) 狀態。
- `component.set_visible(visible: bool)` -> `None`
  動態顯示或隱藏該元件。
- `component.apply_theme(theme: dict)` -> `None`
  在主題切換時由框架自動呼叫，重新套用主題色票。

---

### 色彩與無障礙演算法
- `contrast_ratio(hex1: str, hex2: str) -> float`
  依據 W3C WCAG 2.1 規範計算兩色之間的相對亮度對比度比率 (1.0 至 21.0)。
- `readable_fg(bg_hex: str) -> str`
  自動計算最易讀的前景文字色彩。若背景偏深則回傳高對比白色 (`#f8fafc`)，否則回傳深灰黑色 (`#0f172a`)，確保符合 WCAG 2.1 AA (≥ 4.5:1) 標準。

---

## 4. 排版容器模組 (ezgui.containers)

所有容器均原生實作 Python `with` 上下文管理器協議。

### `View`
提供垂直捲動功能的頂層或區域視圖。
```python
View(
    scrollable: bool = True,
    padding: int | tuple[int, int] = 12,
    expand: bool = True,
)
```
- `scrollable` (*bool*)：當內容高度超出螢幕時，是否自動出現平滑滾動條。
- `padding` (*int | tuple*)：內部邊距（像素）。

---

### `Row`
水平橫向排列容器，子元件由左向右依序並排。
```python
Row(
    align: str = "center",  # 可選 "start", "center", "end", "stretch"
    padding: int | tuple[int, int] = 0,
    gap: int = 8,
    expand: bool = False,
)
```

---

### `Col`
垂直直向分欄容器，子元件由上至下依序排列。
```python
Col(
    align: str = "stretch",
    padding: int | tuple[int, int] = 0,
    gap: int = 8,
    expand: bool = False,
)
```

---

### `Grid`
自動計算均寬的格狀網格排版容器。
```python
Grid(
    cols: int = 2,
    gap: int = 8,
    padding: int = 0,
    expand: bool = True,
)
```
- `cols` (*int*)：每橫列容納的網格欄位數。

---

### `Card`
現代化卡片容器，內建圓角、精緻外框與陰影色調。
```python
Card(
    padding: int = 16,
    margin: int = 8,
    border: bool = True,
    expand: bool = False,
)
```

---

### `Form`
表單驗證專用容器，提供自動欄位完整性檢查。
```python
Form(name: str = "form", padding: int = 0)
```
- **方法**：
  - `form.validate() -> tuple[bool, str]`
    檢查內部所有標記為 `required=True` 的輸入元件。若所有必填欄位均有數值，回傳 `(True, "")`；若有缺漏，回傳 `(False, "錯誤原因說明")`。

---

### `Fieldset`
帶有外圍框線與標題文字的分組群組框。
```python
Fieldset(title: str, padding: int = 12)
```

---

### `Details`
可折疊與展開的手風琴收合面板。
```python
Details(title: str, open: bool = False, padding: int = 8)
```
- `open` (*bool*)：預設是否展開。使用者可點擊標題按鈕動態切換收合狀態。

---

### `Tabs`
多分頁導覽標籤容器。
```python
with Tabs() as tabs:
    with tabs.tab("分頁 1"):
        Label("分頁 1 內容")
    with tabs.tab("分頁 2"):
        Label("分頁 2 內容")
```

---

## 5. 表單與基礎元件模組 (ezgui.widgets)

### 文字與提示元件

#### `Heading`
階層標題文字。
```python
Heading(text: str, level: int = 1, align: str = "left")
```
- `level` (*int*)：1 至 6，數字越小字級越大。

#### `Paragraph`
多行文字段落，支援自動換行。
```python
Paragraph(text: str, color: str | None = None)
```

#### `Label`
單行文字標籤。
```python
Label(text: str, bold: bool = False, color: str | None = None)
```

#### `Code`
等寬程式碼展示區塊。
```python
Code(code: str, language: str = "python", height: int = 6)
```
- `set_value(code: str)`：動態刷新程式碼字串。

#### `Link`
可點擊超連結，點擊後調用預設瀏覽器開啟 URL。
```python
Link(text: str, url: str)
```

#### `Badge`
小型資訊膠囊徽章。
```python
Badge(text: str, variant: str = "default")
# variant 可選: "default", "primary", "success", "warning", "danger", "info"
```

#### `Banner`
整行警示提示橫幅。
```python
Banner(text: str, variant: str = "info")
```

---

### 分隔與間距元件

- `Separator(orient: str = "horizontal")`：水平或垂直細格線。
- `Spacer()`：彈性自適應彈簧空白，將後續元件推至版面最底或最右側。

---

### 輸入控制項

#### `Entry`
單行文字輸入框，支援 placeholder、密碼遮罩與必填驗證。
```python
Entry(
    label: str = "",
    name: str | None = None,
    value: str = "",
    placeholder: str = "",
    password: bool = False,
    required: bool = False,
    on_change: Callable | None = None,
    expand: bool = False,
)
```

#### `Textarea`
多行文字輸入區塊。
```python
Textarea(
    label: str = "",
    name: str | None = None,
    value: str = "",
    height: int = 4,
    required: bool = False,
    on_change: Callable | None = None,
)
```

#### `Number`
數值調節步進器 (Spinbox)。
```python
Number(
    label: str = "",
    name: str | None = None,
    value: int | float = 0,
    min_val: int | float = 0,
    max_val: int | float = 100,
    step: int | float = 1,
    on_change: Callable | None = None,
)
```

#### `Slider`
即時拖曳數值滑桿（基於 ttk.Scale 實作）。
```python
Slider(
    label: str = "",
    name: str | None = None,
    value: float = 50,
    min_val: float = 0,
    max_val: float = 100,
    step: float = 1,
    show_value: bool = True,
    on_change: Callable | None = None,
    expand: bool = False,
)
```

---

### 開關與單複選

#### `Switch`
現代化撥動開關（回傳 True / False）。
```python
Switch(label: str = "", name: str | None = None, value: bool = False, on_change: Callable | None = None)
```

#### `Checkbox`
傳統核取方塊。
```python
Checkbox(label: str = "", name: str | None = None, value: bool = False, on_change: Callable | None = None)
```

#### `Radio`
單選鈕按鈕組。
```python
Radio(label: str = "", name: str | None = None, options: list[str] = [], value: str = "", on_change: Callable | None = None)
```

#### `Select`
下拉式單選選單。
```python
Select(label: str = "", name: str | None = None, options: list[str] = [], value: str = "", on_change: Callable | None = None, expand: bool = False)
```

#### `MultiSelect`
清單式多選控制項（回傳所選字串之 `list[str]`）。
```python
MultiSelect(label: str = "", name: str | None = None, options: list[str] = [], value: list[str] = [], height: int = 4, on_change: Callable | None = None)
```

---

### 進階控制元件

#### `Button`
通用操作按鈕，支援樣式、尺寸與非同步載入狀態。
```python
Button(
    text: str,
    variant: str = "primary",  # 可選 "primary", "secondary", "success", "danger", "ghost"
    size: str = "normal",      # 可選 "small", "normal", "large"
    disabled: bool = False,
    on_click: Callable | None = None,
)
```
- `set_loading(loading: bool)`：切換至載入狀態。載入時按鈕文字自動替換為旋轉載入圖示並暫時禁用點擊，防止使用者重複觸發。

#### `Search`
具備即時搜尋與清除按鈕的搜尋框。
```python
Search(
    placeholder: str = "搜尋...",
    name: str | None = None,
    on_search: Callable[[str], None] | None = None,
    on_change: Callable[[str], None] | None = None,
    expand: bool = False,
)
```

#### `Progress`
進度條指示器。
```python
Progress(value: float = 0, max_val: float = 100, show_label: bool = False, expand: bool = True)
```
- `set_value(val: float)`：更新當前進度。

#### `Spinner`
動態旋轉載入指示圖示。
```python
Spinner(size: int = 24)
```

#### `FilePicker`
整合檔案選擇對話框的文字路徑輸入欄位。
```python
FilePicker(label: str = "", name: str | None = None, mode: str = "open", filetypes: list = [], expand: bool = True)
```

#### `ColorPicker`
色碼選擇按鈕（點擊後開啟系統調色盤）。
```python
ColorPicker(label: str = "", name: str | None = None, value: str = "#2563eb")
```

#### `Rating`
互動式星級評分控制項。
```python
Rating(label: str = "", name: str | None = None, max_stars: int = 5, value: int = 5)
```

---

## 6. 資料展示與視覺互動模組 (ezgui.datawidgets)

### `Table`
現代資料表格，支援欄位標頭點擊升降排序 (▲/▼)、即時搜尋篩選與資料列點擊事件。

```python
Table(
    headers: list[str],
    rows: list[list[Any]] = [],
    striped: bool = True,
    hover: bool = True,
    height: int = 8,
    on_select: Callable[[list[Any] | None], None] | None = None,
)
```
#### 方法與屬性
- `filter(keyword: str) -> None`
  即時搜尋篩選所有欄位。若字串為空則還原全部資料。
- `set_rows(rows: list[list[Any]]) -> None`
  批次替換整張表格資料。
- `add_row(row: list[Any]) -> None`
  在表格末尾追加單列資料。
- `remove_row(index: int) -> None`
  刪除指定索引列。
- `selected_index` (*int | None*)：當前選取列索引。
- `selected_row` (*list[Any] | None*)：當前選取列內容資料清單。

---

### `ListBox`
單選或多選清單框。
```python
ListBox(
    items: list[str] = [],
    select_mode: str = "browse",  # 可選 "browse" (單選) 或 "multiple" / "extended" (複選)
    height: int = 6,
    on_select: Callable | None = None,
    expand: bool = False,
)
```

---

### `TreeView`
階層式資料樹狀圖。
```python
TreeView(
    columns: list[str] = [],
    select_mode: str = "browse",
    height: int = 8,
    on_select: Callable | None = None,
    expand: bool = True,
)
```
- `insert(parent: str, text: str, values: list = [], open: bool = False) -> str`
  插入樹狀節點並回傳節點唯一 ID。

---

### `Image`
本機影像載入與快取展示元件。
```python
Image(
    source: str | None = None,
    size: tuple[int, int] = (200, 200),
    alt: str = "圖像預覽",
)
```
- `set_image(path: str)`：動態載入新路徑圖片。

---

### `Canvas`
向量幾何繪圖畫布。
```python
Canvas(width: int = 300, height: int = 200, bg: str = "#ffffff")
```
- `draw_rect(x1, y1, x2, y2, fill, outline, width)`：繪製矩形。
- `draw_circle(x, y, radius, fill, outline, width)`：繪製正圓。
- `draw_line(x1, y1, x2, y2, fill, width)`：繪製直線。
- `draw_text(x, y, text, fill, font)`：繪製文字。
- `clear()`：清空所有畫布圖形。

---

## 7. 對話框與通知系統 (ezgui.dialogs)

### 標準模態對話框

#### `alert(title: str, message: str, icon: str = "info") -> None`
彈出提示對話框。

#### `confirm(title: str, message: str, icon: str = "warning") -> bool`
彈出詢問對話框，回傳使用者是否點擊「確認」(`True` 或 `False`)。

#### `prompt(title: str, message: str, default: str = "") -> str | None`
彈出文字輸入對話框，回傳輸入之字串（若取消則回傳 `None`）。

#### `choice(title: str, message: str, options: list[str], default: str = "") -> str | None`
彈出單選下拉對話框，回傳選取選項。

---

### `toast`
在視窗右下角平滑淡入非模態提示通知，不打斷使用者當前操作。
```python
toast(
    message: str,
    variant: str = "info",    # 可選 "info", "success", "warning", "danger"
    duration: float = 3.0,    # 停留秒數
)
```

---

### `form_dialog`
根據結構綱要字典，動態建立並彈出收集資料之對話視窗。
```python
form_dialog(title: str, schema: dict[str, dict]) -> dict[str, Any] | None
```
#### 呼叫範例：
```python
schema = {
    "host": {"label": "伺服器位址", "type": "entry", "default": "192.168.1.1"},
    "port": {"label": "通訊埠", "type": "number", "default": 3306},
    "ssl":  {"label": "啟用加密", "type": "checkbox", "default": True},
}
result = form_dialog("資料庫配置", schema)
# 若點擊確認，回傳: {"host": "192.168.1.1", "port": 3306, "ssl": True}
# 若點擊取消，回傳 None
```

---

### 檔案選擇對話框
- `open_file(title="開啟檔案", filetypes=[("文字檔", "*.txt"), ("所有檔案", "*.*")]) -> str`
  開啟作業系統原生檔案開啟視窗，回傳選取的檔案路徑字串。
- `save_as(title="儲存檔案", default_ext=".csv", filetypes=[...]) -> str`
  開啟作業系統原生另存新檔視窗，回傳儲存目標路徑字串。

---

© 2026 ezGUI Team. Released under the MIT License.
