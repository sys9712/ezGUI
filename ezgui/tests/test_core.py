# -*- coding: utf-8 -*-
"""
ezGUI 3.0 自動化單元測試 (tests/test_core.py)
"""

import sys
import os
import unittest

# 將專案根目錄加入 sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from ezgui.core import (
    contrast_ratio, readable_fg, mix_color, resolve_theme,
    call_handler, ValuesDict,
)


class TestCore(unittest.TestCase):

    def test_contrast_ratio(self):
        # 白底黑字對比度約為 21.0
        ratio = contrast_ratio("#ffffff", "#000000")
        self.assertIsNotNone(ratio)
        self.assertGreater(ratio, 20.0)

        # 相同顏色對比度為 1.0
        same_ratio = contrast_ratio("#ffffff", "#ffffff")
        self.assertAlmostEqual(same_ratio, 1.0, places=2)

    def test_readable_fg(self):
        # 在純白背景上應選擇深色文字
        fg_for_white = readable_fg("#ffffff", dark="#111827", light="#ffffff")
        self.assertEqual(fg_for_white, "#111827")

        # 在深黑背景上應選擇淺色文字
        fg_for_black = readable_fg("#000000", dark="#111827", light="#ffffff")
        self.assertEqual(fg_for_black, "#ffffff")

    def test_mix_color(self):
        mixed = mix_color("#000000", "#ffffff", 0.5)
        self.assertEqual(mixed, "#808080")

    def test_resolve_theme(self):
        t_light, mode_light = resolve_theme("light")
        self.assertEqual(mode_light, "light")
        self.assertIn("bg", t_light)
        self.assertIn("fg", t_light)

        t_dark, mode_dark = resolve_theme("dark")
        self.assertEqual(mode_dark, "dark")

        custom_theme, mode_custom = resolve_theme({"primary": "#ff0000"})
        self.assertEqual(mode_custom, "custom")
        self.assertEqual(custom_theme["primary"], "#ff0000")

    def test_call_handler(self):
        # 測試 0 參數
        self.assertEqual(call_handler(lambda: 42, "ignored"), 42)

        # 測試 1 參數
        self.assertEqual(call_handler(lambda x: x * 2, 21), 42)

        # 測試有預設值的參數不被覆蓋
        def fn_with_default(a, b="default"):
            return a, b

        self.assertEqual(call_handler(fn_with_default, "hello", "extra"), ("hello", "default"))

    def test_values_dict_proxy(self):
        class MockApp:
            def __init__(self):
                self.updated = {}
                self._components = {}
                self._syncing_value = None

            def set_value(self, k, v):
                self.updated[k] = v

        app = MockApp()
        v_dict = ValuesDict(app)
        v_dict["username"] = "Alice"
        self.assertEqual(v_dict["username"], "Alice")
        self.assertEqual(app.updated.get("username"), "Alice")

        snap = v_dict.snapshot()
        self.assertEqual(snap, {"username": "Alice"})
        self.assertIsNot(snap, v_dict)


if __name__ == "__main__":
    unittest.main()
