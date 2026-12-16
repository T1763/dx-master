"""学習スケジュール.xlsx の主要シートを CSV / Markdown に書き出す(GitHub閲覧用の見本)。
使い方: python3 tools/export_schedule.py
数式セルは計算結果(キャッシュ値)が出力される。原本はExcel。
ただし進捗サマリの件数・進捗率・目安合計・実績は、キャッシュ値が古いことがあるので、
各タスクシートと学習ログから数え直す。"""
import csv, datetime, openpyxl
SRC = "管理用/学習進捗/学習スケジュール.xlsx"
OUT = "学習スケジュール_見本"
SHEETS = ["進捗サマリ", "UiPath_タスク", "学習ログ"]
NOTICE = ("> **これは Excel の見本です。** 原本は `管理用/学習進捗/学習スケジュール.xlsx` で、"
          "数式・書式・入力規則・他シートとの連動は原本にだけあります。"
          "進捗サマリの件数・実績などは、各タスクシートと学習ログから数え直した値です。"
          "このフォルダーのファイル(ファイル名が「見本_」で始まる CSV を含む)は、原本から値だけを書き出した閲覧用の見本で、直接編集しません。CSV は表として見やすいよう、見出し行とデータだけにしてあり、各シートのタイトルや注記はこの README に載せています。")

def cell(v):
    if v is None: return ""
    if isinstance(v, datetime.datetime): return v.strftime("%Y-%m-%d")
    if isinstance(v, float): return str(round(v, 2)).rstrip("0").rstrip(".") if v != int(v) else str(int(v))
    return str(v).replace("\r", "").replace("\n", " ").strip()

def rows_of(ws):
    rows = [[cell(c) for c in r] for r in ws.iter_rows(values_only=True)]
    rows = [r for r in rows if any(r)]
    w = max((max((i for i, x in enumerate(r) if x), default=-1) for r in rows), default=-1) + 1
    return [r[:w] + [""] * (w - len(r)) for r in rows]

wb = openpyxl.load_workbook(SRC, data_only=True)

def task_rows(name):
    return [r for r in rows_of(wb[name]) if r[0].isdigit()]

def recount(table):
    """進捗サマリの表を、タスクシートと学習ログの値で数え直す。"""
    hd = table[0]
    def col(start): return next(i for i, x in enumerate(hd) if x.startswith(start))
    n_, d_, p_, plan_ = col("タスク数"), col("完了数"), col("進捗率"), col("計画時間")
    tgt_, rest_, act_, ratio_ = col("タスク目安"), col("復習"), col("実績時間"), col("実績/計画")
    log = rows_of(wb["学習ログ"])
    h = next(i for i, r in enumerate(log) if "日付" in r[0])
    hours = {}
    for r in log[h + 1:]:
        if r[2]:
            hours[r[1]] = hours.get(r[1], 0) + float(r[2])
    skills = [r for r in table[1:] if r[0] + "_タスク" in wb.sheetnames]
    unknown = set(hours) - {r[0] for r in skills}
    if unknown:
        raise SystemExit("学習ログに、進捗サマリにない分野があります: " + "、".join(sorted(unknown)))
    total = [0, 0, 0.0, 0.0, 0.0]
    for r in skills:
        body = task_rows(r[0] + "_タスク")
        n, done = len(body), sum(x[6] == "完了" for x in body)
        tgt = sum(float(x[5]) for x in body if x[5])
        act, plan = hours.get(r[0], 0), float(r[plan_])
        r[n_], r[d_], r[p_] = str(n), str(done), cell(done / n)
        r[tgt_], r[rest_], r[act_] = cell(tgt), cell(plan - tgt), cell(act)
        r[ratio_] = cell(act / plan)
        total = [a + b for a, b in zip(total, [n, done, tgt, act, plan])]
    n, done, tgt, act, plan = total
    for r in table[1:]:
        if r[0] == "合計":
            r[n_], r[d_], r[p_] = str(n), str(done), cell(done / n)
            r[tgt_], r[rest_], r[act_] = cell(tgt), cell(plan - tgt), cell(act)
            r[ratio_] = cell(act / plan)

import os; os.makedirs(OUT, exist_ok=True)
REC = ("> **推奨**: 原本の XLSX ファイルは、**Google スプレッドシートで開いて読むことを推奨します**。"
       "GitHub の画面では XLSX の中身が見えないため、ファイルをダウンロードして Google ドライブに置き、"
       "「Google スプレッドシートで開く」を選んでください(数式・書式・シート間の連動も確認できます)。")
md = ["# 学習スケジュール(Excel の見本)", "", NOTICE, "", REC, "",
      "- 書き出し日: " + datetime.date.today().isoformat(), "- 対象シート: " + "、".join(SHEETS), ""]
for name in SHEETS:
    rows = rows_of(wb[name])
    if name.endswith("_タスク"):
        h = next(i for i, r in enumerate(rows) if r[0] == "No.")
        body = [r for r in rows[h + 1:] if r[0].isdigit()]
        done = sum(r[6] == "完了" for r in body); doing = sum(r[6] == "進行中" for r in body)
        act = round(sum(float(r[9]) for r in body if r[9]), 2)
        tgt = sum(float(r[5]) for r in body if r[5]); dgt = sum(float(r[5]) for r in body if r[5] and r[6] == "完了")
        rows[2][0] = f"タスク {len(body)}件 / 完了 {done}件 / 進行中 {doing}件 / 進捗率 {done/len(body):.1%} / 目安 {tgt:g}h / 完了分の目安 {dgt:g}h / 実績 {act:g}h"
    # 表の見出し行(3セル以上埋まった最初の行)から下だけをCSVにする。タイトル・注記行は表から外し、READMEに載せる
    h = next(i for i, r in enumerate(rows) if sum(bool(x) for x in r) >= 3)
    notes = [r[0] for r in rows[:h] if r[0]] + [r[0] for r in rows[h + 1:] if r[0] and not any(r[1:])]
    table = [r for r in rows[h:] if any(r[1:]) or r is rows[h]]
    if name == "進捗サマリ":
        recount(table)
    with open(f"{OUT}/見本_{name}.csv", "w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows(table)
    if name == "進捗サマリ":
        md += ["## 進捗サマリ", ""] + [n for n in notes[:2]] + [""]
        hd = table[0]; pct = [i for i, x in enumerate(hd) if x in ("進捗率", "実績/計画")]
        def fm(r):
            r = list(r)
            for i in pct:
                try: r[i] = f"{float(r[i]):.0%}"
                except ValueError: pass
            return "| " + " | ".join(x.replace("|", "/") for x in r) + " |"
        md += ["| " + " | ".join(hd) + " |", "|" + "---|" * len(hd)]
        md += [fm(r) for r in table[1:] if r[1]]
        md += ["", "注: " + notes[-1].lstrip("※ "), ""]
    else:
        md += [f"## {name}(CSV のみ)", ""] + notes + [""]
md += ["## CSV(シートごと)", ""] + [f"- [{n}](見本_{n}.csv)" for n in SHEETS]
open(f"{OUT}/README.md", "w", encoding="utf-8").write("\n".join(md) + "\n")
