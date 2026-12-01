#!/usr/bin/env python3
"""checklist-lint.py — validate an acceptance checklist.

Format: a header, then one section per item:
    ## C1 Short title
    type: code | ui
    verify: <command or concrete manual procedure>
    evidence: <repo-relative path>

Every item needs a `type:` and a `verify:` line. Exits 1 on any failure.
Usage: checklist-lint.py CHECKLIST.md

Spec mode (spec-text machine checks):
    checklist-lint.py --spec SPEC.md CHECKLIST.md
对规格包做四类机检（数据依据 REVIEW-COUNT-REPORT-20261129：规格文本 106 条）：
  S1 六字段覆盖：SPEC 全文须覆盖验收矩阵六维度（触发/状态/动作/预期/
     持久化/重试，同义词组任一命中）；行为矩阵表（表头含状态/情形/回执/
     条件/触发/事件/初态）表头须含动作或结果类列；CHECKLIST 每条须有
     type: 且引用 ≥1 个规格节（§n）或断言锚点（XX-An），使节级覆盖可绑定。
  S2 分支表空格：SPEC/CHECKLIST 全部 markdown 表格数据行不许空单元格，
     且列数须与表头一致（拼版/漏格事故）。
  S3 同名断言跨节不一致：无条件断言（恒/总是/一律/必然＋动作）与他处
     同动作否定断言（不/未/零/无/禁＋动作）并存即冲突（如正文称「恒上云」
     而分支表有「不回推」行）；「不恒…」式自带否定不算无条件断言。
  S4 未定义术语：「等价」作裁决术语使用（内容等价/业务等价/等价判定等）
     必须有字段级定义（等价＝…/只比…字段/字段冻结/字段闭集/逐项等值）；
     标题含「成功条件/失败条件/成功判据/失败判据」的节内须有表格或
     判据词（条件/判据/置位/断言/逐行/逐情形）。
  S5 语义完备性（规格审实证缺陷类机检；靶为多轮规格审的
     状态机语义打回类，逐条以缺陷类立规、非样本特判）：
     S5a 缺省通路：受条件守卫的破坏性操作（DELETE/删除）不许存在未被
         否定的缺省/默认参数通路（句内有不提供/无…通路/禁止/拒绝等
         否定或拒绝口径的不算通路）；
     S5b 证据不足处置：以权威快照（共同快照/权威缺行）为结案依据时，
         须有「证据不足/无法证明」情形的保守处置（不结案/不清墓碑/
         墓碑保留/保守处置）；
     S5c 回执三类：出现「逐项回执」的规格须把回执分全三类——已确认
         成功、明确（业务）拒绝、未确认；
     S5d 等价字段完备：「等价」定义区须同时写明服务端 version 的处置
         （排除/不入比较/只作条件）与字段缺失/null 的等价边界；
     S5e 取消终态：为待确认的破坏性意图定义取消动作时，须有取消的
         耐久终态口径（取消终态/取消处理中/统一收尾/取消…落盘/提交）；
     S5f 生命周期先持久化：受影响集合须跨重启识别且流程含主缓存折叠
         时，须有「折叠前先持久化受影响记录」类表述；
     S5g 相反前置顺序未分路径：墓碑判定先于归档与归档先行两向并存
  S6 反例强制闸：验收矩阵每行判据
     必须配「反例」列（故意写错的变体）与「反例断言」列（该变体跑判据
     必须失败的断言，须含失败标记词）；缺列/空格/占位符 FAIL；反例与
     判据文本相同或互为子串（不可区分）FAIL。机检只验字段在场与文本
     可区分性，反例的语义质量仍由审查判定（同 S5 诚实边界）。
  S7 证据清单冻结闸：规格包目录须有
     EVIDENCE.md 证据清单（判据 ID → 类别＋定位：文件/命令输出/基线
     哈希/反例实跑），与 SPEC 同目录、随包进 FREEZE 冻结；矩阵每个
     判据 ID 须至少有一行证据条目，缺文件/缺行/类别或定位为空 FAIL。
     审查只认证据清单内的产物，清单外证据降为记账项。
         时，须有按路径（合流/独立）分别冻结顺序的表述。
退出码：0=全过，1=有机检不通过项，2=用法/读取错误。
"""
import re
import sys

