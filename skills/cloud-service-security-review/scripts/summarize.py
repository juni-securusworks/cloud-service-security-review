#!/usr/bin/env python3
"""記入済みチェックリスト(.xlsx)を読み、「集計」シートと同じロジックで集計・総合判定（目安）を計算する。

openpyxl で保存したファイルは数式の計算結果を持たないため、Excel で開く前に
結果を確認したいとき・会話で報告するときに使う。

使い方:
    python summarize.py <checklist.xlsx> [--json]
"""
import argparse
import json
import sys

import openpyxl

LEVELS = ["レベル1", "レベル2", "レベル3", "レベル4", "レベル5"]
LEVEL_COL = {lv: 5 + i for i, lv in enumerate(LEVELS)}  # E..I
FIRST, LAST = 3, 62
COL_NO, COL_CAT, COL_ITEM, COL_JUDGE, COL_EVID, COL_RISK = 1, 2, 3, 11, 12, 13


def summarize(path):
    wb = openpyxl.load_workbook(path)
    app = wb["申請項目"]
    ws = wb["チェックリスト"]
    level = (app["C13"].value or "").strip()
    if level not in LEVEL_COL:
        raise SystemExit(f"申請項目!C13 の機密区分が不正です: {level!r}（{LEVELS} のいずれか）")
    lcol = LEVEL_COL[level]

    cats, rows = {}, []
    for r in range(FIRST, LAST + 1):
        no = ws.cell(r, COL_NO).value
        cat = ws.cell(r, COL_CAT).value
        imp = ws.cell(r, lcol).value
        j = (ws.cell(r, COL_JUDGE).value or "").strip()
        evid = ws.cell(r, COL_EVID).value or ""
        risk = ws.cell(r, COL_RISK).value or ""
        c = cats.setdefault(cat, {"項目数": 0, "○": 0, "△": 0, "×": 0, "－": 0, "未判定": 0, "必須の×": 0, "必須の△": 0})
        c["項目数"] += 1
        if j in ("○", "△", "×", "－"):
            c[j] += 1
        else:
            c["未判定"] += 1
        if imp == "必須" and j == "×":
            c["必須の×"] += 1
        if imp == "必須" and j == "△":
            c["必須の△"] += 1
        rows.append({"No": no, "分類": cat, "確認項目": ws.cell(r, COL_ITEM).value, "重要度": imp,
                     "判定": j, "エビデンス": evid, "リスク・対応策": risk})

    total = {k: sum(c[k] for c in cats.values()) for k in next(iter(cats.values()))}
    if total["未判定"] > 0:
        verdict = f"審査中（未判定 {total['未判定']} 件）"
    elif total["必須の×"] > 0:
        verdict = "要是正（必須項目に×あり）"
    elif total["必須の△"] > 0:
        verdict = "条件付き承認（必須項目に△あり）"
    else:
        verdict = "承認可"

    problems = []
    for x in rows:
        if x["判定"] in ("△", "×") and not str(x["リスク・対応策"]).strip():
            problems.append(f"No.{x['No']} 判定{x['判定']}だがリスク・対応策が空欄")
        if x["判定"] and not str(x["エビデンス"]).strip():
            problems.append(f"No.{x['No']} 判定{x['判定']}だが確認結果・エビデンスが空欄（根拠のない判定は○として扱われない）")

    return {
        "サービス名": app["C6"].value,
        "機密区分": level,
        "分類別": cats,
        "合計": total,
        "総合判定（目安）": verdict,
        "必須の×": [x for x in rows if x["重要度"] == "必須" and x["判定"] == "×"],
        "必須の△": [x for x in rows if x["重要度"] == "必須" and x["判定"] == "△"],
        "推奨の×△": [x for x in rows if x["重要度"] != "必須" and x["判定"] in ("×", "△")],
        "質問票で確認要": [x for x in rows if not x["判定"] and "質問票" in str(x["エビデンス"])],
        "部門内確認要": [x for x in rows if not x["判定"] and "部門内" in str(x["エビデンス"])],
        "その他未判定": [x for x in rows if not x["判定"] and "質問票" not in str(x["エビデンス"]) and "部門内" not in str(x["エビデンス"])],
        "記入上の問題": problems,
    }


def to_markdown(s):
    out = [f"## {s['サービス名']}（機密区分: {s['機密区分']}）", "",
           f"**総合判定（目安）: {s['総合判定（目安）']}**", "",
           "| 分類 | 項目数 | ○ | △ | × | － | 未判定 | 必須の× | 必須の△ |", "|---|---|---|---|---|---|---|---|---|"]
    keys = ["項目数", "○", "△", "×", "－", "未判定", "必須の×", "必須の△"]
    for cat, c in s["分類別"].items():
        out.append(f"| {cat} | " + " | ".join(str(c[k]) for k in keys) + " |")
    out.append("| 合計 | " + " | ".join(str(s["合計"][k]) for k in keys) + " |")

    def lst(title, items):
        if items:
            out.append("")
            out.append(f"### {title}（{len(items)}件）")
            for x in items:
                out.append(f"- No.{x['No']} {x['確認項目']}（{x['重要度']}）")

    lst("必須の×", s["必須の×"])
    lst("必須の△", s["必須の△"])
    lst("推奨の×・△", s["推奨の×△"])
    lst("質問票で確認が必要な項目", s["質問票で確認要"])
    lst("部門内で確認が必要な項目", s["部門内確認要"])
    lst("その他の未判定", s["その他未判定"])
    if s["記入上の問題"]:
        out += ["", "### 記入上の問題"] + [f"- {p}" for p in s["記入上の問題"]]
    return "\n".join(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("xlsx")
    ap.add_argument("--json", action="store_true", help="JSONで出力")
    a = ap.parse_args()
    s = summarize(a.xlsx)
    if a.json:
        json.dump(s, sys.stdout, ensure_ascii=False, indent=2, default=str)
    else:
        print(to_markdown(s))
