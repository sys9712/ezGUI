# -*- coding: utf-8 -*-
"""
===============================================================================
ezGUI 3.0 Next-Gen 全功能綜合展示旗艦範例 (Demo.py)
===============================================================================
【設計哲學與核心思路】
ezGUI 3.0 是一個專為「簡單、穩定、現代、易維護」而生的純 Python 標準庫 GUI 框架。
本範例作為最權威、最完整的教學展示，覆蓋了 ezGUI 3.0 的所有功能特性：

1. 現代版面排版系統 (Layout & Containers):
   - 徹底捨棄傳統 Tkinter 繁瑣的 pack/grid 座標運算與手動 parent 傳遞。
   - 使用極致優雅的 Python `with` 上下文管理器建立元件階層結構。
   - 提供 View, Row, Col, Grid, Card, Form, Fieldset, Details, Tabs 等強大容器。

2. 智慧雙向響應式資料綁定 (Reactive Data Binding):
   - 透過 `app.values["欄位名"]` 實現 UI 與資料的雙向自動同步。
   - 修改字典數值，介面自動刷新；使用者在介面輸入，字典自動更新。

3. 全套現代表單元件 (24+ Controls):
   - Input (含提示詞 placeholder、必填驗證)、Password (密碼遮罩)、Textarea、
     Number、Slider、Switch、Checkbox、Radio、Select、MultiSelect、
     CheckBoxGroup、FilePicker、ColorPicker、Rating、Search 等一應俱全。
   - 內建 Form 必填驗證 (form.validate())，一鍵完成資料校驗。

4. 專業級資料展示與互動 (Data & Visualizations):
   - Table: 支援欄位標頭點擊升降排序 (▲/▼)、即時搜尋過濾 (tbl.filter)、列選取連動。
   - TreeView: 支援階層式目錄樹狀結構、展開與折疊、節點選取。
   - ListBox, Image (本機圖像快取與顯示), Canvas (動態向量繪圖與互動)。

5. 現代主題系統與無障礙設計 (Themes & WCAG 2.1 AA):
   - 內建淺色 (Light)、深色 (Dark) 與跟隨系統 (Auto) 三種主題，平滑秒級切換。
   - 基於相對亮度與 WCAG 2.1 AA 演算法，自動計算文字前景色，確保極佳易讀性。

6. 執行緒安全非同步背景工作 (Async & Thread Safety):
   - 提供 `app.run_task(worker_func)`，在不凍結 UI 介面的前提下執行重度耗時任務。
   - 搭配 Button.set_loading()、Progress 進度條與動態 Spinner，帶來極致流暢的使用者體驗。

7. 完整模態與非模態對話框 (Dialogs & Toast):
   - alert, confirm, prompt, choice, form_dialog, open_file, save_as 與平滑淡入 Toast。
===============================================================================
"""

import os
import sys
import time

# 確保當前目錄位於 Python 搜尋路徑首位，以便優先載入本地 ezgui 套件
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

# 從 ezgui 匯入 App 與獨立對話框函式
from ezgui import App, toast, alert, confirm, prompt, choice, form_dialog, open_file, save_as


