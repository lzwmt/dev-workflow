#!/usr/bin/env python3
"""restate-check.py — 开工复述自动核对（阶段 6「异常才停」的机械核对件）。

比对简报与复述（RESTATED）：
  1. 简报中的基线数字（passed 数、commit 短哈希、9–64 位十六进制哈希、
     「基线/总数」类带标签总数）在复述中出现；
  2. 简报提到的文件路径在复述中出现（全路径逐字或裸文件名任一）；
  3. 简报「目标/分界/边界/切片」节里的路径与数字在复述中齐全
     （列出简报有而复述无的路径与数字，作为范围/边界冲突信号）。

锚点下限（2026-11-12 收紧）：检查提取到的真锚点（数字+条目+路径/裸文件名）
少于 5 项时判 sparse FAIL——旧版对只写全长哈希、「基线 NNN」（无 passed 字样）、
裸文件名的简报只能提出零星锚点，还白送三条「无可核」PASS，GREEN 实际空心
（实证：真锚点 0、pass=3 全为白送）。「无可核」类提示行改
NOTE、不计 pass。

零依赖（Python 3 标准库）。输出逐项 PASS/FAIL，最后一行
SUMMARY + VERDICT GREEN/RED。退出码：GREEN 为 0，RED 为 1。
"""
import argparse
import os
import re
import sys

PATH_EXTS = (".py", ".md", ".ts", ".tsx", ".js", ".jsx", ".css", ".html",
             ".json", ".yaml", ".yml", ".toml", ".sh", ".txt")
PATH_RE = re.compile(
    r"(?<![\w./-])((?:[\w.-]+/)+[\w.-]+(?:" + "|".join(re.escape(e) for e in PATH_EXTS) + r"))(?![\w/-])"
)
PASSED_RE = re.compile(r"(\d+)\s*passed", re.IGNORECASE)
# commit 短哈希：7-8 位十六进制、至少含一个 a-f 字母与一个数字、不被更长十六进制串包围
HASH_RE = re.compile(r"(?<![0-9a-fA-F])(?=[0-9a-fA-F]{7,8}(?![0-9a-fA-F]))"
                     r"(?=[0-9a-fA-F]*[a-fA-F])(?=[0-9a-fA-F]*\d)[0-9a-fA-F]{7,8}(?![0-9a-fA-F])")
# 长哈希（2026-11-12 收紧）：9–64 位十六进制整串（全长 sha1/sha256、12 位前缀等），
# 须同时含字母与数字。旧版只有 7–8 位短哈希：简报写全长 40 位哈希时，长串内部
# 任何 7–8 位都被「不被更长十六进制包围」排除，锚点为零（空心主因之一）。
FULLHASH_RE = re.compile(r"(?<![0-9a-fA-F])(?=[0-9a-fA-F]{9,64}(?![0-9a-fA-F]))"
                         r"(?=[0-9a-fA-F]*[a-fA-F])(?=[0-9a-fA-F]*\d)[0-9a-fA-F]{9,64}(?![0-9a-fA-F])")