# ---------- 原单文件模式 ----------

def lint_checklist_only(path: str) -> int:
    text = open(path, encoding="utf-8").read()
    parts = re.split(r"(?m)^##\s+", text)[1:]
    items = []
    for part in parts:
        lines = part.splitlines()
        if lines and lines[0].strip():
            items.append((lines[0].strip().split()[0], part))
    if not items:
        print(f"CHECKLIST_FAIL: {path}: no '## <id>' item sections found")
        return 1
    bad = []
    for item_id, body in items:
        if not re.search(r"(?mi)^\s*type:\s*(code|ui)\s*$", body):
            bad.append(f"{item_id}: missing 'type: code|ui'")
        if not re.search(r"(?mi)^\s*verify:\s*\S+", body):
            bad.append(f"{item_id}: missing 'verify:' line")
    if bad:
        print(f"CHECKLIST_FAIL: {path}: " + "; ".join(bad))
        return 1
    print(f"CHECKLIST_OK: {path}: items={len(items)}")
    return 0

# ---------- 规格模式（--spec） ----------

DIMS = {
    "触发": ["触发", "入口", "事件", "回执", "情形", "条件", "输入",
             "trigger", "entry", "event", "receipt", "condition", "input"],
    "状态": ["状态", "初态", "情形",
             "state", "initial state", "status"],
    "动作": ["动作", "处理", "回推", "推送", "删除", "归档", "发包", "拦截", "裁决", "上云",
             "action", "process", "delete", "archive", "send", "block", "decide"],
    "预期": ["预期", "终态", "结果", "胜出", "结案",
             "expected", "final state", "result", "outcome"],
    "持久化": ["持久化", "落盘", "墓碑", "归档", "标记", "缓存", "存储", "回读",
               "persist", "tombstone", "cache", "storage", "stored"],
    "重试": ["重试", "重发", "退避", "再次授权",
             "retry", "resend", "backoff", "re-authorize"],
}
MATRIX_HINT = ["状态", "情形", "回执", "条件", "触发", "事件", "初态"]
ACTION_COL = ["动作", "处理", "回推", "推送", "归档", "墓碑", "标记", "终态",
              "结果", "缓存", "胜出", "重试", "上云", "删除"]
ACTIONS = ["上云", "回推", "推送", "上传", "发包", "删除", "归档", "置位",
           "清墓碑", "重发", "回读"]


def split_row(line: str):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [c.strip() for c in s.split("|")]


def parse_tables(text: str):
    """返回 [{line, heading, header, rows:[(lineno, cells)]}]"""
    lines = text.splitlines()
    tables = []
    heading = ""
    i = 0
    while i < len(lines):
        line = lines[i]
        m = re.match(r"^#{1,4}\s+(.*)", line)
        if m:
            heading = m.group(1).strip()
        if (line.strip().startswith("|") and i + 1 < len(lines)
                and "---" in lines[i + 1]
                and re.match(r"^\s*\|?[\s:|-]+\|?\s*$", lines[i + 1])):
            header = split_row(line)
            rows = []
            j = i + 2
            while j < len(lines) and lines[j].strip().startswith("|"):
                rows.append((j + 1, split_row(lines[j])))
                j += 1
            tables.append({"line": i + 1, "heading": heading,
                           "header": header, "rows": rows})
            i = j
        else:
            i += 1
    return tables


def sections(text: str):
    """返回 [(level, title, body)]，body 为该标题起到下一同级或更高标题前。"""
    lines = text.splitlines()
    heads = []
    for idx, line in enumerate(lines):
        m = re.match(r"^(#{1,4})\s+(.*)", line)
        if m:
            heads.append((idx, len(m.group(1)), m.group(2).strip()))
    out = []
    for k, (idx, lvl, title) in enumerate(heads):
        end = len(lines)
        for idx2, lvl2, _ in heads[k + 1:]:
            if lvl2 <= lvl:
                end = idx2
                break
        out.append((lvl, title, "\n".join(lines[idx:end])))
    return out


