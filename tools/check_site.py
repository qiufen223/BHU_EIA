#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""电气创新协会站点自检脚本

用法（在仓库根目录执行）：
    python tools/check_site.py

检查内容：
  1. HTML 里引用的站内文件（链接、图片、iframe）是否真实存在
  2. 页内锚点（href="#xxx"）是否有对应的 id
  3. notices.json / projects.json / categories.json 的语法、字段、id 重复、日期格式、标签颜色、图片与链接可达性
  4. 每个 HTML 的 charset / viewport / title / description / favicon
  5. images/ 下有没有完全没被引用的图片（仅提示，不算错误）

退出码：0 = 没有错误，1 = 存在错误（提交前必须为 0）
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

VALID_TAG_COLORS = {"blue", "green", "orange", "red", "purple"}
VALID_STATUS = {"已完成", "进行中", "概念阶段"}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
REF_RE = re.compile(r'(?:href|src)\s*=\s*"([^"]*)"', re.I)

errors: list[str] = []
warnings: list[str] = []
ref_count = 0


def err(msg: str) -> None:
    errors.append(msg)


def warn(msg: str) -> None:
    warnings.append(msg)


def rel(p: Path) -> str:
    return p.relative_to(ROOT).as_posix()


def is_external(ref: str) -> bool:
    return ref.startswith(("http://", "https://", "//"))


def resolve(base_dir: Path, ref: str) -> Path:
    """把页面内引用解析成磁盘路径"""
    ref = ref.split("#", 1)[0].split("?", 1)[0]
    return (base_dir / ref).resolve()


def check_local_ref(page: Path, page_text: str, ref: str, where: str) -> None:
    """检查一个站内引用是否存在"""
    global ref_count
    ref = ref.strip()
    if not ref or ref == "#":
        return
    if is_external(ref) or ref.startswith(("mailto:", "tel:", "javascript:", "data:")):
        return
    if "${" in ref or "{{" in ref:  # JS 模板字符串，运行时才确定，跳过
        return
    if ref.startswith("#"):  # 页内锚点
        anchor = ref[1:]
        if anchor and not re.search(rf'id="{re.escape(anchor)}"', page_text, re.I):
            err(f"{rel(page)}: 锚点不存在 → {ref}（没有 id=\"{anchor}\"）")
        return
    ref_count += 1
    target = resolve(page.parent, ref)
    if not target.exists():
        err(f"{rel(page)}: {where}指向的文件不存在 → {ref}")


# ---------------- 1 & 2 & 4：HTML ----------------
html_files = sorted(ROOT.rglob("*.html"))
if not html_files:
    err("没有找到任何 HTML 文件，路径不对？")

for page in html_files:
    text = page.read_text(encoding="utf-8", errors="replace")
    name = rel(page)

    for ref in REF_RE.findall(text):
        check_local_ref(page, text, ref, "")

    # head 基础项
    if not re.search(r'<meta[^>]+charset=["\']?utf-8', text, re.I):
        err(f"{name}: 缺少 <meta charset=\"UTF-8\">，中文可能乱码")
    if 'name="viewport"' not in text:
        err(f"{name}: 缺少 viewport，手机端会缩成一团")
    if not re.search(r"<title>[^<]+</title>", text, re.I):
        err(f"{name}: <title> 为空")
    if 'name="description"' not in text:
        warn(f"{name}: 没有 meta description，搜索和转发没有摘要")
    if 'rel="icon"' not in text:
        warn(f"{name}: 没有 favicon 声明")


# ---------------- 3：JSON 数据 ----------------
def load_json(path: Path):
    if not path.exists():
        err(f"缺少数据文件 {rel(path)}")
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        err(f"{rel(path)}: JSON 语法错误，第 {e.lineno} 行第 {e.colno} 列 → {e.msg}")
        return None


def check_json_link(path: Path, link: str, label: str) -> None:
    """JSON 里的 link：站内相对路径要存在，外链只做格式提示"""
    link = (link or "").strip()
    if link in ("", "#"):
        return
    if is_external(link):
        return
    global ref_count
    ref_count += 1
    target = resolve(ROOT, link)
    if not target.exists():
        err(f"{rel(path)}: {label} 的 link 指向不存在的文件 → {link}")


