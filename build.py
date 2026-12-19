#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""把 data/ch01.py–ch15.py 的《医学统计学（第8版）》课后习题打包成单文件刷题站 index.html。

模板沿用 GitHub 账号 zhengongyu9-prog 的 diagnostics-quiz（单文件、内联 CSS/JS）。
用法：
    python -X utf8 build.py [--template 路径\to\diagnostics-quiz\index.html] [--out index.html]
"""
import argparse
import importlib.util
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
DATA_DIR = HERE / "data"
DEFAULT_TEMPLATE = pathlib.Path(
    r"C:\Users\26494\AppData\Local\Temp\quizref\diagnostics-quiz\index.html"
)
PAPER = "医学统计学"
LSKEY = "yixuetongjixue_quiz_v1"


def load_chapters():
    chapters = []
    for i in range(1, 16):
        path = DATA_DIR / f"ch{i:02d}.py"
        spec = importlib.util.spec_from_file_location(f"ch{i:02d}", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        chapters.append(mod.CHAPTER)
    return chapters


def build_data(chapters):
    sets = []
    subjective = []
    n = 0
    for idx, ch in enumerate(chapters, 1):
        questions = []
        for q in ch["questions"]:
            n += 1
            qtype = q.get("type", "single")
            if qtype not in ("single", "multi"):
                qtype = "single"
            questions.append({
                "n": n,
                "type": qtype,
                "stem": q["stem"],
                "options": {k: q["options"][k] for k in sorted(q["options"])},
                "answer": q["answer"],
                "explanation": q["explanation"],
            })
        sets.append({
            "id": f"c{idx}",
            "paper": PAPER,
            "subject": f"第 {idx} 章 · {ch['title']} · {len(questions)} 题",
            "questions": questions,
        })
    obj_total = n
    short_nos, calc_nos = [], []
    for idx, ch in enumerate(chapters, 1):
        for sub in ch["subjectives"]:
            n += 1
            if sub.get("kind") == "简答题":
                short_nos.append(n)
            else:
                calc_nos.append(n)
            subjective.append({
                "n": n,
                "p": 2,
                "s": sub["stem"],
                "a": sub["answer"],
            })
    assert short_nos == list(range(obj_total + 1, 213 + 6)), short_nos
    assert calc_nos == list(range(219, 267)), calc_nos[:3]
    return sets, subjective, obj_total


def dump_js(obj):
    """JSON 序列化；转义 < 与行分隔符，避免提前闭合 </script> 或旧引擎换行问题。"""
    s = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    return (
        s.replace("<", "\\u003c")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def apply_replacements(skel, replacements):
    for old, new, expect in replacements:
        got = skel.count(old)
        if got != expect:
            raise SystemExit(f"模板替换条数不符（期望 {expect}，实际 {got}）：{old[:60]!r}")
        skel = skel.replace(old, new)
    return skel


REPLACEMENTS = [
    (
        "<title>诊断学刷题</title>",
        "<title>医学统计学刷题</title>\n"
        "<link rel=\"icon\" href=\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='16' fill='%235b54e8'/%3E%3Cpath d='M8,50H56M11,50C21,50,24,16,32,16s11,34,21,34' fill='none' stroke='%23fff' stroke-width='4.5' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E\">",
        1,
    ),
    (
        '<svg viewBox="0 0 120 140" aria-hidden="true"><path d="M60 8c-10 0-16 5-24 5S20 8 14 16C6 26 10 44 16 58c5 12 8 26 10 40 2 13 6 26 13 26 8 0 8-18 10-32 2-13 4-22 11-22s9 9 11 22c2 14 2 32 10 32 7 0 11-13 13-26 2-14 5-28 10-40 6-14 10-32 2-42-6-8-14-3-22-3s-14-5-24-5z" fill="none" stroke="currentColor" stroke-width="5" stroke-linejoin="round"/></svg>',
        '<svg viewBox="0 0 120 140" aria-hidden="true"><path d="M12 116H108M16 116C36 116 42 30 60 30s24 86 44 86" fill="none" stroke="currentColor" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>',
        1,
    ),
    (
        "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 120 140'%3E%3Cpath d='M60 8c-10 0-16 5-24 5S20 8 14 16C6 26 10 44 16 58c5 12 8 26 10 40 2 13 6 26 13 26 8 0 8-18 10-32 2-13 4-22 11-22s9 9 11 22c2 14 2 32 10 32 7 0 11-13 13-26 2-14 5-28 10-40 6-14 10-32 2-42-6-8-14-3-22-3s-14-5-24-5z' fill='none' stroke='%234a44e6' stroke-width='6'/%3E%3C/svg%3E",
        "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 120 140'%3E%3Cpath d='M12,116H108M16,116C36,116,42,30,60,30s24,86,44,86' fill='none' stroke='%234a44e6' stroke-width='6' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E",
        1,
    ),
    ("<b>诊断学 · 刷题站</b>", "<b>医学统计学 · 刷题站</b>", 1),
    ("<span>72 章 · 4755 题</span>", "<span>15 章 · 266 题</span>", 1),
    ("DIAGNOSTICS STUDY SPACE", "MEDICAL STATISTICS STUDY SPACE", 1),
    ("把诊断<br>刷成本能", "把统计学<br>刷成本能", 1),
    (
        "4755 道题、72 章全覆盖：客观题自动判分、简答题核对参考答案，错题本与背诵模式随时切换。",
        "${TOTAL + SUBJECTIVE.length} 道题、15 章全覆盖：客观题（${cSingle} 单选 + ${cMulti} 多选）自动判分，"
        "${SUBJECTIVE.length} 道简答与计算分析题对照参考答案，错题本与背诵模式随时切换。",
        1,
    ),
    ("<span>简答题 · 专项</span>", "<span>主观题 · 专项</span>", 1),
    ("const LSKEY = 'zhenduan_quiz_v1';", f"const LSKEY = '{LSKEY}';", 1),
    (
        "const SUBJ_TYPES = [\n  {key:'short', name:'简答题', from:1, to:9999}\n];",
        "const SUBJ_TYPES = [\n"
        "  {key:'short', name:'简答题', from:213, to:218},\n"
        "  {key:'calc', name:'计算与分析题', from:219, to:266}\n"
        "];",
        1,
    ),
    (
        "诊断学刷题 v1.0 · 共 ${BANK.sets.reduce((a,s)=>a+s.questions.length,0)} 题",
        "医学统计学刷题 v1.0 · 共 ${BANK.sets.reduce((a,s)=>a+s.questions.length,0)+SUBJECTIVE.length} 题",
        1,
    ),
    ("诊断学_累积错题_", "医学统计学_累积错题_", 1),
    (
        "共 ${SUBJECTIVE.length} 道简答题，参考答案取自题库原文，点开即可对照。",
        "共 ${SUBJECTIVE.length} 道主观题，参考答案按教材习题整理，点开即可对照。",
        1,
    ),
    ("简答题 · ${subs.length}", "主观题 · ${subs.length}", 1),
    ("简答题 · 第 ${x.n} 题", "主观题 · 第 ${x.n} 题", 1),
    (
        "筛选只针对客观题（单选 / 多选 / 判断）；简答题在首页「简答题 · 专项」里练。",
        "筛选只针对客观题（单选 / 多选）；主观题在首页「主观题 · 专项」里练。",
        1,
    ),
    ("{id:'subj',name:'简答'}", "{id:'subj',name:'主观'}", 1),
    (
        "'（客观题 '+out.length+' · 简答 '+subs.length+'）'",
        "'（客观题 '+out.length+' · 主观题 '+subs.length+'）'",
        1,
    ),
    (
        'placeholder="输入题干或选项关键词，如“阿托品”“肝药酶”"',
        'placeholder="输入题干或选项关键词，如“t检验”“χ²”“OR值”"',
        1,
    ),
    (
        '<div class="sub">${esc(set.paper)} · ${esc(set.subject)} · 满分 100 分</div>\n'
        '      <div class="sub">单选 1 分 · 共 100 题 · 满分 100 分</div>',
        '<div class="sub">${esc(set.paper)} · ${esc(set.subject)} · 满分 ${totalWeight} 分</div>\n'
        '      <div class="sub">单选 1 分 · 多选 2 分 · 共 ${items.length} 题</div>',
        1,
    ),
    (
        '<div class="hint" style="padding:2px 16px 8px">全部为单选题 · 共 ${base.length} 题</div>',
        '<div class="hint" style="padding:2px 16px 8px">共 ${base.length} 题 · 含单选题与多选题</div>',
        1,
    ),
    ("/* 口解题库全部为单选题，每题 1 分 */", "/* 单选 1 分，多选 2 分 */", 1),
    (
        "练习模式选完即判题；模拟考试 90 分钟、100 题 1 分；背题模式直接看答案。",
        "练习模式选完即判题；模拟考试 90 分钟，单选 1 分、多选 2 分；背题模式直接看答案。",
        1,
    ),
]


def build(template_path, out_path):
    chapters = load_chapters()
    sets, subjective, obj_total = build_data(chapters)
    n_single = sum(1 for s in sets for q in s["questions"] if q["type"] == "single")
    n_multi = sum(1 for s in sets for q in s["questions"] if q["type"] == "multi")
    total = obj_total + len(subjective)

    src = pathlib.Path(template_path).read_text(encoding="utf-8")
    i_bank = src.find("const BANK = ")
    i_lskey = src.find("const LSKEY", i_bank)
    i_subj = src.find("const SUBJECTIVE = ", i_lskey)
    i_store = src.find("/* ---------- 存储", i_subj)
    if min(i_bank, i_lskey, i_subj, i_store) < 0:
        raise SystemExit("模板结构与预期不符：找不到 BANK / LSKEY / SUBJECTIVE / 存储 分隔点")
    # 去掉旧 BANK 与 SUBJECTIVE 数据区，只保留页面骨架
    prefix = src[:i_bank]
    mid = src[i_lskey:i_subj]
    tail = src[i_store:]
    skel = prefix + mid + tail
    skel = apply_replacements(skel, REPLACEMENTS)

    for bad in ("诊断学", "4755", "DIAGNOSTICS", "zhenduan_quiz", "阿托品", "肝药酶"):
        if bad in skel:
            raise SystemExit(f"骨架中仍有模板残留文案：{bad}")

    # 重新定位骨架三段：<script>\n 之后插 BANK；存储区注释之前插 SUBJECTIVE
    mark = "<script>\n"
    if skel.count(mark) != 1:
        raise SystemExit(f"模板中 <script> 标记数量异常：{skel.count(mark)}")
    p = skel.find(mark) + len(mark)
    t = skel.find("/* ---------- 存储")
    if t < 0 or t < p:
        raise SystemExit("骨架中找不到存储区起点")

    bank_json = dump_js({"sets": sets})
    subj_json = dump_js(subjective)
    html = (
        skel[:p]
        + "const BANK = "
        + bank_json
        + ";\n"
        + skel[p:t]
        + "const SUBJECTIVE = "
        + subj_json
        + ";\n\n"
        + skel[t:]
    )

    out_path = pathlib.Path(out_path)
    out_path.write_text(html, encoding="utf-8", newline="\n")

    print(f"已生成：{out_path}")
    print(f"章节数：{len(sets)}")
    print(f"客观题：{obj_total}（单选 {n_single} + 多选 {n_multi}）")
    print(f"主观题：{len(subjective)}（简答 6 + 计算与分析题 48）")
    print(f"总题数：{total}")
    print(f"文件大小：{out_path.stat().st_size:,} 字节 / {len(html):,} 字符")
    return html


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--template", default=str(DEFAULT_TEMPLATE))
    ap.add_argument("--out", default=str(HERE / "index.html"))
    args = ap.parse_args()
    build(args.template, args.out)