# 带标签总数（2026-11-12 收紧）：「基线 385」「基线总数：403」类——旧版只认
# 「NNN passed」，中文简报的基线总数几乎全漏提。只认标签紧贴的 2–6 位数，
# 单个位计数（如「共 3 项」）不入锚。
TALLY_RE = re.compile(r"(?:基线(?:总数|总计)?|总数|总计|合计)\s*(?:为|是|:|：|=)?\s*(\d{2,6})(?!\d)")
# 裸文件名（2026-11-12 收紧）：简报大量以裸名引文件（accept.py、verdictlib.py:414），
# 旧 PATH_RE 要求至少一段目录 → 这类引用全漏。扩展名白名单同 PATH_RE，
# 交付物前缀豁免同 is_artifact_path；与已提全路径同名的裸名不重复入锚。
BARE_FILE_RE = re.compile(
    r"(?<![\w./-])([\w-]+\.(?:" + "|".join(re.escape(e.lstrip(".")) for e in PATH_EXTS) + r"))(?![\w/-])"
)
# 条目号（2026-11-12 收紧；增简报侧区间展开）：清单条目 C-1..C-6 式
# （单字母-数字）。多字母前缀（多字母前缀编号）靠前瞻/后顾排除，不入锚。
ITEM_RE = re.compile(r"(?<![\w-])[A-Z]-\d+(?!\d)")
# 区间展开：仅简报侧展开 X-n..X-m / X-n–X-m / X-n~X-m
# （单大写字母、n<m、跨度 ≤50；n=m 只入该条目；不合形态按现行端点提取）。
ITEM_TOKEN_RE = re.compile(
    r"(?<![\w-])(?:([A-Z])-(\d+)(?:\.\.|\u2013|~)([A-Z])-(\d+)(?!\d)|([A-Z]-\d+)(?!\d))"
)
ITEM_RANGE_MAX_SPAN = 50
APPENDIX_HEADER = "## 锚点附录（机检清单，逐字保留）"
SPARSE_WARNING_LINE = "> sparse warning: anchor count below threshold"
SECTION_HEAD_RE = re.compile(r"^#{1,4}\s+.*$", re.MULTILINE)
SCOPE_SECTION_KEYWORDS = ("目标", "分界", "边界", "切片")


ARTIFACT_PREFIXES = ("RESULT", "RESTATED", "EVIDENCE", "REPORT")

def is_artifact_path(p):
    """简报点名的交付物文件名（RESULT*/RESTATED*/EVIDENCE*/REPORT*）是本单的
    产出、不是复述须复述的范围输入；要求复述逐字复述它们会造成自指假阳性
    （R4③，2026-11-10）。"""
    base = p.rsplit("/", 1)[-1]
    return base.startswith(ARTIFACT_PREFIXES)

def path_present(p, text):
    """路径出现判据（2026-11-11）：全路径逐字出现，或裸文件名出现，
    任一即算复述引用到了该文件，返回命中形式（full/basename），都没命中返回
    None。旧判据只认全路径逐字：复述里执行者以裸文件名引用基线
    json 并准确引用其哈希前缀、证明已读到用对，仍被判 RED（假阳性实证）。"""
    if p in text:
        return "full"
    base = p.rsplit("/", 1)[-1]
    if base and base in text:
        return "basename"
    return None


def extract_paths(text):
    out = []
    for m in PATH_RE.finditer(text):
        p = m.group(1)
        if "://" not in p and p not in out:
            out.append(p)
    return out


def extract_bare_files(text, full_paths):
    """裸文件名锚点：与已提全路径同名的不重复入锚。"""
    seen = {p.rsplit("/", 1)[-1] for p in full_paths}
    out = []
    for m in BARE_FILE_RE.finditer(text):
        name = m.group(1)
        if name not in seen and name not in out:
            out.append(name)
    return out


def extract_items(text):
    out = []
    for m in ITEM_TOKEN_RE.finditer(text):
        if m.group(5) is not None:
            v = m.group(5)
            if v not in out:
                out.append(v)
        else:
            c1, n_str, c2, m_str = m.group(1), m.group(2), m.group(3), m.group(4)
            n, end = int(n_str), int(m_str)
            if c1 == c2 and n == end:
                v = "%s-%s" % (c1, n_str)
                if v not in out:
                    out.append(v)
            elif c1 == c2 and n < end and (end - n) <= ITEM_RANGE_MAX_SPAN:
                for i in range(n, end + 1):
                    v = "%s-%d" % (c1, i)
                    if v not in out:
                        out.append(v)
            else:
                for v in ("%s-%s" % (c1, n_str), "%s-%s" % (c2, m_str)):
                    if v not in out:
                        out.append(v)
    return out


def extract_baseline_numbers(text):
    """基线数字：passed 数 + 短哈希 + 长哈希 + 带标签总数。返回 [(类别, 值)]。"""
    out = []
    for m in PASSED_RE.finditer(text):
        v = "%s passed" % m.group(1)
        if ("passed", v) not in out:
            out.append(("passed", v))
    for m in HASH_RE.finditer(text):
        v = m.group(0)
        if ("hash", v) not in out:
            out.append(("hash", v))
    for m in FULLHASH_RE.finditer(text):
        v = m.group(0)
        if ("fullhash", v) not in out:
            out.append(("fullhash", v))
    for m in TALLY_RE.finditer(text):
        v = m.group(1)
        if ("tally", v) not in out:
            out.append(("tally", v))
    return out