# --- notices.json ---
p = ROOT / "notices.json"
data = load_json(p)
if isinstance(data, list):
    ids: set[str] = set()
    tops = 0
    for i, item in enumerate(data):
        tag = f"第 {i + 1} 条「{item.get('title', '无标题')}」"
        if not item.get("id"):
            err(f"notices.json: {tag} 缺少 id")
        elif item["id"] in ids:
            err(f"notices.json: {tag} 的 id 重复（{item['id']}）")
        else:
            ids.add(item["id"])
        if not item.get("title"):
            err(f"notices.json: {tag} 缺少 title")
        date = item.get("date", "")
        if not DATE_RE.match(date):
            err(f"notices.json: {tag} 日期格式应为 YYYY-MM-DD → 现在写的是 {date!r}")
        color = item.get("tagColor", "")
        if color and color not in VALID_TAG_COLORS:
            err(f"notices.json: {tag} tagColor 无效（{color}），可选 {'/'.join(sorted(VALID_TAG_COLORS))}")
        if item.get("isTop") is True:
            tops += 1
        check_json_link(p, item.get("link", ""), tag)
    if tops > 1:
        warn(f"notices.json: 有 {tops} 条 isTop=true，页面上只会显示第一张置顶大卡，其余会重复渲染为普通卡片")
elif data is not None:
    err("notices.json: 顶层必须是数组 [ ... ]")

# --- projects.json ---
p = ROOT / "projects.json"
data = load_json(p)
if isinstance(data, list):
    ids = set()
    for i, item in enumerate(data):
        tag = f"第 {i + 1} 项「{item.get('name', '无名')}」"
        if not item.get("id"):
            err(f"projects.json: {tag} 缺少 id")
        elif item["id"] in ids:
            err(f"projects.json: {tag} 的 id 重复（{item['id']}）")
        else:
            ids.add(item["id"])
        if not item.get("name"):
            err(f"projects.json: {tag} 缺少 name")
        status = item.get("status")
        if status and status not in VALID_STATUS:
            err(f"projects.json: {tag} status 无效（{status}），应为 {'/'.join(sorted(VALID_STATUS))}")
        img = (item.get("image") or "").strip()
        if img:
            ref_count += 1
            if not (ROOT / "images" / img).exists():
                err(f"projects.json: {tag} 的图片 images/{img} 不存在（会显示占位图标）")
        for ach in item.get("achievements", []) or []:
            if not ach.get("text"):
                err(f"projects.json: {tag} 有成就条目缺少 text")
        check_json_link(p, item.get("link", ""), tag)
elif data is not None:
    err("projects.json: 顶层必须是数组 [ ... ]")

# --- categories.json ---
p = ROOT / "categories.json"
data = load_json(p)
if isinstance(data, list):
    for i, item in enumerate(data):
        tag = f"第 {i + 1} 项「{item.get('title', '无标题')}」"
        if not item.get("title"):
            err(f"categories.json: {tag} 缺少 title")
        check_json_link(p, item.get("link", ""), tag)
        img = (item.get("img") or "").strip()
        if img:
            ref_count += 1
            if not resolve(ROOT, img).exists():
                err(f"categories.json: {tag} 的图片不存在 → {img}")
elif data is not None:
    err("categories.json: 顶层必须是数组 [ ... ]")

# ---------------- 5：未被引用的图片 ----------------
all_text = ""
for f in html_files + sorted(ROOT.glob("*.json")):
    all_text += f.read_text(encoding="utf-8", errors="replace")

img_dir = ROOT / "images"
if img_dir.is_dir():
    for img in sorted(img_dir.iterdir()):
        if img.is_file() and img.name not in all_text:
            size_kb = img.stat().st_size / 1024
            warn(f"images/{img.name} 没有被任何页面或 JSON 引用（{size_kb:.0f}KB），可择机清理")

# ---------------- 输出 ----------------
print("=" * 58)
print("电气创新协会站点自检")
print("=" * 58)
print(f"扫描页面 {len(html_files)} 个，检查站内引用 {ref_count} 处\n")

if errors:
    print(f"✗ 错误 {len(errors)} 个（必须修完才能提交）：")
    for e in errors:
        print(f"  ✗ {e}")
    print()
if warnings:
    print(f"⚠ 提示 {len(warnings)} 条（不影响运行，建议处理）：")
    for w in warnings:
        print(f"  ⚠ {w}")
    print()
if not errors and not warnings:
    print("✓ 全部通过，没有任何问题。")
elif not errors:
    print("✓ 没有错误，可以提交。")

print("=" * 58)
sys.exit(1 if errors else 0)