def check_tables(fname: str, text: str, fails: list) -> int:
    """S2 全部表格空格/列数；S1 行为矩阵表头动作列。返回表格数。"""
    tables = parse_tables(text)
    for t in tables:
        ncol = len(t["header"])
        for lineno, cells in t["rows"]:
            if len(cells) != ncol:
                fails.append(
                    f"S2 {fname}:{lineno} 表格列数={len(cells)} 与表头={ncol} 不一致"
                    f"（节「{t['heading']}」，疑拼版/漏格）")
                continue
            empty = [t["header"][c] for c, v in enumerate(cells) if v == ""]
            if empty:
                fails.append(
                    f"S2 {fname}:{lineno} 分支表空格：列「{'、'.join(empty)}」为空"
                    f"（节「{t['heading']}」）")
        header_join = "".join(t["header"])
        if any(h in header_join for h in MATRIX_HINT):
            if not any(a in header_join for a in ACTION_COL):
                fails.append(
                    f"S1 {fname}:{t['line']} 行为矩阵表（节「{t['heading']}」）表头"
                    f"缺动作/结果类列（表头：{'|'.join(t['header'])}）")
    return len(tables)


def lint_spec(spec_path: str, checklist_path: str) -> int:
    try:
        spec = open(spec_path, encoding="utf-8").read()
        chk = open(checklist_path, encoding="utf-8").read()
    except OSError as e:
        print(f"SPEC_LINT_ERROR: 读取失败：{e}")
        return 2
    fails = []

    # S1-a 六维度全文覆盖（SPEC）
    for dim, words in DIMS.items():
        if not any(w in spec for w in words):
            fails.append(f"S1 SPEC 全文未覆盖六字段维度「{dim}」"
                         f"（同义词组 {'/'.join(words)} 均未出现）")

    # S2 + S1-b 表格检查（SPEC 与 CHECKLIST）
    ntab = check_tables("SPEC", spec, fails)
    ntab += check_tables("CHECKLIST", chk, fails)

    # S3 同名断言跨节不一致
    uncond = set()
    for m in re.finditer(r"(恒|总是|一律|必然)", spec):
        if m.start() > 0 and spec[m.start() - 1] in "不未":
            continue  # 「不恒…」自带否定，不算无条件断言
        window = spec[m.end():m.end() + 10]
        for a in ACTIONS:
            if a in window:
                uncond.add(a)
    neg = set()
    for a in ACTIONS:
        if re.search(r"[不未零无禁].{0,3}" + re.escape(a), spec) or \
           re.search(r"(从不|永不|不得|禁止).{0,3}" + re.escape(a), spec):
            neg.add(a)
    for a in sorted(uncond & neg):
        fails.append(f"S3 同名断言跨节不一致：正文有无条件断言「恒/总是/一律…{a}」，"
                     f"他处又有否定断言「不/零…{a}」，同动作两处口径冲突")

    # S4-a 「等价」裁决术语须有字段级定义
    if re.search(r"(内容等价|业务等价|等价判定|判等价|等价优先|等价行|等价且|视为等价|等价收敛)", spec):
        if not re.search(r"(等价＝|等价定义|等价只比|只比.{0,8}字段|字段冻结|字段闭集|逐项等值|逐字段)", spec):
            fails.append("S4 「等价」被用作裁决术语，但全文无字段级定义"
                         "（须给出字段闭集或判据：等价＝…/只比…字段/字段冻结/逐项等值）")
    # S4-b 成功/失败条件标题节须有判据载体
    for _lvl, title, body in sections(spec):
        if re.search(r"(成功条件|失败条件|成功判据|失败判据)", title):
            if "|" not in body and not re.search(r"(条件|判据|置位|断言|逐行|逐情形)", body):
                fails.append(f"S4 标题「{title}」含成功/失败条件，但节内无表格也无判据词，"
                             f"成功/失败无字段级定义")

    # S5 语义完备性：逐条缺陷类机检，触发条件先行、
    # 未触发不置评；任一触发后要件缺失即 FAIL。
    sents = re.split(r"[。；\n]", spec)

    # S5a 缺省通路：缺省/默认 与 DELETE/删除 同句且句内无否定/拒绝口径
    neg_markers = ("不提供", "无缺省", "无此", "禁止", "不得", "拒绝",
                   "不许", "不可", "不发", "不走", "零 DELETE", "零删除")
    for s in sents:
        if re.search(r"(缺省|默认).{0,16}(DELETE|删除|deleted)", s, re.I) or \
           re.search(r"(DELETE|删除).{0,16}(缺省|默认)", s, re.I):
            if not any(m in s for m in neg_markers) and \
               not re.search(r"无.{0,6}通路", s):
                fails.append(f"S5a 缺省通路未否定：句「{s.strip()[:60]}…」"
                             f"给出缺省/默认参数的删除通路，而条件删除的"
                             f"凭据要求不许有缺省通路（须明确写无此通路）")
                break

    # S5b 证据不足处置：以共同快照/权威缺行为结案依据时须有保守处置
    if "共同快照" in spec or "权威缺行" in spec or "权威快照" in spec:
        if not (re.search(r"(证据不足|无法证明|不足以结案|未决首写)", spec)
                and re.search(r"(不结案|不清墓碑|墓碑保留|不自动结案|保守处置|待判定)", spec)):
            fails.append("S5b 以权威快照为结案依据，但全文无「证据不足/"
                         "无法证明」情形的保守处置（不结案/不清墓碑/"
                         "墓碑保留/待判定），证据未知与确有记录未分开")

    # S5c 回执三类：出现「逐项回执」须分全已确认/明确拒绝/未确认
    if "逐项回执" in spec:
        missing = []
        if not re.search(r"(已确认成功|确认成功)", spec):
            missing.append("已确认成功")
        if not re.search(r"(明确业务拒绝|明确拒绝|业务拒绝)", spec):
            missing.append("明确（业务）拒绝")
        if "未确认" not in spec:
            missing.append("未确认")
        if missing:
            fails.append(f"S5c 逐项回执未分全三类：缺 {'、'.join(missing)}"
                         f"（已确认成功/明确业务拒绝/未确认须逐类给处置"
                         f"与持久化、重试判据）")

    # S5d 等价字段完备：定义区须写明 version 处置与缺失/null 边界
    if re.search(r"(内容等价|业务等价|等价判定|判等价|等价优先|等价行|等价且|视为等价|等价收敛)", spec):
        defzone = "\n".join(
            ln for ln in spec.splitlines()
            if re.search(r"(等价(＝|=|定义|只比)|内容等价|业务等价)", ln))
        if not re.search(r"(排除.{0,10}version|version.{0,10}(不入|不参与|排除|只作)|不入业务等价|不入比较)", defzone):
            fails.append("S5d 「等价」定义区未写明服务端 version 的处置"
                         "（排除/不入比较/只作比较写入条件），跨服务"
                         "比较时 version 字段会使同内容条目判为不等价")
        if not re.search(r"(缺失与\s*`?null`?|缺失/null|缺失视为|缺失与缺失)", defzone):
            fails.append("S5d 「等价」定义区未写明字段缺失与 null 的"
                         "等价边界（缺失/null 是否等价、与空字符串的"
                         "区别），字段投影不完备")

    # S5e 取消终态：定义取消动作时须有取消的耐久终态口径
    if re.search(r"(取消删除|取消.{0,4}墓碑|待确认.{0,20}取消)", spec):
        if not re.search(r"(取消终态|取消处理中|统一收尾|取消.{0,16}(落盘|耐久提交|提交点)|终态.{0,10}取消)", spec):
            fails.append("S5e 定义了取消动作，但全文无取消的耐久终态"
                         "口径（取消终态/取消处理中/统一收尾/取消的"
                         "落盘提交点），取消中断时无可恢复终态")

    # S5f 生命周期先持久化：受影响集合＋折叠/主缓存改写＋重启 → 先持久化
    if re.search(r"受影响\s*(ID|记录|集合|条目|键)", spec) and "重启" in spec and \
       re.search(r"(折叠|写主缓存|主缓存写|主缓存写入|改写主缓存|写入主缓存)", spec):
        if not re.search(r"(折叠前.{0,12}持久化|先持久化受影响|持久化受影响(记录|集合|键)|受影响.{0,12}先持久化|主缓存.{0,8}前.{0,8}先持久化受影响)", spec):
            fails.append("S5f 受影响集合须跨重启识别且流程含主缓存折叠/改写，"
                         "但全文无「折叠前先持久化受影响记录」表述，"
                         "折叠后重启无法识别仍须先读云端的受影响 ID")

    # S5g 相反前置顺序未分路径：墓碑/删除判定先于归档与归档先行两向
    # 并存时，须有按路径（合流/独立）分别冻结顺序的表述，否则同一
    # 首次打开流程会被两条相反顺序同时约束（256 v3 B-4 类）。
    judge_first = re.search(r"(墓碑判定|墓碑裁决|删除判定)先于", spec) and \
        "不得新增归档" in spec
    archive_first = re.search(r"(归档先行|保全先行)", spec)
    scoped = re.search(r"(合流路径|独立路径).{0,60}(先|优先|最后|顺序)", spec)
    if judge_first and archive_first and not scoped:
        fails.append("S5g 墓碑判定先于归档与归档先行两向并存，但全文无"
                     "按路径（合流/独立）分别冻结事件顺序的表述，首次"
                     "打开时两条相反前置顺序无法同时成立")

    # S6 反例强制闸：验收矩阵每行须配反例＋反例断言。
    # 矩阵表识别：表头首列含「条目」且次列含「判据」，或所在节标题
    # 含「验收矩阵」。反例与判据文本相同/互为子串视为不可区分。
    fail_markers = ("失败", "不通过", "必失败", "断言失败", "FAIL", "不得通过",
                    "must fail", "fails", "does not pass", "not pass")
    placeholders = ("无", "-", "—", "同上", "TBD", "待定", "N/A", "n/a", "None")
    matrix_ids = []
    for t in parse_tables(spec):
        hdr = t["header"]
        is_matrix = (len(hdr) >= 2
                     and ("条目" in hdr[0] or "Item" in hdr[0])
                     and ("判据" in hdr[1] or "Criterion" in hdr[1])) \
            or "验收矩阵" in t["heading"] or "Acceptance matrix" in t["heading"]
        if not is_matrix:
            continue
        for _ln, cells in t["rows"]:
            if cells and re.match(r"^[A-Z]{2,}-\w+$", cells[0]):
                matrix_ids.append(cells[0])
        _ce_names = ("反例", "Counterexample")
        _ca_names = ("反例断言", "Counterexample assertion")
        if not any(c in hdr for c in _ce_names) \
                or not any(c in hdr for c in _ca_names):
            fails.append(
                f"S6 验收矩阵（节「{t['heading']}」，表头：{'|'.join(hdr)}）"
                f"缺「反例/Counterexample」或「反例断言/Counterexample assertion」列：每条判据必须配一个故意写错的"
                f"变体及该变体跑判据必须失败的断言（S6 反例强制闸）")
            continue
        ci_ce = next(i for i, c in enumerate(hdr) if c in _ce_names)
        ci_ca = next(i for i, c in enumerate(hdr) if c in _ca_names)
        for lineno, cells in t["rows"]:
            if len(cells) != len(hdr) or not cells:
                continue
            cid = cells[0]
            crit = cells[1] if len(cells) > 1 else ""
            ce = cells[ci_ce]
            ca = cells[ci_ca]
            if ce in placeholders or len(ce) < 8:
                fails.append(
                    f"S6 {cid}（SPEC:{lineno}）反例缺失或为占位符："
                    f"「{ce}」——须给出与正例可区分的故意写错变体")
                continue
            norm = lambda s: re.sub(r"[\s`，。；：、（）%]", "", s)
            if norm(ce) == norm(crit) or norm(ce) in norm(crit) \
                    or norm(crit) in norm(ce):
                fails.append(
                    f"S6 {cid}（SPEC:{lineno}）反例与判据不可区分："
                    f"反例文本与判据相同或互为子串，变体跑判据无法必失败")
            if ca in placeholders or len(ca) < 8 \
                    or not any(m in ca or m in ca.lower() for m in fail_markers):
                fails.append(
                    f"S6 {cid}（SPEC:{lineno}）反例断言缺失或无失败标记："
                    f"须写明变体跑判据必须失败的断言（含失败/不通过/"
                    f"必失败/FAIL 等标记词）")

    # S7 证据清单冻结闸：EVIDENCE.md 与 SPEC 同目录，
    # 每个矩阵判据 ID 须有证据条目（类别＋定位非空）。
    if matrix_ids:
        import os
        ev_path = os.path.join(os.path.dirname(os.path.abspath(spec_path)),
                               "EVIDENCE.md")
        if not os.path.exists(ev_path):
            fails.append(
                "S7 规格包缺 EVIDENCE.md 证据清单：规格冻结时须同步冻结"
                "证据清单（每条判据对应证据条目），审查只认清单内产物"
                "（S7 证据清单冻结闸）")
        else:
            ev_text = open(ev_path, encoding="utf-8").read()
            covered = {}
            for t in parse_tables(ev_text):
                for _ln, cells in t["rows"]:
                    if cells and re.match(r"^[A-Z]{2,}-\w+$", cells[0]):
                        kind = cells[1] if len(cells) > 1 else ""
                        loc = cells[2] if len(cells) > 2 else ""
                        if any(k in kind for k in
                               ("文件", "命令输出", "基线哈希", "反例实跑",
                                "file", "command output", "baseline hash",
                                "counterexample run")) \
                                and len(loc) >= 4:
                            covered[cells[0]] = True
            missing = [i for i in matrix_ids if i not in covered]
            if missing:
                fails.append(
                    f"S7 证据清单未覆盖判据：{'、'.join(missing)}"
                    f"（EVIDENCE.md 须逐条给出类别［文件/命令输出/"
                    f"基线哈希/反例实跑］与定位，定位为空或过短不算）")

    # S1-c CHECKLIST 条目：type + 规格节/锚点引用
    parts = re.split(r"(?m)^(#{2,3})\s+(.+)$", chk)
    items = []
    for i in range(1, len(parts), 3):
        title = parts[i + 1].strip()
        m = re.match(r"^([A-Z]{2,}-\d+)\b", title)
        if m:
            items.append((m.group(1), parts[i + 2]))
    if not items:
        fails.append("S1 CHECKLIST 未找到条目（### XX-nn 形式），验收矩阵无行可检")
    for item_id, body in items:
        if not re.search(r"(?mi)^\s*type:\s*(code|ui)\s*$", body):
            fails.append(f"S1 {item_id}: missing 'type: code|ui'")
        if not (re.search(r"§\s*\d", body) or re.search(r"[A-Z]{2,}-A\d+", body)):
            fails.append(f"S1 {item_id}: 未引用任何规格节（§n）或断言锚点（XX-An），"
                         f"六字段覆盖无从绑定到该行")

    if fails:
        for f in fails:
            print(f"SPEC_LINT_FAIL: {f}")
        print(f"SPEC_LINT_FAIL: spec={spec_path} checklist={checklist_path} fails={len(fails)}")
        return 1
    print(f"SPEC_LINT_OK: spec={spec_path} checklist={checklist_path} "
          f"tables={ntab} items={len(items)} dims=6/6")
    return 0


def main() -> int:
    if len(sys.argv) >= 2 and sys.argv[1] == "--spec":
        if len(sys.argv) != 4:
            print("usage: checklist-lint.py --spec SPEC.md CHECKLIST.md", file=sys.stderr)
            return 2
        return lint_spec(sys.argv[2], sys.argv[3])
    if len(sys.argv) != 2:
        print("usage: checklist-lint.py CHECKLIST.md | --spec SPEC.md CHECKLIST.md", file=sys.stderr)
        return 2
    return lint_checklist_only(sys.argv[1])


if __name__ == "__main__":
    sys.exit(main())