def number_present(kind, v, restated):
    """数字锚点在复述中的出现判据：
    - passed / 短哈希：逐字出现；
    - 长哈希：全串逐字，或其前 8 位作为独立十六进制串出现（复述惯引前缀）；
    - 带标签总数：数字作为独立数值出现（不被其他数字包围）。"""
    if kind == "fullhash":
        if v in restated:
            return True
        return re.search(r"(?<![0-9a-fA-F])" + re.escape(v[:8]) + r"(?![0-9a-fA-F])",
                         restated) is not None
    if kind == "tally":
        return re.search(r"(?<!\d)" + re.escape(v) + r"(?!\d)", restated) is not None
    return v in restated


def scope_sections_text(text):
    """取标题含 目标/分界/边界/切片 的小节正文拼起来；无此小节时返回全文。"""
    heads = list(SECTION_HEAD_RE.finditer(text))
    if not heads:
        return text
    chunks = []
    for i, h in enumerate(heads):
        title = h.group(0)
        if any(k in title for k in SCOPE_SECTION_KEYWORDS):
            end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
            chunks.append(text[h.start():end])
    return "\n".join(chunks) if chunks else text


def extract_all_anchors(brief):
    """提取简报全部真锚点及交付物豁免清单（检查模式与 --emit-anchors 共用）。"""
    numbers = extract_baseline_numbers(brief)
    items = extract_items(brief)
    all_paths = extract_paths(brief)
    all_bare = extract_bare_files(brief, all_paths)
    artifacts = [p for p in all_paths if is_artifact_path(p)]
    bare_artifacts = [b for b in all_bare if is_artifact_path(b)]
    paths = [p for p in all_paths if not is_artifact_path(p)]
    bare = [b for b in all_bare if not is_artifact_path(b)]
    return numbers, items, paths, bare, artifacts, bare_artifacts


