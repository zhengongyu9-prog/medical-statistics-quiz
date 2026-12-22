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

import official as OFFICIAL_DATA
import tables as TABLE_DATA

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
        off = OFFICIAL_DATA.OFFICIAL[idx]
        off_choices = off["choices"].split()
        if len(off_choices) != len(ch["questions"]):
            raise SystemExit(f"第 {idx} 章官方选择题答案数量与题库不符：{len(off_choices)} vs {len(ch['questions'])}")
        if len(off["subjects"]) != len(ch["subjectives"]):
            raise SystemExit(f"第 {idx} 章官方主观题答案数量与题库不符：{len(off['subjects'])} vs {len(ch['subjectives'])}")
        fixes = OFFICIAL_DATA.FIXES.get(idx, {})
        questions = []
        for j, q in enumerate(ch["questions"], 1):
            n += 1
            qtype = q.get("type", "single")
            if qtype not in ("single", "multi"):
                qtype = "single"
            answer = q["answer"]
            explanation = q["explanation"]
            fix = fixes.get(j)
            if fix:
                if "answer" in fix:
                    answer = fix["answer"]
                if "explanation" in fix:
                    explanation = fix["explanation"]
            official_ans = off_choices[j - 1]
            # 官方答案与站内判分答案不一致时，必须有明确的勘误说明
            if official_ans != answer and not (fix and fix.get("official_note")):
                raise SystemExit(f"第 {idx} 章第 {j} 题官方答案 {official_ans} 与站内答案 {answer} 不一致且未标注说明")
            tab = TABLE_DATA.TABLES.get(("obj", idx, j), {})
            item = {
                "n": n,
                "type": qtype,
                "stem": tab.get("stem", q["stem"]),
                "options": {k: q["options"][k] for k in sorted(q["options"])},
                "answer": answer,
                "explanation": explanation,
                "official": official_ans,
            }
            if tab.get("tables"):
                item["tables"] = tab["tables"]
            if fix and fix.get("official_note"):
                item["officialNote"] = fix["official_note"]
            questions.append(item)
        sets.append({
            "id": f"c{idx}",
            "paper": PAPER,
            "subject": f"第 {idx} 章 · {ch['title']} · {len(questions)} 题",
            "questions": questions,
        })
    obj_total = n
    short_nos, calc_nos = [], []
    for idx, ch in enumerate(chapters, 1):
        off_subs = OFFICIAL_DATA.OFFICIAL[idx]["subjects"]
        for j, sub in enumerate(ch["subjectives"]):
            n += 1
            if sub.get("kind") == "简答题":
                short_nos.append(n)
            else:
                calc_nos.append(n)
            oa = off_subs[j].strip()
            if not oa:
                raise SystemExit(f"第 {idx} 章第 {j + 1} 道主观题缺少官方参考答案")
            tab = TABLE_DATA.TABLES.get(("subj", idx, j + 1), {})
            sub_item = {
                "n": n,
                "p": 2,
                "s": tab.get("stem", sub["stem"]),
                "a": sub["answer"],
                "oa": oa,
            }
            if tab.get("tables"):
                sub_item["tables"] = tab["tables"]
            subjective.append(sub_item)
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
        "${TOTAL + SUBJECTIVE.length} 道题、15 章全覆盖：每道题均配教材章末二维码官方答案，客观题（${cSingle} 单选 + ${cMulti} 多选）自动判分，"
        "${SUBJECTIVE.length} 道简答与计算分析题可对照官方参考答案与详细解析，错题本与背诵模式随时切换。",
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
        "共 ${SUBJECTIVE.length} 道主观题，官方参考答案来自教材各章末二维码，点开即可对照。",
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
    (
        ".subj-answer{background:var(--card2);border-radius:14px;padding:14px 16px;margin-top:14px;font-size:14px;line-height:1.7;color:var(--sub)}",
        ".subj-answer{background:var(--card2);border-radius:14px;padding:14px 16px;margin-top:14px;font-size:14px;line-height:1.7;color:var(--sub)}\n"
        ".subj-official{background:linear-gradient(135deg,rgba(74,68,230,.08),rgba(123,92,240,.06));border:1px solid rgba(74,68,230,.24);border-radius:14px;padding:14px 16px;margin-top:14px;font-size:14px;line-height:1.75;color:var(--text)}\n"
        ".subj-official .so-h{display:flex;align-items:center;gap:8px;margin-bottom:6px;font-size:14.5px;flex-wrap:wrap}\n"
        ".subj-official .so-h span{margin-left:auto;font-size:11.5px;color:var(--sub);font-weight:500}\n"
        ".subj-detail{margin-top:12px}\n"
        ".subj-detail summary{cursor:pointer;font-size:13px;font-weight:700;color:var(--primary);padding:8px 2px;user-select:none}\n"
        ".subj-detail .subj-answer{margin-top:4px}\n"
        ".official-line{margin-top:8px;padding:8px 10px;border-radius:10px;background:rgba(74,68,230,.07);border:1px dashed rgba(74,68,230,.28);font-size:13px;line-height:1.65;color:var(--text)}\n"
        ".official-line b{color:var(--primary);font-weight:800}\n"
        ".official-warn{display:block;margin-top:3px;color:#b45309;font-size:12px;font-weight:600;line-height:1.6}\n"
        "html[data-theme=\"dark\"] .subj-official{background:rgba(123,92,240,.14);border-color:rgba(123,92,240,.42)}\n"
        "html[data-theme=\"dark\"] .official-line{background:rgba(123,92,240,.14);border-color:rgba(123,92,240,.4)}\n"
        "html[data-theme=\"dark\"] .official-warn{color:#f0b429}",
        1,
    ),
    (
        "<div class=\"subj-answer\"><b style=\"color:var(--text)\">参考答案</b>${String(q.a||\"答案待补充。\").replace(/^【参考答案】/,\"\").split(\"\\n\").map(function(t){return '<p style=\"margin:7px 0 0\">'+esc(t)+'</p>';}).join(\"\")}<span style=\"display:block;margin-top:10px;font-size:12px;color:var(--sub)\">${q.of ? \"题库原文参考答案\" : \"题库原文参考答案\"}</span></div>",
        "<div class=\"subj-official\"><div class=\"so-h\"><b>教材官方参考答案</b><span>教材章末二维码</span></div>${String(q.oa||\"官方答案待补充\").replace(/^【参考答案】/,\"\").split(\"\\n\").map(function(t){return '<p style=\"margin:7px 0 0\">'+esc(t)+'</p>';}).join(\"\")}</div>\n"
        "    <details class=\"subj-detail\"><summary>查看站内详细解析（辅助理解）</summary><div class=\"subj-answer\">${String(q.a||\"答案待补充。\").replace(/^【参考答案】/,\"\").split(\"\\n\").map(function(t){return '<p style=\"margin:7px 0 0\">'+esc(t)+'</p>';}).join(\"\")}</div></details>",
        1,
    ),
    ("含参考答案 · 点开可查看并标记掌握", "含官方参考答案 · 点开查看并标记掌握", 1),
    (
        "<div class=\"exp\"><b>解析：</b>${esc(q.explanation)}</div>`:''}",
        "${officialHtml(q)}<div class=\"exp\"><b>解析：</b>${esc(q.explanation)}</div>`:''}",
        3,
    ),
    (
        ".subj-detail .subj-answer{margin-top:4px}\n",
        ".subj-detail .subj-answer{margin-top:4px}\n"
        ".tbl-block{margin-top:14px}\n"
        ".tbl-cap{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap;font-size:13.5px;font-weight:700;color:var(--text);margin:0 2px 7px;line-height:1.5}\n"
        ".tbl-unit{font-size:12px;font-weight:500;color:var(--sub);margin-left:auto;white-space:nowrap}\n"
        ".tbl-hint{font-size:11.5px;color:var(--sub);text-align:right;margin:-2px 2px 5px;line-height:1.4}\n"
        ".tbl-wrap{overflow:auto;border:1px solid var(--line);border-radius:12px;background:var(--card);-webkit-overflow-scrolling:touch}\n"
        ".tbl-wrap.tbl-tall{max-height:460px}\n"
        ".tbl{border-collapse:collapse;width:100%;min-width:max-content;font-size:12.5px;line-height:1.5;color:var(--text)}\n"
        ".tbl th{background:var(--primary-soft);color:var(--text);font-weight:700;padding:8px 10px;text-align:center;white-space:nowrap;border-bottom:1px solid var(--line)}\n"
        ".tbl td{padding:7px 10px;text-align:center;white-space:nowrap;border-bottom:1px solid var(--line);font-variant-numeric:tabular-nums}\n"
        ".tbl tbody tr:nth-child(even) td{background:color-mix(in srgb,var(--primary-soft) 32%,transparent)}\n"
        ".tbl tr:last-child td{border-bottom:none}\n"
        ".tbl td.rowh{font-weight:600;text-align:left;position:sticky;left:0;background:var(--card);z-index:1}\n"
        ".tbl tbody tr:nth-child(even) td.rowh{background:color-mix(in srgb,var(--primary-soft) 32%,var(--card))}\n"
        ".tbl-note{font-size:12px;color:var(--sub);margin:6px 2px 0;line-height:1.55}\n",
        1,
    ),
    (
        '<div class="stem">${esc(q.stem)}</div>',
        '<div class="stem">${esc(q.stem)}${tablesHtml(q.tables)}</div>',
        2,
    ),
    (
        '<div class="sq">${esc(x.s)}</div>',
        '<div class="sq">${esc(x.s)}${x.tables&&x.tables.length?\' <span style="color:var(--primary);font-weight:600">[含数据表]\':\'\'}</div>',
        1,
    ),
    (
        '<div style="font-size:16.5px;line-height:1.7;margin-top:10px;white-space:pre-wrap">${esc(q.s)}</div>',
        '<div style="font-size:16.5px;line-height:1.7;margin-top:10px;white-space:pre-wrap">${esc(q.s)}</div>${tablesHtml(q.tables)}',
        1,
    ),
    (
        "if(kw && !toks.every(t=>(q.stem.includes(t) || Object.values(q.options).some(v=>String(v).includes(t)) || String(q.explanation||'').includes(t) || noteOf(s.id,q.n).includes(t)))) return;",
        "if(kw && !toks.every(t=>(q.stem.includes(t) || Object.values(q.options).some(v=>String(v).includes(t)) || String(q.explanation||'').includes(t) || noteOf(s.id,q.n).includes(t) || tablesText(q.tables).includes(t)))) return;",
        1,
    ),
    (
        "if(kw && !toks.every(t=>(x.s.includes(t) || String(x.a).includes(t)))) return;",
        "if(kw && !toks.every(t=>(x.s.includes(t) || String(x.a).includes(t) || tablesText(x.tables).includes(t)))) return;",
        1,
    ),
    # ===== 答题页退出导航：底部固定「← 章节」按钮 + 最后一题「完成」+ 完成卡片 =====
    (
        ".btn.small{flex:0 0 46px;font-size:18px}\n.btn:disabled{opacity:.45}",
        ".btn.small{flex:0 0 46px;font-size:18px}\n"
        ".btn:disabled{opacity:.45}\n"
        "#bExit{flex:0 0 auto;padding:0 11px;font-size:13px;font-weight:700;white-space:nowrap;background:var(--primary-soft);color:var(--primary)}\n"
        "#bFinish{flex:0 0 auto;padding:0 14px;font-size:13.5px;white-space:nowrap}\n"
        ".finish-card{margin-top:14px;padding:15px 16px;border-radius:16px;background:var(--card);border:1px solid var(--line);box-shadow:var(--shadow)}\n"
        ".finish-card b{display:block;font-size:15.5px;margin-bottom:4px}\n"
        ".finish-card .fc-sub{font-size:12.5px;color:var(--sub);line-height:1.6;margin-bottom:10px}\n"
        ".finish-card .btn{width:100%}\n"
        "@media(max-width:420px){.bottom-in{gap:6px;padding:0 10px}#bExit{padding:0 8px;font-size:12.5px}.btn.small{flex-basis:42px}#bFinish{padding:0 10px;font-size:13px}}\n",
        1,
    ),
    (
        "    back: ()=>{ clearInterval(S.timer); pushHist(); renderHome(); },",
        "    back: exitQuiz,",
        1,
    ),
    (
        "  if(S.mode==='wrong' && S.pos===0){\n"
        "    html += `<div class=\"hint\">错题重做：答对后自动从错题本移除</div>`;\n"
        "  }\n\n"
        "  $('#main').innerHTML = html;\n"
        "  document.querySelectorAll('[data-opt]').forEach(el=>el.onclick=()=>answer(el.dataset.opt));\n"
        "  const bm=$('#btnMulti'); if(bm) bm.onclick=confirmMulti;\n",
        "  if(S.mode==='wrong' && S.pos===0){\n"
        "    html += `<div class=\"hint\">错题重做：答对后自动从错题本移除</div>`;\n"
        "  }\n\n"
        "  const atLast = S.pos === total - 1;\n"
        "  const allGraded = S.mode!=='exam' && S.mode!=='recite' && S.list.every(x=>{ const rr=curRec()[x.n]; return rr && rr.ok!==null && rr.ok!==undefined; });\n"
        "  if(atLast && allGraded){\n"
        "    const doneList = S.list.map(x=>curRec()[x.n]);\n"
        "    const doneRight = doneList.filter(x=>x && x.ok).length;\n"
        "    html += `<div class=\"finish-card\" id=\"finishCard\"><b>本组题目已全部完成 🎉</b>\n"
        "      <div class=\"fc-sub\">共 ${total} 题，答对 ${doneRight} 题${doneRight<total?`，答错 ${total-doneRight} 题`:''}。</div>\n"
        "      <button class=\"btn primary\" id=\"bFinishHome\">返回题库 · 换下一章</button></div>`;\n"
        "  }\n\n"
        "  $('#main').innerHTML = html;\n"
        "  document.querySelectorAll('[data-opt]').forEach(el=>el.onclick=()=>answer(el.dataset.opt));\n"
        "  const bm=$('#btnMulti'); if(bm) bm.onclick=confirmMulti;\n"
        "  const bfh=$('#bFinishHome'); if(bfh) bfh.onclick=finishQuiz;\n",
        1,
    ),
    (
        "function renderBottom(){\n"
        "  if(S.view!=='quiz'){ $('#bottom').style.display='none'; return; }\n"
        "  $('#bottom').style.display='block';\n"
        "  const bin=$('#bottomIn');\n"
        "  if(S.mode==='exam' && !S.submitted){\n"
        "    const answered = S.list.filter(q=>{const x=curRec()[q.n]; return x&&x.sel;}).length;\n"
        "    bin.innerHTML = `<button class=\"btn small\" id=\"bPrev\">‹</button>\n"
        "      <button class=\"btn\" id=\"bSheet\">答题卡 ${answered}/${S.list.length}</button>\n"
        "      <button class=\"btn small\" id=\"bNext\">›</button>\n"
        "      <button class=\"btn primary\" id=\"bSubmit\" style=\"flex:0 0 88px\">交卷</button>`;\n"
        "    $('#bPrev').onclick=()=>go(-1); $('#bNext').onclick=()=>go(1);\n"
        "    $('#bSheet').onclick=openAnswerSheet; $('#bSubmit').onclick=()=>submitExam(false);\n"
        "    return;\n"
        "  }\n"
        "  bin.innerHTML = `<button class=\"btn small\" id=\"bPrev\">‹</button>\n"
        "    <button class=\"btn\" id=\"bSheet\">答题卡</button>\n"
        "    <button class=\"btn small\" id=\"bNote\" title=\"写笔记\">✎</button>\n"
        "    <button class=\"btn small\" id=\"bNext\">›</button>`;\n"
        "  $('#bPrev').onclick=()=>go(-1); $('#bNext').onclick=()=>go(1); $('#bSheet').onclick=openAnswerSheet;\n"
        "  const _bn=$('#bNote'); if(_bn) _bn.onclick=()=>openNoteSheet(S.set,curQ().n);\n"
        "}\n\n"
        "function go(step){",
        "function exitQuiz(){\n"
        "  if(S.mode==='exam' && !S.submitted){\n"
        "    openSheet(`<div class=\"sheet-h\"><h3>退出模拟考试？</h3><button class=\"icon-btn\" id=\"shClose\">✕</button></div>\n"
        "      <div style=\"padding:18px 16px 24px\">\n"
        "        <div style=\"font-size:14.5px;line-height:1.7\">退出后本次未交卷的模拟考试不会生成成绩，已作答记录仍会保留。</div>\n"
        "        <div style=\"display:flex;gap:10px;margin-top:18px\">\n"
        "          <button class=\"btn\" id=\"cStay\">继续考试</button>\n"
        "          <button class=\"btn primary\" id=\"cExit\">退出考试</button></div>\n"
        "      </div>`, ()=>{\n"
        "        $('#cStay').onclick=closeSheet;\n"
        "        $('#cExit').onclick=()=>{ closeSheet(); returnToChapters(); };\n"
        "      });\n"
        "    return;\n"
        "  }\n"
        "  returnToChapters();\n"
        "}\n"
        "function returnToChapters(){\n"
        "  clearInterval(S.timer); S.timer=null; pushHist(); renderHome();\n"
        "  window.scrollTo({top:0});\n"
        "}\n"
        "function finishQuiz(){\n"
        "  clearInterval(S.timer); S.timer=null; pushHist(); renderHome();\n"
        "  window.scrollTo({top:0});\n"
        "  toast(S.mode==='wrong' ? '错题重做已结束，已返回题库' : '练习已结束，已返回题库');\n"
        "}\n\n"
        "function renderBottom(){\n"
        "  if(S.view!=='quiz'){ $('#bottom').style.display='none'; return; }\n"
        "  $('#bottom').style.display='block';\n"
        "  const bin=$('#bottomIn');\n"
        "  if(S.mode==='exam' && !S.submitted){\n"
        "    const answered = S.list.filter(q=>{const x=curRec()[q.n]; return x&&x.sel;}).length;\n"
        "    bin.innerHTML = `<button class=\"btn small\" id=\"bExit\" title=\"返回章节列表\" aria-label=\"返回章节列表\">← 章节</button>\n"
        "      <button class=\"btn small\" id=\"bPrev\">‹</button>\n"
        "      <button class=\"btn\" id=\"bSheet\">答题卡 ${answered}/${S.list.length}</button>\n"
        "      <button class=\"btn small\" id=\"bNext\">›</button>\n"
        "      <button class=\"btn primary\" id=\"bSubmit\" style=\"flex:0 0 88px\">交卷</button>`;\n"
        "    $('#bExit').onclick=exitQuiz;\n"
        "    $('#bPrev').onclick=()=>go(-1); $('#bNext').onclick=()=>go(1);\n"
        "    $('#bSheet').onclick=openAnswerSheet; $('#bSubmit').onclick=()=>submitExam(false);\n"
        "    return;\n"
        "  }\n"
        "  const atLast = S.pos >= S.list.length - 1;\n"
        "  bin.innerHTML = `<button class=\"btn small\" id=\"bExit\" title=\"返回章节列表\" aria-label=\"返回章节列表\">← 章节</button>\n"
        "    <button class=\"btn small\" id=\"bPrev\">‹</button>\n"
        "    <button class=\"btn\" id=\"bSheet\">答题卡</button>\n"
        "    <button class=\"btn small\" id=\"bNote\" title=\"写笔记\">✎</button>\n"
        "    ${atLast?'<button class=\"btn primary\" id=\"bFinish\">完成</button>':'<button class=\"btn small\" id=\"bNext\">›</button>'}`;\n"
        "  $('#bExit').onclick=exitQuiz;\n"
        "  $('#bPrev').onclick=()=>go(-1); $('#bSheet').onclick=openAnswerSheet;\n"
        "  const _bn=$('#bNote'); if(_bn) _bn.onclick=()=>openNoteSheet(S.set,curQ().n);\n"
        "  const _bnx=$('#bNext'); if(_bnx) _bnx.onclick=()=>go(1);\n"
        "  const _bf=$('#bFinish'); if(_bf) _bf.onclick=finishQuiz;\n"
        "}\n\n"
        "function go(step){",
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
    # 独立站默认不含任何总站链接；只有从总站（?hub=1&back=...）进入时才显示“← 总站”
    if '.hub-btn{' not in skel:
        skel = skel.replace(
            ".ghost-btn:active{opacity:.7}",
            ".ghost-btn:active{opacity:.7}\n.hub-btn{width:auto;flex:0 0 auto;padding:0 10px;font-size:12.5px;font-weight:700;text-decoration:none;white-space:nowrap}",
        )
    hub_ctx_js = (
        "<script>\n"
        "(function(){\n"
        "  try{\n"
        "    var p=new URLSearchParams(location.search);\n"
        "    if(p.get('hub')!=='1') return;\n"
        "    var back=p.get('back')||'';\n"
        "    if(!/^https:\\/\\/zhengongyu9-prog\\.github\\.io\\/[A-Za-z0-9_.\\/-]*$/.test(back)) return;\n"
        "    var a=document.createElement('a');\n"
        "    a.className='ghost-btn hub-btn';\n"
        "    a.href=back;\n"
        "    a.title='返回我的学习总站';\n"
        "    a.setAttribute('aria-label','返回我的学习总站');\n"
        "    a.textContent='← 总站';\n"
        "    var s=document.getElementById('headSearch');\n"
        "    if(s&&s.parentNode) s.parentNode.insertBefore(a,s);\n"
        "  }catch(e){}\n"
        "})();\n"
        "</script>\n"
    )
    if skel.count("</body>") != 1:
        raise SystemExit("骨架中 </body> 数量异常")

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
    official_js = (
        "function officialHtml(q){\n"
        "  if(!q.official) return '';\n"
        "  const diff = q.official !== q.answer;\n"
        "  return `<div class=\"official-line\">📖 教材官方答案（章末二维码）：<b>${esc(q.official)}</b>${diff ? `<span class=\"official-warn\">${esc(q.officialNote||'与本站解析答案不同，请以官方答案为准')}</span>` : ''}</div>`;\n"
        "}\n"
        "function tableHtml(t){\n"
        "  const hs=t.headers||[], rows=t.rows||[];\n"
        "  let h='<div class=\"tbl-block\">';\n"
        "  if(t.title||t.unit){h+='<div class=\"tbl-cap\"><span>'+esc(t.title||'')+'</span>'+(t.unit?'<span class=\"tbl-unit\">单位：'+esc(t.unit)+'</span>':'')+'</div>';}\n"
        "  if(hs.length>5) h+='<div class=\"tbl-hint\">左右滑动查看完整表格</div>';\n"
        "  h+='<div class=\"tbl-wrap'+(rows.length>18?' tbl-tall':'')+'\"><table class=\"tbl\"><thead><tr>';\n"
        "  hs.forEach(c=>{h+='<th>'+esc(c)+'</th>';});\n"
        "  h+='</tr></thead><tbody>';\n"
        "  rows.forEach(r=>{h+='<tr>';r.forEach((c,i)=>{h+='<td'+(i===0?' class=\"rowh\"':'')+'>'+esc(String(c))+'</td>';});h+='</tr>';});\n"
        "  h+='</tbody></table></div>';\n"
        "  if(t.note) h+='<div class=\"tbl-note\">'+esc(t.note)+'</div>';\n"
        "  return h+'</div>';\n"
        "}\n"
        "function tablesHtml(ts){ return (ts||[]).map(tableHtml).join(''); }\n"
        "function tablesText(ts){ return (ts||[]).map(t=>[t.title||'',t.unit||'',(t.headers||[]).join(' '),(t.rows||[]).map(r=>r.join(' ')).join(' '),t.note||''].join(' ')).join(' '); }\n\n"
    )
    html = (
        skel[:p]
        + "const BANK = "
        + bank_json
        + ";\n"
        + skel[p:t]
        + "const SUBJECTIVE = "
        + subj_json
        + ";\n"
        + official_js
        + skel[t:]
    )
    if html.count("</body>") != 1:
        raise SystemExit("输出页面 </body> 数量异常")
    html = html.replace("</body>", hub_ctx_js + "</body>")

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