def create_demo_app() -> App:
    """
    建立並配置 ezGUI 3.0 全功能旗艦示範應用程式。
    
    【架構思路】
    應用程式的主入口點採用現代視窗屬性配置：
    - title: 視窗標題
    - width, height: 預設寬高 (1120x820)，提供寬敞舒適的操作介面
    - min_size: 最小限制尺寸，防止排版破圖
    - theme: 預設主題 (可設為 'light', 'dark', 'auto')
    - high_dpi: 啟用高解析度螢幕縮放支援
    """
    app = App(
        title="ezGUI 3.0 Next-Gen 全功能旗艦展示",
        width=1120,
        height=820,
        min_size=(900, 650),
        theme="light",
        high_dpi=True,
    )

    # -------------------------------------------------------------------------
    # 頂部應用程式導覽橫幅 (Top App Header)
    # -------------------------------------------------------------------------
    # 使用 app.card 作為頂部外框，搭配內部 app.row 進行水平橫向佈局
    with app.card():
        with app.row():
            # 左側：主標題與版本徽章
            app.h2("ezGUI 3.0 Next-Gen")
            app.badge("v3.0.0 正式旗艦版", kind="success")
            app.badge("純 Python 標準庫", kind="info")
            app.badge("WCAG 2.1 AA 無障礙", kind="default")
            
            # 右側：主題快速切換功能
            def on_theme_change(mode: str) -> None:
                # 呼叫 app.set_theme 即時無縫重繪全視窗所有元件
                app.set_theme(mode)
                app.toast(f"已切換至「{mode}」主題風格", "info")

            app.button("☀️ 淺色", kind="ghost",
                       onclick=lambda: on_theme_change("light"))
            app.button("🌙 深色", kind="ghost",
                       onclick=lambda: on_theme_change("dark"))
            app.button("💻 自動", kind="ghost",
                       onclick=lambda: on_theme_change("auto"))

    # -------------------------------------------------------------------------
    # 核心分頁導覽系統 (Main Tabs Navigation)
    # -------------------------------------------------------------------------
    # tabs 容器會自動管理分頁按鈕與對應內容區域的顯示切換
    with app.tabs() as tabs:

        # =====================================================================
        # 分頁 1：【基礎排版與容器 Layout & Containers】
        # =====================================================================
        with tabs.tab("基礎排版與容器"):
            # 區塊說明標題與引言
            app.h3("容器排版系統 (Layout System)")
            app.p(
                "ezGUI 3.0 徹底淘汰了舊式 Tkinter 令人困惑的 row/column/grid/pack 手工坐標定位。\n"
                "透過簡潔、宣告式的 Python `with` 語法，您可以像搭積木一樣隨心所欲地組織現代化介面。"
            )
            app.hr()

            # --- 示範 1：水平排列 Row 與 垂直分欄 Col ---
            with app.fieldset("1. 水平排列 (Row) 與 垂直分欄 (Col)"):
                app.p("Row 容器讓子元件由左至右自動排列；Col 容器則由上至下垂直堆疊。")
                
                with app.row():
                    app.button("預設按鈕 (Primary)", kind="primary")
                    app.button("次要按鈕 (Secondary)", kind="secondary")
                    app.button("成功按鈕 (Success)", kind="success")
                    app.button("危險按鈕 (Danger)", kind="danger")
                    app.button("幽靈按鈕 (Ghost)", kind="ghost")
                
                # 示範在 Row 內嵌套 Col
                with app.row():
                    with app.col():
                        with app.card("左欄 (Col 1)"):
                            app.p("這是一個被放置在 Col 內的卡片，排版整潔一致。")
                            app.button("操作 A", kind="secondary")
                    with app.col():
                        with app.card("右欄 (Col 2)"):
                            app.p("左右兩欄完美分欄，無需計算百分比。")
                            app.button("操作 B", kind="secondary")

            # --- 示範 2：格狀網格排版 Grid ---
            with app.fieldset("2. 響應式等寬網格排版 (Grid)"):
                app.p("Grid 容器支援以固定欄數 (cols) 自動排列子元素，各網格儲存格寬度均等。")
                with app.grid(cols=3):
                    with app.card("指標 A"):
                        app.label("活躍使用者：1,280")
                        app.badge("+12.5%", kind="success")
                    with app.card("指標 B"):
                        app.label("伺服器延遲：24 ms")
                        app.badge("優異", kind="info")
                    with app.card("指標 C"):
                        app.label("磁碟使用率：86%")
                        app.badge("注意", kind="warning")

            # --- 示範 3：可折疊面板 Details ---
            with app.fieldset("3. 可折疊展開面板 (Details)"):
                app.p("點擊面板標題可平滑展開或折疊詳細內容，非常適合隱藏進階選項或長文本說明。")
                
                with app.details("點擊展開查看「進階伺服器網路配置」說明", open_=False):
                    with app.card():
                        app.label("協定設定：TCP / HTTP/2")
                        app.label("保持連線超時：60 秒")
                        app.label("最大連線數限制：10,000 連線")
                        app.code("listen 8080;\nproxy_pass http://backend;\nkeepalive_timeout 65;")

            # --- 示範 4：裝飾與提示元件 ---
            with app.fieldset("4. 裝飾、提示與警示橫幅 (Badges & Banners)"):
                app.banner("系統提示：ezGUI 3.0 已全面啟用 WCAG 2.1 AA 高對比演算法，所有文字清晰易讀！",
                           kind="info")
                app.banner("警告：請勿在主執行緒執行 time.sleep() 等阻塞函式，請改用 app.run_task()。",
                           kind="warning")
                
                with app.row():
                    app.label("文字連結示範：")
                    app.link("前往 ezGUI 專案首頁", "https://github.com/example/ezGUI")
                    app.label("｜ 行內程式碼：")
                    app.code("app.run()")

        # =====================================================================
        # 分頁 2：【表單與輸入元件 Forms & Controls】
        # =====================================================================
        with tabs.tab("表單與輸入元件"):
            app.h3("表單控制項與資料雙向連動 (Forms & Controls)")
            app.p(
                "ezGUI 內建 24 種常用輸入控制項。只要指定 name='欄位名'，\n"
                "元件便會自動與 `app.values` 進行即時雙向連動！"
            )
            app.hr()

            # 使用 Form 容器包裹表單欄位，Form 支援表單驗證功能
            with app.form("user_profile_form") as user_form:
                
                # 基本文字輸入區
                with app.fieldset("文字與密碼輸入 (Input & Textarea)"):
                    with app.row():
                        app.input(
                            "username",
                            label="使用者姓名",
                            default="王小明",
                            placeholder="請輸入真實姓名",
                            required=True,
                        )
                        app.input(
                            "email",
                            label="電子郵件",
                            default="ming@example.com",
                            placeholder="name@domain.com",
                            required=True,
                        )
                    
                    with app.row():
                        app.password(
                            "password",
                            label="登入密碼",
                            placeholder="請輸入 8 碼以上密碼",
                        )
                        app.search(
                            "keyword",
                            placeholder="輸入關鍵字並按 Enter 或點擊搜尋",
                            on_search=lambda text: app.toast(f"正在搜尋：{text}", "info"),
                        )
                    
                    app.textarea(
                        "bio",
                        label="個人自我簡介 (多行文字輸入)",
                        default="熱愛 Python 開發，專注於簡潔且直覺的使用者體驗。",
                        height=3,
                    )

                # 數值與滑桿區
                with app.fieldset("數值調節與滑桿連動 (Number & Slider)"):
                    app.p("Slider 與 Number 皆綁定至 app.values，拖曳時雙向即時連動：")
                    with app.row():
                        app.slider(
                            "volume",
                            label="音量控制 (Slider)",
                            default=75,
                            min=0,
                            max=100,
                            step=1,
                        )
                        app.number(
                            "retry_count",
                            label="重試次數 (Number)",
                            default=3,
                            min=1,
                            max=10,
                            step=1,
                        )

                # 選擇與開關區
                with app.fieldset("開關、核取方塊與單複選 (Switch, Checkbox, Select)"):
                    with app.row():
                        app.switch(
                            "enable_notifications",
                            text="啟用即時桌面通知",
                            checked=True,
                        )
                        app.checkbox(
                            "agree_terms",
                            text="我已詳細閱讀並同意服務條款",
                            checked=True,
                        )
                    
                    app.hr()

                    with app.row():
                        app.radio(
                            "notify_frequency",
                            choices=["即時發送", "每日彙總", "每週報告"],
                            label="通知發送頻率 (Radio)",
                            default="即時發送",
                        )
                        app.select(
                            "ui_lang",
                            choices=["繁體中文", "English", "日本語", "Deutsch"],
                            label="偏好介面語言 (Select)",
                            default="繁體中文",
                        )
                        app.multiselect(
                            "interests",
                            choices=["人工智慧", "GUI 設計", "網路爬蟲", "後端架構", "資料科學"],
                            label="感興趣的領域 (MultiSelect)",
                            default=["GUI 設計", "人工智慧"],
                        )

                # 進階選擇器
                with app.fieldset("進階選擇器 (File, Color, Rating)"):
                    with app.row():
                        app.file(
                            "config_file",
                            label="上傳設定檔 (FilePicker)",
                            mode="open",
                        )
                        app.color(
                            "accent_color",
                            label="主題強調色 (ColorPicker)",
                            default="#2563eb",
                        )
                        app.rating(
                            "user_rating",
                            label="滿意度評分 (Rating)",
                            value=5,
                            maximum=5,
                        )

                # 即時資料觀察器
                with app.fieldset("app.values 雙向連動資料即時檢視（打字或拉動滑桿即刻動態連動）"):
                    preview_code = app.code(
                        "# 當前 app.values 雙向連動字典內容即時狀態：\n" +
                        "\n".join([f"{k} = {repr(v)}" for k, v in app.values.items()
                                  if not k.startswith("_")]),
                        language="python"
                    )

                def update_live_preview(*_):
                    text = (
                        "# 【即時雙向響應】當前 app.values 內部狀態：\n" +
                        "\n".join([f"{k} = {repr(v)}" for k, v in app.values.items()
                                  if not k.startswith("_")])
                    )
                    preview_code.set(text)

                # 綁定即時變更監聽，實現無延遲動態雙向反映
                for fname in ["username", "email", "volume", "retry_count",
                              "enable_notifications", "agree_terms",
                              "notify_frequency", "ui_lang", "interests",
                              "accent_color", "user_rating"]:
                    app.bind(fname, update_live_preview)

                # 表單操作按鈕列
                with app.row():
                    def on_submit_form():
                        # 呼叫 Form 的驗證功能
                        valid, err_msg = user_form.validate()
                        if not valid:
                            app.alert("表單驗證失敗", err_msg, kind="warning")
                            return
                        app.toast("表單驗證通過！資料已成功收集。", "success")
                        update_live_preview()

                    def on_reset_form():
                        # 重設指定欄位的預設值，展示 values 賦值驅動介面更新
                        app.values["username"] = "新使用者"
                        app.values["email"] = "reset@example.com"
                        app.values["volume"] = 50
                        app.values["user_rating"] = 3
                        app.toast("表單欄位已重設至預設數值", "info")
                        update_live_preview()

                    app.button("🚀 驗證並儲存表單 (validate)", kind="primary",
                               onclick=on_submit_form)
                    app.button("🔄 重設欄位數值 (values賦值更新)", kind="secondary",
                               onclick=on_reset_form)

        # =====================================================================
        # 分頁 3：【資料展示與互動 Data & Visual】
        # =====================================================================
        with tabs.tab("資料展示與視覺互動"):
            app.h3("資料展示元件 (Data & Visualizations)")
            app.p(
                "ezGUI 3.0 內建專為現代資料管理設計的進階展示元件，\n"
                "包括支援排序與即時過濾的 Table、樹狀階層圖 TreeView、列表清單 ListBox 以及向量畫布 Canvas。"
            )
            app.hr()

            # --- 1. 表格 Table 完整功能示範 ---
            with app.fieldset("1. 現代資料表格 (Table) - 支援欄位點頭排序 (▲/▼) 與即時篩選"):
                
                # 表格欄位與初始資料庫
                table_headers = ["員工編號", "姓名", "部門", "職稱", "薪資 (TWD)", "狀態"]
                table_data = [
                    ["EMP-001", "陳志明", "資訊技術部", "資深架構師", "115,000", "在庫"],
                    ["EMP-002", "林雅芬", "產品研發部", "UI/UX 設計經理", "98,000", "在庫"],
                    ["EMP-003", "黃家豪", "資訊技術部", "全端工程師", "82,000", "出差中"],
                    ["EMP-004", "張瑋倫", "業務企劃部", "專案總監", "105,000", "會議中"],
                    ["EMP-005", "李佩萱", "人力資源部", "人資主管", "76,000", "在庫"],
                    ["EMP-006", "趙一鳴", "財務會計部", "高級會計師", "88,000", "休假中"],
                ]

                # 建立 Table 元件 (前置宣告以便搜尋列回呼使用)
                emp_table = None

                # 搜尋過濾列與操作列
                with app.row():
                    def on_search_filter(text):
                        if emp_table:
                            emp_table.filter(text)

                    tbl_search = app.search(
                        placeholder="輸入關鍵字即時篩選姓名、職位或部門...",
                        on_search=on_search_filter,
                    )
                    # 綁定即時變更事件
                    tbl_search.on_change(on_search_filter)

                    btn_add = app.button("➕ 新增人員", kind="success")
                    btn_del = app.button("🗑️ 刪除選取", kind="danger")
                    btn_clear_sort = app.button("重設資料", kind="ghost")

                # 建立 Table 元件
                emp_table = app.table(
                    headers=table_headers,
                    rows=table_data,
                    stripe=True,
                    sortable=True,
                )

                # 綁定表格選取列事件
                tbl_status_lbl = app.label("當前選取員工：尚未選取任何資料列")
                def on_table_row_select(row):
                    if row:
                        tbl_status_lbl.set(
                            f"當前選取員工：【{row[0]}】{row[1]} （部門：{row[2]}，職稱：{row[3]}，狀態：{row[5]}）"
                        )
                    else:
                        tbl_status_lbl.set("當前選取員工：尚未選取任何資料列")
                emp_table.on_select(on_table_row_select)

                # 按鈕互動邏輯
                def add_sample_employee():
                    new_id = f"EMP-00{len(emp_table.rows) + 1}"
                    new_row = [new_id, "新進同仁", "技術創新處", "研發專員", "65,000", "在庫"]
                    emp_table.add_row(new_row)
                    app.toast(f"已成功新增員工：{new_id}", "success")
                btn_add.on_click(add_sample_employee)

                def delete_selected_employee():
                    idx = emp_table.selected_index
                    if idx is None:
                        app.alert("提示", "請先點擊選取要刪除的資料列！", kind="warning")
                        return
                    deleted = emp_table.rows[idx]
                    emp_table.remove_row(idx)
                    app.toast(f"已刪除員工：{deleted[1]}", "info")
                btn_del.on_click(delete_selected_employee)

                btn_clear_sort.on_click(lambda: emp_table.set_rows(table_data))

            # --- 2. 樹狀階層圖 TreeView 與 列表 ListBox ---
            with app.fieldset("2. 階層目錄樹 (TreeView) 與 選擇清單 (ListBox)"):
                with app.row():
                    # 左側：TreeView 階層目錄結構
                    with app.col():
                        app.h4("專案目錄樹狀結構 (TreeView)")
                        tree = app.tree(height=8)
                        # 填入階層節點資料
                        root_proj = tree.add("專案根目錄 (ezGUI/)")
                        f_pkg = tree.add("ezgui/ (核心套件)", parent=root_proj)
                        tree.add("core.py (核心基底與無障礙演算法)", parent=f_pkg)
                        tree.add("containers.py (排版容器與 with 語法)", parent=f_pkg)
                        tree.add("widgets.py (24款表單控制項)", parent=f_pkg)
                        tree.add("datawidgets.py (Table/Tree/Canvas)", parent=f_pkg)
                        tree.add("dialogs.py (對話框與 Toast)", parent=f_pkg)
                        tree.add("app.py (應用程式與任務佇列)", parent=f_pkg)
                        tree.add("Demo.py (全功能旗艦範例)", parent=root_proj)
                        tree.add("README.md (完整新手使用手冊)", parent=root_proj)
                        tree.add("API.md (完整規格手冊)", parent=root_proj)
                        
                        tree_lbl = app.label("選取節點：點擊樹狀圖項目檢視")
                        tree.on_select(lambda: tree_lbl.set(f"選取節點：{tree.get() or '無'}"))

                    # 右側：ListBox 單/多選列表
                    with app.col():
                        app.h4("模組任務清單 (ListBox)")
                        task_list = app.list(
                            items=[
                                "[x] 1. 核心底層重構與無障礙色票",
                                "[x] 2. 容器上下文管理器 with 語法支援",
                                "[x] 3. 24 款表單控制項與雙向連動",
                                "[x] 4. Table 點頭升降序與即時搜尋",
                                "[x] 5. 跨執行緒安全任務幫浦",
                                "[x] 6. 全套繁中 API 與新手教學手冊",
                            ],
                            multiple=False,
                        )
                        list_lbl = app.label("選取任務：請點選項目")
                        task_list.on_select(lambda val: list_lbl.set(f"選取項目：{val}"))

            # --- 3. 圖片展示 Image 與 向量畫布 Canvas ---
            with app.fieldset("3. 圖片顯示 (Image) 與 動態向量畫布 (Canvas)"):
                with app.row():
                    # 圖片展示
                    with app.col():
                        app.h4("本機圖像快取與展示 (Image)")
                        logo_path = os.path.join(CURRENT_DIR, "logo.jpg")
                        if os.path.exists(logo_path):
                            app.image(source=logo_path, size=(320, 200), alt="ezGUI 官方標誌")
                            app.p("成功載入專案內置 logo.jpg 影像。")
                        else:
                            app.image(size=(320, 200), alt="範例佔位圖片 (寬320x高200)")
                            app.p("未偵測到 logo.jpg，顯示預設佔位色彩畫布。")

                    # 向量畫布互動
                    with app.col():
                        app.h4("自訂向量畫布繪圖 (Canvas)")
                        can = app.canvas(width=340, height=180, bg="#f8fafc")
                        
                        def draw_art():
                            """在畫布上繪製範例向量幾何圖案與統計長條圖"""
                            can.clear()
                            # 繪製現代幾何圓形與矩形
                            can.rect(20, 20, 100, 160, fill="#dbeafe", outline="#3b82f6", width=2)
                            can.circle(220, 90, 50, fill="#fef3c7", outline="#f59e0b")
                            can.line(20, 160, 320, 160, color="#94a3b8", width=2)
                            # 繪製示範長條圖
                            can.rect(40, 70, 70, 160, fill="#3b82f6")
                            can.rect(80, 40, 110, 160, fill="#10b981")
                            can.rect(120, 100, 150, 160, fill="#f59e0b")
                            # 繪製文字
                            can.text(60, 172, "數據 A", color="#64748b", size=9)
                            can.text(170, 90, "ezGUI Canvas", color="#1e293b", size=10)

                        # 初始自動繪製一次
                        draw_art()

                        with app.row():
                            app.button("🎨 重新繪製", kind="secondary", onclick=draw_art)
                            app.button("🧹 清空畫布", kind="ghost", onclick=lambda: can.clear())

        # =====================================================================
        # 分頁 4：【主題切換與對話框 Themes & Dialogs】
        # =====================================================================
        with tabs.tab("對話框與彈窗通知"):
            app.h3("模態視窗與輕量通知系統 (Dialogs & Toast)")
            app.p(
                "ezGUI 提供了豐富且符合現代美學的對話框與通知介面。\n"
                "所有對話框均為原生支援，免除手動處理 TopLevel 與主視窗 grab 鎖定的繁瑣細節。"
            )
            app.hr()

            # --- 1. 標準模態對話框 ---
            with app.fieldset("1. 標準模態對話框 (Modal Dialogs)"):
                app.p("模態視窗會暫時鎖定父視窗，直到使用者作出回應：")
                with app.row():
                    def show_alert_demo():
                        app.alert(
                            "系統更新通知",
                            "ezGUI 3.0 已經成功載入並完成所有模組初始化！\n目前運行狀態：正常 (Healthy)。",
                            kind="info"
                        )
                    app.button("🔔 提示框 (alert)", kind="primary", onclick=show_alert_demo)

                    def show_confirm_demo():
                        res = app.confirm(
                            "重要操作確認",
                            "您確定要執行這項敏感的操作嗎？\n此動作將不可還原。",
                            kind="warning"
                        )
                        if res:
                            app.toast("使用者選擇了：【確認執行】", "warning")
                        else:
                            app.toast("使用者選擇了：【取消操作】", "info")
                    app.button("❓ 確認框 (confirm)", kind="secondary", onclick=show_confirm_demo)

                    def show_prompt_demo():
                        val = app.prompt(
                            "設定暱稱",
                            "請輸入您偏好的社群稱呼：",
                            default="極速開發者"
                        )
                        if val is not None:
                            app.toast(f"您的暱稱已更新為：{val}", "success")
                    app.button("✏️ 輸入框 (prompt)", kind="secondary", onclick=show_prompt_demo)

                    def show_choice_demo():
                        sel = app.choice(
                            "選擇部署地區",
                            "請為您的應用程式選擇最佳的伺服器節點：",
                            options=["亞太地區 (台灣/彰化)", "東亞地區 (日本/東京)", "美西地區 (美國/奧勒岡)", "歐洲地區 (德國/法蘭克福)"],
                            default="亞太地區 (台灣/彰化)"
                        )
                        if sel:
                            app.toast(f"已選定伺服器節點：{sel}", "info")
                    app.button("📋 選單單選框 (choice)", kind="secondary", onclick=show_choice_demo)

            # --- 2. 系統檔案選擇器 ---
            with app.fieldset("2. 系統原生檔案對話框 (File Pickers)"):
                app.p("呼叫作業系統原生的高相容性檔案開啟與儲存對話框：")
                with app.row():
                    def on_open_file_demo():
                        path = app.open_file(
                            title="選擇欲開啟的 Python 檔案",
                            filetypes=[("Python 原始碼", "*.py"), ("文字檔", "*.txt"), ("所有檔案", "*.*")]
                        )
                        if path:
                            app.toast(f"選取路徑：{path}", "info")
                    app.button("📂 開啟單檔 (open_file)", kind="secondary", onclick=on_open_file_demo)

                    def on_save_file_demo():
                        path = app.save_as(
                            title="儲存報表資料",
                            default_ext=".csv",
                            filetypes=[("CSV 試算表", "*.csv"), ("JSON 檔案", "*.json")]
                        )
                        if path:
                            app.toast(f"儲存目標：{path}", "success")
                    app.button("💾 另存新檔 (save_as)", kind="secondary", onclick=on_save_file_demo)

            # --- 3. 動態彈跳表單視窗 ---
            with app.fieldset("3. 動態表單彈窗 (form_dialog)"):
                app.p("無需預先設計獨立視窗，只要傳入欄位規格字典，即可快速彈跳出收集資料的彈窗：")
                
                def on_show_form_dialog():
                    schema = {
                        "server_name": {"label": "主機名稱", "type": "entry", "default": "Web-Prod-01"},
                        "port": {"label": "服務埠號", "type": "number", "default": 8080},
                        "use_ssl": {"label": "強制啟用 SSL 加密", "type": "checkbox", "default": True},
                        "env": {"label": "運行環境", "type": "select", "options": ["開發 (Dev)", "測試 (Staging)", "正式 (Production)"], "default": "正式 (Production)"},
                    }
                    result = app.form_dialog("快速新增伺服器節點", schema)
                    if result:
                        app.toast(f"成功收集到配置：主機 {result.get('server_name')}:{result.get('port')}", "success")
                
                app.button("📑 開啟動態表單視窗 (form_dialog)", kind="primary", onclick=on_show_form_dialog)

            # --- 4. 非模態平滑浮動通知 Toast ---
            with app.fieldset("4. 輕量浮動通知 (Toast)"):
                app.p("在視窗右下角平滑淡入顯示非阻塞的短暫訊息通知：")
                with app.row():
                    app.button("普通通知 (info)", kind="ghost",
                               onclick=lambda: app.toast("這是一則標準資訊通知訊息。", "info"))
                    app.button("成功通知 (success)", kind="success",
                               onclick=lambda: app.toast("太棒了！檔案已經成功上傳。", "success"))
                    app.button("警告通知 (warning)", kind="warning",
                               onclick=lambda: app.toast("請注意：記憶體使用率即將達標警戒線。", "warning"))
                    app.button("錯誤通知 (danger)", kind="danger",
                               onclick=lambda: app.toast("連線失敗：伺服器未於時限內回應。", "danger"))

        # =====================================================================
        # 分頁 5：【多執行緒與非同步 Async & Threading】
        # =====================================================================
        with tabs.tab("多執行緒與背景任務"):
            app.h3("多執行緒非同步任務 (Async & Thread Safety)")
            app.p(
                "在傳統 GUI 開發中，若在按鈕事件中執行耗時操作 (例如大檔案下載、複雜運算)，\n"
                "會導致整體介面凍結無回應 (Not Responding)。\n"
                "ezGUI 提供安全的 `app.run_task(worker_fn)` 機制，在獨立背景執行緒運算，\n"
                "同時確保所有 UI 更新自動透過主事件迴圈安全派送！"
            )
            app.hr()

            with app.card("模擬繁重背景運算任務"):
                app.p("點擊下方按鈕啟動長達 4 秒的模擬高耗時任務，請注意：介面依然可以流暢互動、滾動！")
                
                # 狀態指示元件
                with app.row():
                    async_spinner = app.spinner(size=24)
                    async_status_lbl = app.label("狀態：就緒 (Ready)")
                
                async_progress = app.progress(value=0, max_val=100)

                # 執行記錄輸出區
                log_code = app.code("# 任務執行日誌即時輸出\n等待啟動中...", language="text")

                # 背景工作回呼定義
                def background_heavy_worker():
                    """此函式完全在背景執行緒中運作，嚴禁直接呼叫非執行緒安全的底層 API"""
                    logs = ["[INFO] 背景任務執行緒已啟動，開始處理大型資料集..."]
                    
                    for step in range(1, 101):
                        time.sleep(0.04)  # 模擬耗時運算 (40ms * 100 = 4秒)
                        
                        # 透過 ezGUI 安全機制派送 UI 更新
                        if step % 10 == 0:
                            logs.append(f"[PROGRESS] 已完成資料處理批次：{step}%")
                            current_log_text = "\n".join(logs)
                            app.call_soon(lambda s=step, t=current_log_text: [
                                async_progress.set(s),
                                async_status_lbl.set(f"狀態：正在進行運算 ({s}%)..."),
                                log_code.set(t)
                            ])

                    # 運算完成後的收尾動作
                    def on_finish():
                        async_btn.set_loading(False)
                        async_status_lbl.set("狀態：任務全部完成！(Completed)")
                        app.toast("4 秒模擬背景運算任務順利完成！", "success")

                    app.call_soon(on_finish)

                def start_task():
                    # 1. 將按鈕設置為載入中狀態 (自動禁用防止重複點擊並顯示 Spinner)
                    async_btn.set_loading(True)
                    async_progress.set(0)
                    async_status_lbl.set("狀態：運算中 (Processing)...")
                    
                    # 2. 透過 app.run_task 在背景執行緒啟動
                    app.run_task(background_heavy_worker)

                with app.row():
                    async_btn = app.button("🚀 啟動背景繁重運算 (run_task)", kind="primary",
                                           onclick=start_task)
                    app.button("測試介面互動 (點我證明 UI 沒凍結)", kind="secondary",
                               onclick=lambda: app.toast("介面反應流暢，毫無延遲！", "info"))

    return app


# =============================================================================
# 程式進入點 (Application Entrypoint)
# =============================================================================
if __name__ == "__main__":
    # 建立應用程式實例
    demo_app = create_demo_app()
    
    # 啟動應用程式主迴圈
    # ezGUI 會自動處理跨平台視窗居中、高解析度螢幕適配與主題初始化
    print("=" * 70)
    print("ezGUI 3.0 Next-Gen 全功能旗艦展示視窗啟動中...")
    print("特色重點：現代宣告式 with 排版、雙向響應式資料綁定、無障礙色彩系統。")
    print("=" * 70)
    demo_app.run()