def emit_anchors_text(brief):
    """生成锚点附录节（stdout 内容，末尾含换行）。"""
    numbers, items, paths, bare, _, _ = extract_all_anchors(brief)
    anchor_count = len(numbers) + len(items) + len(paths) + len(bare)
    raw = [v for _, v in numbers] + list(items) + list(paths) + list(bare)
    seen = set()
    lines = [APPENDIX_HEADER]
    for a in raw:
        if a not in seen:
            seen.add(a)
            lines.append("- %s" % a)
    if anchor_count < 5:
        lines.append(SPARSE_WARNING_LINE)
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(
        prog="restate-check.py",
        description="复述自动核对：基线数字 / 文件路径 / 范围边界与简报逐字比对。")
    ap.add_argument("--brief", required=True, help="简报文件路径")
    ap.add_argument("--restated", required=False, help="复述文件路径（RESTATED）")
    ap.add_argument("--emit-anchors", action="store_true",
                    help="仅输出简报的锚点附录节（不要求 --restated）")
    args = ap.parse_args()

    if args.emit_anchors:
        if not os.path.isfile(args.brief):
            print("FAIL input: --brief 文件不存在: %s" % args.brief)
            return 1
        brief = open(args.brief, encoding="utf-8").read()
        sys.stdout.write(emit_anchors_text(brief))
        return 0

    if not args.restated:
        ap.error("the following arguments are required: --restated")

    for p, name in ((args.brief, "--brief"), (args.restated, "--restated")):
        if not os.path.isfile(p):
            print("FAIL input: %s 文件不存在: %s" % (name, p))
            print("SUMMARY pass=0 fail=1 missing=1")
            print("VERDICT RED")
            return 1

    brief = open(args.brief, encoding="utf-8").read()
    restated = open(args.restated, encoding="utf-8").read()
    npass = nfail = 0
    missing = []

    def emit(ok, line):
        nonlocal npass, nfail
        if ok:
            npass += 1
        else:
            nfail += 1
        print("%s %s" % ("PASS" if ok else "FAIL", line))

    def note(line):
        # 「无可核」类提示不计 pass（2026-11-12 收紧）：旧版白送 PASS 会把
        # 空心核对冲成好看的 pass 数，锚点下限也无从判起。
        print("NOTE %s" % line)

    numbers, items, paths, bare, artifacts, bare_artifacts = extract_all_anchors(brief)

    # 检查 1：基线数字逐字出现
    if not numbers:
        note("baseline-numbers: 简报未提取到 passed 数/短哈希/长哈希/带标签总数（无可核）")
    for kind, v in numbers:
        ok = number_present(kind, v, restated)
        if not ok:
            missing.append("%s %s" % (kind, v))
        emit(ok, "baseline %s %s — %s" % (kind, v, "复述中出现" if ok else "复述中缺失"))

    # 检查 1.5：清单条目号出现（C-1..C-6 式）
    if not items:
        note("items: 简报未提到条目号（无可核）")
    for v in items:
        ok = v in restated
        if not ok:
            missing.append("item %s" % v)
        emit(ok, "item %s — %s" % (v, "复述中出现" if ok else "复述中缺失"))

    # 检查 2：文件路径出现（交付物文件名除外，见 is_artifact_path）
    if artifacts or bare_artifacts:
        note("paths-artifact-exempt: 简报点名的交付物文件名不入核对（%s）"
             % ", ".join(artifacts + bare_artifacts))
    if not paths and not bare:
        note("paths: 简报未提到文件路径（无可核）")
    for p in paths:
        form = path_present(p, restated)
        ok = form is not None
        if not ok:
            missing.append("path %s" % p)
        if not ok:
            note_text = "复述中缺失"
        elif form == "basename":
            note_text = "复述中以裸文件名出现"
        else:
            note_text = "复述中出现"
        emit(ok, "path %s — %s" % (p, note_text))
    for b in bare:
        ok = b in restated
        if not ok:
            missing.append("path %s" % b)
        emit(ok, "path %s — %s" % (b, "复述中出现（裸文件名）" if ok else "复述中缺失"))

    # 检查 3：范围/边界节的路径与数字齐全
    scope = scope_sections_text(brief)
    scope_paths = [p for p in extract_paths(scope) if not is_artifact_path(p)]
    scope_numbers = extract_baseline_numbers(scope)
    miss_scope = (["path %s" % p for p in scope_paths if path_present(p, restated) is None]
                  + ["%s %s" % (k, v) for k, v in scope_numbers if not number_present(k, v, restated)])
    if not scope_paths and not scope_numbers:
        note("scope: 简报目标/分界节未提取到路径或数字（无可核）")
    elif miss_scope:
        emit(False, "scope: 简报目标/分界节有而复述无: %s" % "; ".join(miss_scope))
    else:
        emit(True, "scope: 简报目标/分界节的路径与数字在复述中齐全（%d 路径, %d 数字）"
             % (len(scope_paths), len(scope_numbers)))

    # 锚点下限（2026-11-12 收紧）：真锚点（数字 + 条目 + 路径/裸文件名）过少时，
    # 即使逐项全过，GREEN 也近乎空心——判 sparse FAIL，逼简报补「复述锚点」节
    # 或协调者走显式豁免，不许拿三五个锚点的 GREEN 放行。
    anchors = len(numbers) + len(items) + len(paths) + len(bare)
    if anchors < 5:
        emit(False, "sparse: 简报锚点过稀（数字 %d + 条目 %d + 路径 %d = %d < 5），不足以支撑 GREEN；"
             "请在简报加「复述锚点」节列明基线哈希/关键数字/关键路径"
             % (len(numbers), len(items), len(paths) + len(bare), anchors))

    verdict = "GREEN" if nfail == 0 else "RED"
    print("SUMMARY pass=%d fail=%d missing=%d" % (npass, nfail, len(missing)))
    print("VERDICT %s" % verdict)
    return 0 if nfail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
