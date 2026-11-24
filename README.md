# 🚀 ezGUI 3.0 Next-Gen 使用者完整教學手冊

> **專為初學者與現代 Python 開發者打造：HTML 標籤風格語法、宣告式 `with` 排版、雙向響應式資料綁定、零外部依賴、純標準庫驅動的現代 GUI 框架。**

---

## 📖 目錄

1. [為什麼選擇 ezGUI 3.0？](#-為什麼選擇-ezgui-30)
2. [環境準備與快速啟動](#-環境準備與快速啟動)
3. [30 秒極速新手村：第一個視窗](#-30-秒極速新手村第一個視窗)
4. [HTML 標籤風格開發指南](#-html-標籤風格開發指南)
5. [核心架構心法](#-核心架構心法)
   - [5.1 宣告式 `with` 容器作用域堆疊](#51-宣告式-with-容器作用域堆疊)
   - [5.2 響應式雙向資料綁定 `app.values` 與 `app.bind()`](#52-響應式雙向資料綁定-appvalues-與-appbind)
   - [5.3 智慧事件處理器 (`call_handler`)](#53-智慧事件處理器-call_handler)
   - [5.4 通用元件控制與樣式系統 (`style` / 排版參數)](#54-通用元件控制與樣式系統-style--排版參數)
6. [排版容器全指南 (Containers)](#-排版容器全指南-containers)
7. [多頁面路由與頂部導覽列 (Page & Navbar)](#-多頁面路由與頂部導覽列-page--navbar)
8. [全套 26 款基礎與表單元件大全 (Widgets)](#-全套-26-款基礎與表單元件大全-widgets)
9. [專業資料展示與視覺互動 (Data & Visual)](#-專業資料展示與視覺互動-data--visual)
10. [對話框與浮動通知系統 (Dialogs & Toast)](#-對話框與浮動通知系統-dialogs--toast)
11. [多執行緒背景任務與生命週期管理](#-多執行緒背景任務與生命週期管理)
12. [主題系統、自訂色票與跨平台無障礙設計](#-主題系統自訂色票與跨平台無障礙設計)
13. [常見問題與打包指南 (FAQ)](#-常見問題與打包指南-faq)

> 📘 需要查閱每個類別、方法、參數簽名與回傳型別的完整規格，請參閱 [**API.md（完整 API 規格參考手冊）**](API.md)。

---

## 💡 為什麼選擇 ezGUI 3.0？

| 特色維度 | 傳統 Tkinter | ezGUI 3.0 Next-Gen |
| :--- | :--- | :--- |
| **外部依賴** | 內建 | **零外部依賴（純 Python 標準庫）** |
| **寫法風格** | 手動傳 `master`、手動算 `row`/`column`/`pack` | **HTML 標籤風格（`app.h1()`、`app.p()`、`app.div()`、`app.input()`）+ `with` 階層縮排** |
| **資料綁定** | 手動宣告 `StringVar()` / `IntVar()` 並綁定 trace | **雙向響應式字典 `app.values["欄位名"]` + `app.bind()`** |
| **多頁面切換** | 需自行管理多個 Frame 顯示與隱藏 | **內建 `app.page()`、`app.navbar()`、`app.go()` 路由與滾動頁** |
| **主題與可讀性** | 90 年代灰底、macOS 原生按鈕忽略底色造成白字看不清 | **淺色／深色／自動／自訂色票秒切換 + WCAG 2.1 AA 對比演算法 + macOS `FlatButton` 高對比按鈕** |
| **背景耗時工作** | 需手寫 `threading` + `queue` + `root.after` | **內建 `app.run_task()` 與 `app.call_soon()` 執行緒安全任務幫浦** |
| **進階資料元件** | 需手刻排序與過濾邏輯 | **`app.table()` 內建表頭點擊升降序 (▲/▼)、斑馬紋與關鍵字過濾** |

---

## 🛠️ 環境準備與快速啟動

ezGUI 3.0 完全基於 Python 標準庫 `tkinter` 與 `ttk` 建構，**無需安裝任何第三方套件**（若需在 `Image` 元件載入 JPG/WebP 圖片，可選擇性安裝 `Pillow`）。

- **Windows / macOS**：官方 Python 安裝包已內建 `tkinter`，直接執行即可。
- **Linux (Ubuntu / Debian)**：若系統未預裝 `tkinter`，請執行：
  ```bash
  sudo apt update && sudo apt install python3-tk
  ```

### 執行內建全功能旗艦範例
```bash
python3 Demo.py
```
`Demo.py` 內含 5 大分頁，完整示範所有容器、表單控制項、表格／樹狀圖／畫布、對話框、Toast 與多執行緒任務。

---

## ⚡ 30 秒極速新手村：第一個視窗

建立 `hello.py` 並貼上以下程式碼：

```python
# -*- coding: utf-8 -*-
from ezgui import App

# 1. 建立應用程式主視窗
app = App(title="我的第一個 ezGUI 程式", width=460, height=280, theme="auto")

# 2. 使用 HTML 標籤風格與 with 上下文組織畫面
with app.card("歡迎來到 ezGUI 3.0", subtitle="純 Python 標準庫現代化 GUI"):
    app.h3("快速體驗雙向資料綁定")
    app.input("user_name", label="您的名字", default="新手夥伴", placeholder="請輸入名字")
    app.hr()

    def on_greet():
        name = app.values["user_name"]
        app.toast(f"你好，{name}！歡迎使用 ezGUI 3.0！", "success")

    with app.row():
        app.button("打招呼 🎉", kind="primary", onclick=on_greet)
        app.button("切換深色", kind="secondary", onclick=lambda: app.set_theme("dark"))
        app.button("切換淺色", kind="ghost", onclick=lambda: app.set_theme("light"))

# 3. 置中並啟動主事件迴圈
app.run()
```

執行：
```bash
python3 hello.py
```

---

## 🌐 HTML 標籤風格開發指南

ezGUI 3.0 最大的設計亮點之一，就是將介面元件與版面容器全面設計為 **HTML 語意標籤風格的工廠方法**。

所有容器（`App`、`Page`、`Div`、`Row`、`Col`、`Grid`、`Card`、`Form`、`Fieldset`、`Tabs` 的每個分頁、`Details`）皆繼承自 `View`，因此**在任何層級都可以用一模一樣的 HTML 風格方法建立元件**，搭配 Python 的 `with` 語法，寫出來的程式碼結構幾乎與 HTML DOM 樹 1:1 對應！

### HTML 標籤 ↔ ezGUI 方法完整對照表

#### 1. 標題、文字與裝飾
| HTML 標籤 | ezGUI 語法 | 對應類別 | 說明 |
| :--- | :--- | :--- | :--- |
| `<h1>` ~ `<h6>` | `app.h1()`、`app.h2()`、`app.h3()`、`app.h4()`、`app.h5()`、`app.h6()`、`app.heading(..., level=1)` | `Heading` | 1～6 級階層標題（24pt～11pt 粗體） |
| `<p>` | `app.p("...")`、`app.text("...")` | `Paragraph` | 自動換行段落文字 |
| `<span>` / `<label>` | `app.label("...")` | `Label` | 單行純文字標籤 |
| `<pre><code>` | `app.code("...")` | `Code` | 等寬字型唯讀程式碼展示區塊 |
| `<a href="...">` | `app.link("文字", url="https://...", onclick=...)` | `Link` | 可點擊超連結（開啟瀏覽器或觸發回呼） |
| `<hr>` | `app.hr()` | `Separator` | 水平分隔細線（在 `Row` 內還會自動換行） |
| `<br>` | `app.br(height=8)` | `Spacer` | 垂直空白間隔（在 `Row` 內會強制換行） |
| Badge / Alert | `app.badge("...", kind="success")`、`app.banner("...", kind="info")` | `Badge` / `Banner` | 彩色小標籤與可關閉頂端提示橫幅 |

#### 2. 表單與輸入控制項
| HTML 標籤 | ezGUI 語法 | 對應類別 | 說明 |
| :--- | :--- | :--- | :--- |
| `<input type="text">` | `app.input("name", label=..., placeholder=..., required=True)` | `Entry` | 單行文字輸入框（支援覆蓋式 placeholder） |
| `<input type="password">` | `app.password("pwd", label=..., placeholder=...)` | `Entry` | 密碼遮罩輸入框（顯示 `*`） |
| `<textarea>` | `app.textarea("bio", label=..., height=5)` | `Textarea` | 含垂直捲軸的多行文字輸入區 |
| `<input type="number">` | `app.number("qty", minimum=0, maximum=100, step=1, integer=True)` | `Number` | 數字微調輸入框（Spinbox） |
| `<input type="range">` | `app.slider("vol", ...)` / `app.range("vol", ...)` | `Slider` | 可拖曳互動滑桿（含即時數值標籤） |
| `<progress>` | `app.progress("prog", value=0, maximum=100)` | `Progress` | 確定進度條（另有 `app.spinner()` 忙碌動畫） |
| `<input type="checkbox">` | `app.checkbox("agree", text="同意條款", checked=False)` | `Checkbox` | 單一核取方塊（另有 `app.switch()` 開關與 `app.checkbox_group()` 多選群組） |
| `<input type="radio">` | `app.radio("freq", choices=[...], vertical=True)` | `Radio` | 單選按鈕群組 |
| `<select>` | `app.select("lang", choices=[...], default=...)` | `Select` | 下拉式單選清單（Combobox） |
| `<select multiple>` | `app.multiselect("tags", choices=[...], default=[...])` | `MultiSelect` | 多選清單框（回傳 `tuple[str, ...]`） |
| `<button>` | `app.button("送出", kind="primary", onclick=...)` | `Button` | 語意按鈕（支援 `set_loading()`） |
| `<input type="file">` | `app.file("cfg", mode="open")` | `FilePicker` | 檔案／資料夾選取器（`open`/`save`/`folder`） |
| `<input type="color">` | `app.color("accent", default="#2563eb")` | `ColorPicker` | 系統調色盤選取按鈕 |
| `<input type="search">` | `app.search("q", placeholder="搜尋...", on_search=...)` | `Search` | 輸入框＋搜尋按鈕組合 |
| 星等評分 | `app.rating("score", value=5, maximum=5)` | `Rating` | 互動式 ★／☆ 星等評分 |

#### 3. 版面容器與資料展示
| HTML 標籤 | ezGUI 語法 | 對應類別 | 說明 |
| :--- | :--- | :--- | :--- |
| `<div>` | `with app.div(style={"padding": 10}):` | `Div` | 通用區塊容器 |
| `<form>` | `with app.form("my_form", on_submit=...) as f:` | `Form` | 表單容器（內建 `validate()`、`values`、`submit()`） |
| `<fieldset><legend>` | `with app.fieldset("標題"):` / `with app.group("標題"):` | `Fieldset` / `Group` | 帶外框與標題的分組框 |
| `<details><summary>` | `with app.details("展開說明", open_=False):` | `Details` | 可折疊展開面板 |
| Flexbox Row / Col | `with app.row():`、`with app.col():` | `Row` / `Col` | 水平排列與垂直分欄容器 |
| CSS Grid | `with app.grid(cols=3):` | `Grid` | 等寬網格排版容器 |
| Card / Tabs | `with app.card("標題"):`、`with app.tabs() as tabs:` | `Card` / `Tabs` | 現代卡片與多分頁導覽容器 |
| `<table>` | `app.table(headers=[...], rows=[...])` | `Table` | 支援排序、篩選與斑馬紋的資料表格 |
| `<img>` | `app.image(path="logo.jpg", width=240, height=160)` | `Image` | 圖片展示（PNG/GIF 原生，安裝 Pillow 支援 JPG/WebP） |
| `<canvas>` | `app.canvas(width=320, height=200)` | `Canvas` | 向量幾何繪圖畫布 |
| 清單 / 樹狀目錄 | `app.list(items=[...])`、`app.tree()` | `ListBox` / `TreeView` | 清單框與階層樹狀檢視 |

### HTML 風格實戰對照範例

```python
from ezgui import App

app = App("HTML 風格表單示範", width=560, height=520)

with app.div(style={"padding": 12}):
    app.h2("會員註冊")
    app.p("使用熟悉的 HTML 標籤語意，就能快速完成桌面應用介面。")
    app.hr()

    with app.form("register", on_submit=lambda vals: app.alert("提交成功", str(vals))) as f:
        with app.fieldset("基本帳號資訊"):
            app.input("username", label="帳號", placeholder="請輸入帳號", required=True)
            app.password("pwd", label="密碼", placeholder="至少 8 碼")
            app.range("age", label="年齡", default=25, minimum=18, maximum=80)
            app.select("role", choices=["工程師", "設計師", "產品經理"], label="職位")
            app.textarea("bio", label="簡介", height=3)

        with app.details("進階通知設定", open_=False):
            app.checkbox("newsletter", text="訂閱電子報", checked=True)
            app.color("theme_color", label="個人代表色", default="#2563eb")

        app.br(6)
        f.submit("註冊帳號")

app.run()
```

---

## 🧠 核心架構心法

### 5.1 宣告式 `with` 容器作用域堆疊

`App` 內部維護一個容器堆疊 `_container_stack`。每當進入 `with app.xxx():` 時，該容器會自動成為 `app.active_view`；區塊內所有呼叫 `app.xxx()` 建立的元件都會自動歸屬到最內層容器，離開 `with` 後自動恢復外層作用域。

您也可以直接對容器變數呼叫工廠方法（兩種寫法完全等價）：
```python
# 寫法 1：使用 app.xxx()（自動進入當前 with 容器，最推薦）
with app.card("設定"):
    with app.row():
        app.button("儲存", kind="primary")
        app.button("取消", kind="secondary")

# 寫法 2：直接對容器物件呼叫方法
with app.row() as r:
    r.button("按鈕 A")
    r.br(8)        # 在 Row 內強制換行
    r.button("按鈕 B（新的一列）")
```

### 5.2 響應式雙向資料綁定 `app.values` 與 `app.bind()`

所有指定 `name="欄位名"` 的表單元件都會自動登錄到 `app.values`（型別為 `ValuesDict`）：

```python
# 1. 讀取目前值（兩種方式皆可）
name = app.values["username"]
name = app.value("username", default="訪客")

# 2. 寫入值 -> 介面元件自動即時更新並觸發變更事件
app.values["username"] = "王小明"
app.set_value("volume", 80)

# 3. 取得乾淨資料快照（普通 dict 副本）
data = app.values.snapshot()

# 4. 監聽特定欄位變更
app.bind("volume", lambda v: app.status(f"目前音量：{v}%"))

# 5. 僅監聽一次（觸發後自動解除）
app.bind("username", lambda v: app.toast(f"首次輸入：{v}"), once=True)

# 6. 解除監聽
app.unbind("volume")   # 解除該欄位所有監聽
app.unbind()           # 解除全部欄位監聽
```

> 提示：`del app.values["username"]` 不只會從字典刪除鍵值，也會自動銷毀對應的介面元件。

### 5.3 智慧事件處理器 (`call_handler`)

ezGUI 所有事件回呼（`onclick`、`on_change`、`on_select`、`app.bind`、`on_submit` 等）皆透過 `call_handler()` 動態檢查參數簽名，**不會因為少寫參數而拋出 `TypeError`**：

```python
# 不接收參數
app.button("點我", onclick=lambda: print("clicked"))

# 接收元件實例（Button 的 click 事件傳入 component 本身）
app.button("點我", onclick=lambda btn: btn.set_loading(True))

# 接收新數值（輸入元件的 on_change 傳入新值）
inp = app.input("q")
inp.on_change(lambda val: print("目前輸入：", val))

# 帶預設值的參數不會被覆蓋
def log_val(val, tag="[LOG]"):
    print(tag, val)
inp.on_change(log_val)
```

### 5.4 通用元件控制與樣式系統 (`style` / 排版參數)

#### 所有元件共通控制方法（`ComponentMixin` & `Component`）
每個元件都支援鏈式呼叫：
- **顯示／隱藏**：`comp.hide()`、`comp.show()`（會自動記住原本的 `pack`/`grid` 排版設定並完整還原）
- **啟用／停用／唯讀**：`comp.enable()`、`comp.disable()`、`comp.readonly(True)`、讀取 `comp.enabled`
- **輸入焦點**：`comp.focus()`
- **統一讀寫值**：`comp.get()` / `comp.set(val)`（別名 `get_value()` / `set_value()` 與屬性 `comp.value`）
- **註冊事件**：`comp.on_change(fn)`、`comp.on_click(fn)`、`comp.on_select(fn)`

#### `style` 字典與排版關鍵字參數
建立任何元件或容器時，都可以傳入 `style={...}` 與排版參數：
```python
app.label(
    "強調文字",
    style={
        "fg": "#dc2626",       # 文字顏色
        "bg": "#fef2f2",       # 背景顏色（若只設 bg 未設 fg，會自動套用 readable_fg）
        "size": 14,            # 字體大小
        "bold": True,          # 粗體
        "italic": False,       # 斜體
        "underline": False,    # 底線
        "family": "PingFang TC",  # 指定字型家族
        "padding": (12, 8),    # 容器內距（Container 專用）
    },
    padx=8, pady=4, fill="x", expand=True, anchor="w",
)
```

---

## 📦 排版容器全指南 (Containers)

| 容器工廠方法 | 類別 | 核心特性與專屬方法 |
| :--- | :--- | :--- |
| `app.div(name, style)` | `Div` | 通用區塊容器，支援 `style={"padding": ...}`、`clear()` |
| `app.row(name)` | `Row` | 水平由左向右排列；提供 `row.br(height=8)` 換行、`row.hr()` 分隔線換行 |
| `app.col(name)` | `Col` | 垂直由上向下堆疊 |
| `app.grid(cols=2, name)` | `Grid` | 自動依 `cols` 計算格狀座標；子元件也可傳 `row=`, `col=`, `columnspan=`, `rowspan=`, `sticky=` 手動定位 |
| `app.card(title, subtitle, name)` | `Card` | 現代化卡片外框（自帶 14px 內距、邊框、選配標題／副標題與分隔線） |
| `app.form(name, on_submit)` | `Form` | 表單容器；提供 `form.values`、`form.validate()`（回傳 `(bool, list[str])`）、`form.submit(text, onclick, validate=True)` |
| `app.fieldset(title, name)` / `app.group(...)` | `Fieldset` | 帶外框與標題文字的群組框（底層 `tk.LabelFrame`） |
| `app.tabs(name)` | `Tabs` | 多分頁容器；`tabs.tab(title, name=None, scrollable=True)` 建立可捲動分頁，`tabs.select(title_or_name)` 切換分頁 |
| `app.details(summary, text, name, open_=False)` | `Details` | 可折疊展開面板；提供 `details.toggle()` 程式切換開合 |

### 進階 Grid 與 Form 範例
```python
with app.grid(cols=3):
    with app.card("指標 A"):
        app.h3("1,280")
    with app.card("指標 B"):
        app.h3("24 ms")
    with app.card("指標 C"):
        app.h3("99.9%")

with app.form("order_form") as f:
    app.input("customer", label="客戶名稱", required=True)
    app.number("amount", label="數量", default=1, minimum=1, maximum=99, integer=True)
    # 按下時自動呼叫 f.validate()，通過後將 f.values 傳給 onclick
    f.submit("送出訂單", onclick=lambda data: app.toast(f"收到訂單：{data}", "success"))
```

---

## 🧭 多頁面路由與頂部導覽列 (Page & Navbar)

ezGUI 內建完整的單視窗多頁面切換機制，每個 `Page` 預設支援自動捲軸與滑鼠滾輪滾動：

```python
from ezgui import App

app = App(title="多頁面系統", width=720, height=520)

# 1. 建立多個頁面（預設已有 "main" 頁面）
home = app.page("main", title="🏠 首頁", scrollable=True)
settings = app.page("settings", title="⚙️ 系統設定", scrollable=True)
about = app.page("about", title="ℹ️ 關於", scrollable=False)

# 2. 自動依據所有已建立頁面生成頂部導覽列
app.navbar()
# 也可自訂導覽順序與名稱：app.navbar({"首頁": "main", "設定": "settings"})

# 3. 填入各頁面內容
with home:
    app.h2("歡迎回來")
    app.button("前往設定頁", onclick=lambda: app.go("settings"))

with settings:
    app.h2("偏好設定")
    app.switch("dark_mode", text="深色模式")
    app.button("回到頂端", kind="ghost", onclick=lambda: settings.to_top())

with about:
    app.h2("關於本軟體")
    app.p("使用 ezGUI 3.0 打造。")

app.go("main")
app.run()
```

---

## 🎛️ 全套 26 款基礎與表單元件大全 (Widgets)

### 1. 文字、程式碼與裝飾（9 款）
```python
app.h1("一級標題")                    # 另有 h2 ~ h6 與 app.heading("文字", level=2)
app.p("自動換行的長段落文字...")       # wraplength 預設 560，別名 app.text()
app.label("單行狀態文字")
app.code("print('Hello ezGUI')", height=4)
app.link("開啟 Python 官網", url="https://www.python.org")
app.hr()                             # 水平分隔線 Separator
app.br(12)                           # 12px 垂直間距 Spacer
app.badge("v3.0.0", kind="success")  # kind: primary, info, success, warning, danger, default
app.banner("系統維護通知", kind="warning", closable=True)
```

### 2. 文字與數值輸入（4 款）
```python
app.input("user", label="帳號", placeholder="請輸入帳號", default="", required=True, width=24)
app.password("pwd", label="密碼", placeholder="請輸入密碼")
app.textarea("note", label="備註", default="", height=5, width=40)
app.number("retry", label="重試次數", default=3, minimum=1, maximum=10, step=1, integer=True)
app.slider("volume", label="音量", default=75, minimum=0, maximum=100, step=1, show_value=True)
# app.range(...) 是 app.slider(...) 的 HTML 風格別名
```

### 3. 開關、核取與單複選（6 款）
```python
app.checkbox("agree", text="我同意服務條款", checked=True)
app.switch("notify", text="桌面通知", checked=True, on_text="開啟", off_text="關閉")
app.radio("freq", choices=["即時", "每日", "每週"], default="即時", label="通知頻率", vertical=False)
sel = app.select("lang", choices=["繁體中文", "English", "日本語"], default="繁體中文", label="語言")
sel.set_choices(["繁體中文", "English"])  # 可動態更新選項清單
app.multiselect("skills", choices=["Python", "SQL", "Docker"], default=["Python"], label="技能", height=4)
app.checkbox_group("days", choices=["週一", "週二", "週三"], default=["週一"], label="排程日", vertical=False)
```

### 4. 按鈕、選擇器、搜尋與狀態指示（7 款）
```python
# 按鈕 kind 支援: "primary", "secondary", "success", "warning", "danger", "ghost", "default"
btn = app.button("儲存設定", kind="primary", onclick=lambda: app.toast("已儲存", "success"))
btn.set_loading(True, "儲存中...")   # 鎖定按鈕並改字
btn.set_loading(False)              # 恢復原本文字與可點擊狀態

app.file("cfg", mode="open", label="設定檔")      # mode: "open" | "save" | "folder"
app.color("accent", default="#2563eb", label="強調色")
app.rating("stars", value=4, maximum=5, label="滿意度")
app.search("keyword", placeholder="輸入關鍵字...", on_search=lambda q: app.toast(f"搜尋：{q}"))

prog = app.progress("dl", value=30, maximum=100, label="下載進度")
prog.set(80)

spin = app.spinner(label="連線中...", auto_start=True)
spin.stop()  # 停止旋轉動畫；spin.start() 重新啟動
```

---

## 📊 專業資料展示與視覺互動 (Data & Visual)

### 1. 資料表格 (`app.table`)
內建**表頭點擊升降排序 (▲/▼)**（智慧辨識數字與字串）、**雙色斑馬紋**、**即時關鍵字篩選**與**選取列事件**：

```python
tbl = app.table(
    name="employees",
    headers=["編號", "姓名", "部門", "薪資"],
    rows=[
        ["E01", "陳志明", "資訊部", 115000],
        ["E02", "林雅芬", "產品部", 98000],
    ],
    stripe=True,
    sortable=True,
    selectmode="browse",   # "browse" 單選 或 "extended" 多選
    height=8,
)

tbl.add_row(["E03", "黃家豪", "資訊部", 82000])
tbl.filter("資訊部")            # 即時篩選；傳入 "" 還原全部
tbl.sort_by("薪資")             # 程式觸發排序
row_dict = tbl.get()            # 單選回傳 dict | None；多選回傳 list[dict]
selected = tbl.selected_rows()  # 固定回傳 list[dict]
tbl.on_select(lambda t: print("目前選中：", t.get()))
```

### 2. 清單框 (`app.list`) 與樹狀目錄 (`app.tree`)
```python
lb = app.list("tasks", items=["任務 A", "任務 B", "任務 C"], multiple=False, height=6)
lb.on_select(lambda comp: print("選取：", comp.get()))
lb.set_items(["新任務 1", "新任務 2"])

tree = app.tree("files", height=8)
root_id = tree.add("專案根目錄")
pkg_id = tree.add("ezgui/", parent=root_id)
tree.add("core.py", parent=pkg_id)
tree.on_select(lambda t: print("選取節點：", t.get()))
```

### 3. 圖片 (`app.image`) 與向量畫布 (`app.canvas`)
```python
# 圖片展示（支援 PNG/GIF；若環境已安裝 Pillow，可支援 JPG/WebP 與自動縮放）
img = app.image(path="logo.jpg", width=320, height=200, alt="專案標誌")
img.set("other.png")  # 動態更換圖片

# 向量畫布（同時支援簡短別名與 draw_* 別名）
cv = app.canvas(width=340, height=180, bg="#f8fafc")
cv.rect(20, 20, 120, 100, fill="#dbeafe", outline="#2563eb", width=2)
cv.circle(220, 80, 45, fill="#fef3c7", outline="#f59e0b")
cv.line(20, 150, 320, 150, color="#64748b", width=2)
cv.text(170, 165, "ezGUI Canvas", color="#0f172a", size=10)
# cv.clear() 清空畫布
```

---

## 💬 對話框與浮動通知系統 (Dialogs & Toast)

所有對話框皆可透過 `app.xxx(...)`（自動綁定主視窗為父視窗並套用當前主題）或直接 `from ezgui import ...` 獨立呼叫：

```python
# 1. 提示框
app.alert("系統通知", "資料已成功同步！")

# 2. 確認框 -> True / False
if app.confirm("確認刪除", "此操作無法復原，確定繼續？", yes_text="刪除", no_text="取消"):
    app.toast("已刪除項目", "warning")

# 3. 文字輸入框 -> str | None（支援 password=True）
nick = app.prompt("設定暱稱", "請輸入稱呼：", default="開發者")

# 4. 單選清單框 -> str | None
region = app.choice("選擇節點", "請選擇伺服器：", options=["台灣", "日本", "美國"], default="台灣")

# 5. 右下角浮動通知（非阻塞，variant: "info" | "success" | "warning" | "danger"）
app.toast("設定已儲存", "success", title="完成", duration=2500)

# 6. 動態表單彈窗 -> dict | None
res = app.form_dialog("新增伺服器", {
    "host": {"label": "主機位址", "default": "127.0.0.1"},
    "port": {"label": "埠號", "default": "8080"},
    "pass": {"label": "密碼", "type": "password"},
})

# 7. 原生檔案開啟與另存新檔
path = app.open_file(title="開啟檔案", multiple=False, filetypes=[("Python", "*.py")])
save_path = app.save_as(title="另存新檔", default="report.csv", default_ext=".csv", content="a,b\n1,2\n")
```

---

## ⚡ 多執行緒背景任務與生命週期管理

GUI 程式絕不可在主執行緒直接執行 `time.sleep()`、網路請求或大檔案讀寫。請使用 `app.run_task()` 與 `app.call_soon()`：

```python
import time
from ezgui import App

app = App("背景任務示範", width=460, height=240)
lbl = app.label("狀態：就緒")
prog = app.progress(value=0, maximum=100)

def worker():
    for i in range(1, 101):
        time.sleep(0.03)
        # 透過 call_soon 將 UI 更新安全派送回主執行緒
        app.call_soon(lambda v=i: (prog.set(v), lbl.set(f"進度：{v}%")))
    return "共處理 100 筆資料"

def start():
    btn.set_loading(True, "運算中...")
    app.run_task(
        worker,
        on_done=lambda result: (btn.set_loading(False), lbl.set(result), app.toast(result, "success")),
        on_error=lambda exc: (btn.set_loading(False), app.alert("任務失敗", str(exc))),
    )

btn = app.button("🚀 啟動背景運算", kind="primary", onclick=start)

# 註冊全域錯誤監聽與視窗關閉回呼
app.on_error(lambda exc: app.toast(f"發生錯誤：{exc}", "danger"))
app.on_close(lambda a: print("應用程式即將關閉，執行清理工作..."))

app.run()
```

---

## 🎨 主題系統、自訂色票與跨平台無障礙設計

### 1. 內建主題與自訂主題
```python
app.set_theme("light")  # 淺色主題 (Tailwind Slate 色系)
app.set_theme("dark")   # 深色主題
app.set_theme("auto")   # 自動偵測 macOS / Windows / Linux 系統亮暗模式

# 也可傳入自訂色票字典（未指定的鍵會以 light 主題補齊）
app.set_theme({
    "primary": "#7c3aed",
    "primary_fg": "#ffffff",
    "bg": "#faf5ff",
})
```

### 2. WCAG 2.1 AA 高對比演算法與 macOS 專屬最佳化
- 內建 `contrast_ratio(c1, c2)` 與 `readable_fg(bg)`，自動計算相對亮度確保文字對比清晰。
- **macOS 跨平台高對比按鈕 (`FlatButton`)**：macOS 原生 Aqua `tk.Button` 會忽略 `bg` 設定但套用 `fg`，容易造成白字配白底看不清。ezGUI 透過 `create_button()` 在 macOS 上自動採用 `FlatButton`，完整支援自訂底色、主題邊框、懸停／按下回饋、鍵盤操作與即時主題切換；在 Windows／Linux 上則維持原生 `tk.Button`。

---

## ❓ 常見問題與打包指南 (FAQ)

### Q1：支援 `with App(...) as app:` 嗎？
支援。離開 `with` 區塊時會自動呼叫 `app.close()`（適用於自動化測試或腳本化建立視窗）。

### Q2：為什麼在背景執行緒直接呼叫 `lbl.set(...)` 會出錯？
Tkinter 嚴禁在非主執行緒觸碰 UI。請改用 `app.call_soon(lbl.set, "新文字")` 或交給 `app.run_task(..., on_done=...)`。

### Q3：如何啟用全螢幕、狀態列或視窗居中？
```python
app.status("就緒 | 連線正常")  # 更新底部狀態列
app.title("新視窗標題")        # 動態變更標題
app.center()                  # 視窗置中
app.fullscreen(True)          # 切換全螢幕
```

### Q4：如何使用 PyInstaller 打包成獨立執行檔？
```bash
pyinstaller --noconsole --onefile Demo.py
```
由於 ezGUI 為純 Python 標準庫實作、零外部依賴，打包體積輕巧且啟動迅速。

---

**ezGUI 3.0 Next-Gen —— 讓 Python GUI 開發回歸純粹、直覺與愉悅！**
