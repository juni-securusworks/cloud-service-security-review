#!/usr/bin/env python3
"""調査結果(JSON)をクラウドサービス セキュリティ審査チェックリスト(.xlsx)に書き込む。

テンプレートの書式（色・プルダウン・条件付き書式・集計の数式）はそのまま残し、
入力欄（申請項目の薄黄色セル、チェックリストの 判定/確認結果・エビデンス/リスク・対応策）だけを書き換える。

使い方:
    python fill_checklist.py --base 元.xlsx --input data.json --output 出力.xlsx

--base は新規作成ならテンプレート（クラウドサービス_セキュリティ審査チェックリスト.xlsx）、
既存の記入済みチェックリストを更新する場合（ベンダ回答の反映・再審査）はそのファイル。
JSON に含まれない項目は元ファイルの内容をそのまま残す。

入力JSONの形:
{
  "application": {              # 申請項目シート（省略可・部分指定可）
    "サービス名": "...", "提供事業者": "...", "サービスURL": "...",
    "プラン／エディション": "...", "申請部門": "...", "申請者": "...",
    "利用用途": "...", "取り扱う情報の機密区分": "レベル3", "個人情報有無": "有り",
    "保管する情報の詳細": "...", "保管する個人情報の詳細": "...", "利用開始予定日": "..."
  },
  "items": {                    # キーはNo（1〜60）
    "1": {"判定": "○", "エビデンス": "...", "リスク・対応策": ""},
    "5": {"判定": "", "エビデンス": "【質問票で確認要】..."}
  }
}
判定は "○" "△" "×" "－" または ""（未判定）。
"""
import argparse
import copy
import json
import math
import os
import sys

import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from summarize import summarize, to_markdown  # noqa: E402

APP_ROWS = {  # 申請項目シートのラベル（先頭一致）→ 行
    "サービス名": 6, "提供事業者": 7, "サービスURL": 8, "プラン／エディション": 9,
    "申請部門": 10, "申請者": 11, "利用用途": 12, "取り扱う情報の機密区分": 13,
    "個人情報有無": 14, "保管する情報の詳細": 15, "保管する個人情報の詳細": 16,
    "利用開始予定日": 17, "審査担当者": 18, "審査日": 19,
}
LEVELS = ["レベル1", "レベル2", "レベル3", "レベル4", "レベル5"]
JUDGE_NORMALIZE = {"○": "○", "〇": "○", "o": "○", "O": "○", "△": "△", "×": "×", "x": "×", "X": "×", "✕": "×",
                   "－": "－", "-": "－", "ー": "－", "−": "－", "―": "－", "": ""}
COL_JUDGE, COL_EVID, COL_RISK, COL_CHECKER = 11, 12, 13, 14
# 行の高さ推定用：列幅（文字数換算）。全角1文字≒列幅2として概算する
WRAP_COLS = {4: 52, 12: 36, 13: 32}


def est_lines(text, width):
    if not text:
        return 1
    chars_per_line = max(1, int(width / 2.0))
    n = 0
    for para in str(text).split("\n"):
        n += max(1, math.ceil(len(para) / chars_per_line))
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--base", required=True, help="テンプレートまたは既存の記入済みチェックリスト")
    ap.add_argument("--no-autoheight", action="store_true", help="行の高さを自動調整しない")
    a = ap.parse_args()

    data = json.load(open(a.input, encoding="utf-8"))
    wb = openpyxl.load_workbook(a.base)
    app, ws = wb["申請項目"], wb["チェックリスト"]
    errors = []

    # --- 申請項目 ---
    appdata = data.get("application", {})
    is_template = str(app["C15"].value or "").startswith("【記入例】")
    if is_template:  # 記入例は残さない
        for r in (15, 16):
            app.cell(r, 3).value = None
    for key, val in appdata.items():
        row = next((r for k, r in APP_ROWS.items() if key.startswith(k) or k.startswith(key)), None)
        if row is None:
            errors.append(f"申請項目に該当欄がありません: {key}")
            continue
        if row == 13 and val not in LEVELS:
            errors.append(f"機密区分は {LEVELS} のいずれか: {val!r}")
            continue
        if row == 14 and val not in ("有り", "無し"):
            errors.append(f"個人情報有無は 有り/無し: {val!r}")
            continue
        app.cell(row, 3).value = val

    # --- チェックリスト：No.1 の記入例（灰色斜体）を通常の書式に戻す ---
    if str(ws.cell(3, COL_EVID).value or "").startswith("【記入例】"):
        for col in (COL_JUDGE, COL_EVID, COL_RISK, COL_CHECKER):
            ws.cell(3, col).value = None
            ws.cell(3, col).font = copy.copy(ws.cell(4, col).font)

    no_to_row = {ws.cell(r, 1).value: r for r in range(3, 63)}
    for key, item in data.get("items", {}).items():
        no = int(key)
        r = no_to_row.get(no)
        if r is None:
            errors.append(f"No.{no} はチェックリストにありません")
            continue
        if "判定" in item:
            j = JUDGE_NORMALIZE.get(str(item["判定"] or "").strip())
            if j is None:
                errors.append(f"No.{no} 判定が不正: {item['判定']!r}（○/△/×/－/空欄）")
            else:
                ws.cell(r, COL_JUDGE).value = j or None
        if "エビデンス" in item:
            ws.cell(r, COL_EVID).value = item["エビデンス"] or None
        if "リスク・対応策" in item:
            ws.cell(r, COL_RISK).value = item["リスク・対応策"] or None
        if "確認者" in item:
            ws.cell(r, COL_CHECKER).value = item["確認者"] or None

    if not a.no_autoheight:
        for r in range(3, 63):
            lines = max(est_lines(ws.cell(r, c).value, w) for c, w in WRAP_COLS.items())
            ws.row_dimensions[r].height = max(24.0, min(409.0, 15.0 * lines + 6))

    if errors:
        print("エラー:\n" + "\n".join("  - " + e for e in errors), file=sys.stderr)
        sys.exit(1)

    wb.calculation.fullCalcOnLoad = True  # Excelで開いたとき集計シートを再計算させる
    os.makedirs(os.path.dirname(os.path.abspath(a.output)), exist_ok=True)
    wb.save(a.output)
    print(f"保存しました: {a.output}\n")
    print(to_markdown(summarize(a.output)))


if __name__ == "__main__":
    main()
