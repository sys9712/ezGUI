# 🚀 ezGUI 3.0 Next-Gen 使用者完整教學手冊

> **專為初學者與現代 Python 開發者打造：極致簡單、穩定好用、零外部依賴、純標準庫驅動的現代 GUI 框架。**

---

## 📖 目錄

1. [為什麼選擇 ezGUI 3.0？](#-為什麼選擇-ezgui-30)
2. [核心特色亮點](#-核心特色亮點)
3. [快速安裝與環境準備](#-快速安裝與環境準備)
4. [30 秒極速新手村：第一個視窗](#-30-秒極速新手村第一個視窗)
5. [核心架構心法](#-核心架構心法)
   - 5.1 [宣告式 `with` 容器排版](#51-宣告式-with-容器排版)
   - 5.2 [響應式雙向資料綁定 `app.values`](#52-響應式雙向資料綁定-appvalues)
   - 5.3 [智慧事件處理器機制](#53-智慧事件處理器機制)
6. [排版容器全指南 (Containers)](#-排版容器全指南-containers)
7. [常用元件大全 (Widgets)](#-常用元件大全-widgets)
8. [專業資料展示與圖形 (Data & Visual)](#-專業資料展示與圖形-data--visual)
9. [全套對話框與浮動通知 (Dialogs & Toast)](#-全套對話框與浮動通知-dialogs--toast)
10. [多執行緒背景任務處理 (不再介面凍結)](#-多執行緒背景任務處理-不再介面凍結)
11. [主題系統與無障礙高對比色彩](#-主題系統與無障礙高對比色彩)
12. [常見問題與踩坑指南 (FAQ)](#-常見問題與踩坑指南-faq)

---

## 💡 為什麼選擇 ezGUI 3.0？

在 Python 開發圖形介面 (GUI) 時，初學者常常面臨三大痛苦：
1. **Tkinter 太過古老繁瑣**：需要手動計算 `row`、`column`、`sticky`、`pack`，按鈕點擊後取值還要宣告 `StringVar()`，程式碼冗長且極易出錯。
2. **PyQt / PySide 太過龐大笨重**：安裝體積動輒幾百 MB，授權條款複雜，打包成 `.exe` 或分發非常困難。
3. **介面容易卡死**：初學者一旦在按鈕事件中寫了下載檔案或密集迴圈，整個視窗就變成「未回應 (白屏)」。

**ezGUI 3.0 就是為了解決這一切而誕生的！**
- **零依賴**：完全基於 Python 內建的 `tkinter`，無需 `pip install` 龐大外部套件，安裝 Python 即可直接運行。
- **超直覺 `with` 語法**：不需要傳遞繁瑣的 `parent`，巢狀排版如同搭積木般自然清楚。
- **雙向資料綁定**：表單取值、改值只要讀寫 `app.values["欄位名"]`，告別繁瑣的 `get()` 與 `set()`。
- **開箱即用的現代質感**：內建淺色、深色與自動主題，採用 WCAG 2.1 AA 國際標準演算法，文字永遠清晰好讀。
- **新手友善的背景任務**：內建 `app.run_task()`，一鍵將繁重運算移至背景執行緒，介面永遠保持流暢回應。

---

## ✨ 核心特色亮點

| 特色功能 | 傳統 Tkinter | ezGUI 3.0 Next-Gen |
| :--- | :--- | :--- |
| **外部依賴** | 內建 | **零外部依賴 (純 Python 標準庫)** |
| **容器排版** | `pack(fill=..., expand=...)`, 手動算座標 | **`with Row():` / `with Col():` 宣告式直覺排版** |
| **資料取值** | 手動建立 `tk.StringVar()`, `var.get()` | **字典雙向綁定 `app.values['name']`** |
| **主題外觀** | 90 年代老舊灰底灰鍵 | **現代扁平圓角風格、淺色/深色/自動秒切換** |
| **文字易讀性** | 手動設定，常發生黑底黑字破圖 | **WCAG 2.1 AA 自動計算最高對比度前景色** |
| **長耗時任務** | 需手動寫 `threading` 與 `root.after()` 佇列 | **一行 `app.run_task(worker)` 安全非同步派送** |
| **現代表格** | 手動維護 `ttk.Treeview` 欄位與排序 | **內建標頭點擊升降排序 (▲/▼) 與即時文字篩選** |

---

## 🛠️ 快速安裝與環境準備

ezGUI 3.0 採用純標準庫編寫，**無需安裝任何第三方龐大函式庫**。

### Linux (Ubuntu / Debian / Mint)
一般情況下 Python 已自帶 tkinter；若尚未安裝，在終端機輸入：
```bash
sudo apt update
sudo apt install python3-tk
```

### Windows & macOS
官方 Python 安裝包預設已內建 tkinter，無需進行任何額外安裝！

---

## ⚡ 30 秒極速新手村：第一個視窗

建立一個名為 `hello.py` 的檔案，貼上以下程式碼：

```python
# -*- coding: utf-8 -*-
from ezgui import App, Card, Heading, Entry, Button, toast

# 1. 建立應用程式主實例
app = App(title="我的第一個 ezGUI 程式", size=(400, 260))

# 2. 使用 Card 卡片容器包裝元件
with Card(padding=20):
    Heading("歡迎來到 ezGUI 3.0！", level=3)
    
    # 建立一個輸入框，指定 name="user_name"
    Entry(label="請輸入您的名字：", name="user_name", value="新手夥伴")
    
    # 點擊按鈕後觸發的回呼函式
    def on_greet():
        name = app.values["user_name"]
        toast(f"你好，{name}！歡迎探索 Python GUI 的美妙世界！", variant="success")
        
    # 建立按鈕並綁定點擊事件
    Button("向我打招呼 🎉", variant="primary", on_click=on_greet)

# 3. 啟動視窗迴圈
app.run()
```

執行它：
```bash
python3 hello.py
```
視窗隨即呈現在眼前！恭喜您已經學會了 ezGUI 3.0 最核心的基本骨架！

---

## 🧠 核心架構心法

### 5.1 宣告式 `with` 容器排版

ezGUI 採用 Python 的上下文管理器 (`with`)。在 `with 容器:` 區塊內建立的任何元件，都會**自動成為該容器的子元件**。

```python
with Card():               # 建立外層卡片
    with Row():            # 建立水平並排容器
        Button("左按鈕")
        Button("右按鈕")
```
> **優勢**：再也不用手動傳遞 `parent=parent_frame`，階層一目了然，隨時搬移程式碼區塊也不會出錯！

---

### 5.2 響應式雙向資料綁定 `app.values`

在 ezGUI 中，任何具有 `name` 屬性的輸入元件，都會自動登錄在 `app.values` 字典中。

- **取得介面數值**：
  ```python
  user_email = app.values["email"]
  ```
- **動態更新介面數值**：
  ```python
  # 只要賦值給字典，介面上的輸入框會立即同步更新！
  app.values["email"] = "new_address@example.com"
  ```

---

### 5.3 智慧事件處理器機制

ezGUI 3.0 的事件回呼函式（如按鈕的 `on_click` 或輸入框的 `on_change`）支援靈活的參數簽名：
```python
# 1. 不接任何參數
def handle_click():
    print("按鈕被點擊了")

# 2. 接單一數值/事件參數
def handle_change(value):
    print("輸入內容變更為：", value)

# 兩種形式都能直接綁定，框架會智慧檢測參數數量自動調度！
Button("按鈕", on_click=handle_click)
Entry("輸入", on_change=handle_change)
```

---

## 📦 排版容器全指南 (Containers)

| 容器名稱 | 語法範例 | 主要特色與用途 |
| :--- | :--- | :--- |
| **`View`** | `with View(scrollable=True):` | 主視窗滾動容器，內容超出時自動出現滾動條。 |
| **`Row`** | `with Row(align="center"):` | 水平橫向排列，子元件由左至右並排。 |
| **`Col`** | `with Col(expand=True):` | 垂直縱向分欄，子元件由上至下堆疊。 |
| **`Grid`** | `with Grid(cols=3):` | 格狀網格，自動將子元件均分排列為 3 欄。 |
| **`Card`** | `with Card(padding=16):` | 現代風格卡片外框，自帶柔和邊框與留白。 |
| **`Form`** | `with Form(name="my_form") as f:` | 表單容器，支援 `f.validate()` 自動檢查必填欄位。 |
| **`Fieldset`**| `with Fieldset("系統設定"):` | 帶外框與標題的分組框。 |
| **`Details`** | `with Details("進階選項", open=False):` | 可點擊標題平滑折疊或展開的面板。 |
| **`Tabs`** | `with Tabs() as tabs:` | 多分頁導覽標籤頁。 |

### 網格 Grid 排版實例：
```python
with Grid(cols=2, padding=10):
    with Card():
        Label("卡片 1")
    with Card():
        Label("卡片 2")
```

---

## 🎛️ 常用元件大全 (Widgets)

ezGUI 3.0 內建超過 24 款現代輸入與展示元件：

### 1. 文字與標題
- `Heading("主標題", level=1)` (支援 1~6 級標題大小)
- `Paragraph("長篇說明文字段落...")`
- `Label("一般標籤文字")`
- `Code("print('Hello')", language="python")` (等寬程式碼展示塊)
- `Link("點擊開啟網頁", url="https://python.org")`

### 2. 按鈕與徽章
- `Button("儲存", variant="primary", size="normal", on_click=...)`
  - `variant` 樣式可選：`"primary"`, `"secondary"`, `"success"`, `"danger"`, `"ghost"`
  - `btn.set_loading(True)`：支援載入中 Spinner 動畫與自動防連點禁用！
- `Badge("狀態：啟用中", variant="success")`
- `Banner("注意：伺服器維護中", variant="warning")`

### 3. 表單輸入元件
- `Entry(label="姓名", name="username", placeholder="請輸入姓名", required=True)`
- `Entry(label="密碼", name="password", password=True)`
- `Textarea(label="自我介紹", name="bio", height=4)`
- `Number(label="數量", name="qty", min_val=1, max_val=100, value=1)`
- `Slider(label="音量", name="vol", min_val=0, max_val=100, step=1, show_value=True)`
- `Switch(label="啟用通知", name="notify", value=True)`
- `Checkbox(label="同意條款", name="agree", value=False)`
- `Radio(label="性別", name="gender", options=["男", "女", "其他"], value="男")`
- `Select(label="縣市", name="city", options=["台北", "台中", "高雄"])`
- `MultiSelect(label="專長", name="skills", options=["Python", "C++", "Go"])`
- `FilePicker(label="選取檔案", name="file", mode="open")`
- `ColorPicker(label="色彩", name="theme_color", value="#3b82f6")`
- `Rating(label="評分", name="stars", max_stars=5, value=5)`
- `Search(label="搜尋", placeholder="輸入關鍵字...", on_search=...)`

---

## 📊 專業資料展示與圖形 (Data & Visual)

### 1. 資料表格 (Table) - 支援升降序與即時篩選
Table 內建點擊表頭自動升降排序（▲/▼）與高效率字串比對過濾：

```python
# 建立表格
headers = ["編號", "姓名", "職稱", "薪資"]
rows = [
    ["001", "陳小華", "工程師", "80,000"],
    ["002", "李大明", "產品經理", "95,000"],
]
tbl = Table(headers=headers, rows=rows, striped=True, height=6)

# 即時搜尋過濾
tbl.filter("工程師")  # 立即只顯示包含「工程師」的資料列

# 取得選取列
idx = tbl.selected_index
row = tbl.selected_row
```

### 2. 樹狀階層目錄 (TreeView)
```python
tree = TreeView(columns=["大小", "類型"], height=6)
root = tree.insert("", "專案根目錄", values=["--", "目錄"], open=True)
tree.insert(root, "main.py", values=["4 KB", "原始碼"])
tree.on_select(lambda node: print("選中：", node["text"]))
```

### 3. 向量畫布 (Canvas)
```python
canvas = Canvas(width=400, height=200, bg="#ffffff")
canvas.draw_rect(10, 10, 100, 80, fill="#3b82f6")
canvas.draw_circle(200, 60, 40, fill="#ef4444")
canvas.draw_text(150, 150, "向量文字繪圖", fill="#1e293b")
```

---

## 💬 全套對話框與浮動通知 (Dialogs & Toast)

無需任何繁瑣的視窗建立程式碼，直接呼叫對應函式即可彈出對話框：

```python
from ezgui import alert, confirm, prompt, choice, toast, form_dialog, open_file, save_as

# 1. 訊息提示框
alert("提示", "操作已成功完成！", icon="info")

# 2. 確認詢問框 (回傳 True / False)
if confirm("確認", "確定要刪除此檔案嗎？", icon="warning"):
    print("使用者確認刪除")

# 3. 文字輸入框 (回傳字串或 None)
name = prompt("設定暱稱", "請輸入你的稱呼：", default="開發者")

# 4. 下拉選單框 (回傳選擇的字串)
city = choice("居住地", "請選擇你的城市：", options=["台北", "新竹", "台中", "台南", "高雄"])

# 5. 右下角平滑淡入 Toast 通知 (不會中斷使用者操作)
toast("資料已自動儲存", variant="success")  # 可選: info, success, warning, danger

# 6. 動態表單彈窗 (一次收集多欄位)
schema = {
    "host": {"label": "伺服器 IP", "type": "entry", "default": "127.0.0.1"},
    "port": {"label": "連接埠", "type": "number", "default": 8080},
    "ssl":  {"label": "啟用 SSL", "type": "checkbox", "default": True},
}
result = form_dialog("設定網路伺服器", schema)
# result 會是一個字典，如: {"host": "127.0.0.1", "port": 8080, "ssl": True}

# 7. 原生檔案選擇
file_path = open_file(title="開啟資料檔案", filetypes=[("JSON", "*.json")])
save_path = save_as(title="另存報表", default_ext=".csv")
```

---

## ⚡ 多執行緒背景任務處理 (不再介面凍結)

GUI 程式的致命問題是：如果在主執行緒執行 `time.sleep()`、檔案下載或密集運算，視窗會立即「未回應」。

ezGUI 3.0 內建**跨執行緒安全的任務幫浦**，只要使用 `app.run_task(worker)`，就能輕鬆在背景運算，同時安全地更新介面！

### 完整範例：
```python
import time
from ezgui import App, Card, Button, Progress, Label, toast

app = App(title="背景多執行緒任務示範", size=(400, 220))

with Card(padding=20):
    lbl = Label("準備就緒...")
    prog = Progress(value=0, max_val=100, show_label=True)
    
    def my_heavy_task():
        """這個函式在背景執行緒中運行，不會卡死介面！"""
        for i in range(1, 101):
            time.sleep(0.03)  # 模擬耗時運算
            # 使用 app.call_soon 將 UI 更新排入主事件迴圈
            app.call_soon(lambda v=i: [
                prog.set_value(v),
                lbl.set_text(f"已完成：{v}%")
            ])
            
        def on_done():
            btn.set_loading(False)
            lbl.set_text("任務圓滿完成！")
            toast("背景任務執行成功！", "success")
            
        app.call_soon(on_done)
        
    def on_click():
        btn.set_loading(True)  # 按鈕顯示旋轉圖示並鎖定防連點
        app.run_task(my_heavy_task)

    btn = Button("🚀 啟動耗時任務", variant="primary", on_click=on_click)

app.run()
```

---

## 🎨 主題系統與無障礙高對比色彩

ezGUI 內建三種主題風格：
- `"light"`：清新典雅的淺色風格
- `"dark"`：專注沈浸的深色暗黑風格
- `"auto"`：自動跟隨作業系統深淺偏好

### 即時切換主題：
```python
app.set_theme("dark")   # 即時變更為深色主題
app.set_theme("light")  # 即時變更為淺色主題
```

### WCAG 2.1 AA 自動計算色彩對比
傳統介面開發者最常遇到的破圖問題是：把按鈕背景設成藍色，文字卻依然是黑色，導致完全看不清楚。
ezGUI 底層整合了符合 W3C WCAG 2.1 規範的相對亮度演算法：
- 自動計算背景色的亮度比率。
- 若背景色偏深，文字自動採用純白；若背景色偏淺，文字自動採用深黑。
- 永遠確保對比度高於 4.5:1，讓視力不佳或色弱使用者也能輕鬆閱讀！

---

## ❓ 常見問題與踩坑指南 (FAQ)

### Q1：如何執行全功能旗艦範例？
直接在專案根目錄執行：
```bash
python3 Demo.py
```
這份範例包含了 5 大分頁、覆蓋所有元件、所有對話框與執行緒展示，是最好的實作參考教材！

### Q2：為什麼點擊按鈕後修改變數，畫面沒有改變？
請記得使用 `app.values["欄位名"] = 新數值`。
若只是修改一般 Python 局部變數，框架無法察覺變更。賦值給 `app.values` 才會觸發雙向響應更新。

### Q3：可以在背景執行緒直接操作按鈕或標籤嗎？
在任何 GUI 框架（包括 Tkinter, Qt, WPF）中，跨執行緒直接操作 UI 元件都有可能導致隨機崩潰或執行緒鎖死。
請務必使用 `app.call_soon(函式)`，ezGUI 會在主事件迴圈的下一個週期安全地套用您的變更！

### Q4：我想在打包成單一 exe 時包含 ezGUI，該怎麼做？
使用 PyInstaller 打包即可：
```bash
pyinstaller --noconsole --onefile Demo.py
```
因為 ezGUI 是純 Python 標準庫編寫，打包出的體積極小（通常小於 10 MB），啟動毫秒級秒開！

---

**ezGUI 3.0 Next-Gen —— 讓 Python GUI 開發回歸純粹、簡單與愉悅！**
