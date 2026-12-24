#!/usr/bin/env python3
"""チェックリストテンプレートの60項目を、指定した機密区分の重要度つきで一覧表示する。

使い方:
    python list_items.py <checklist.xlsx> [--level レベル3]
--level を省略すると全レベルの重要度を表示する。
"""
import argparse

import openpyxl

LEVELS = ["レベル1", "レベル2", "レベル3", "レベル4", "レベル5"]

ap = argparse.ArgumentParser()
ap.add_argument("xlsx")
ap.add_argument("--level", choices=LEVELS)
a = ap.parse_args()
ws = openpyxl.load_workbook(a.xlsx)["チェックリスト"]
head = ["No", "分類", "確認項目", "確認観点・確認方法"] + ([a.level] if a.level else LEVELS) + ["主な確認資料"]
print("| " + " | ".join(head) + " |")
print("|" + "---|" * len(head))
for r in range(3, 63):
    v = [str(ws.cell(r, c).value or "").replace("\n", " ") for c in range(1, 11)]
    imp = [v[4 + LEVELS.index(a.level)]] if a.level else v[4:9]
    print("| " + " | ".join(v[:4] + imp + [v[9]]) + " |")
