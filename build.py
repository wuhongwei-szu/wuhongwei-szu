"""Regenerate the project collection and GitHub profile from catalog.json."""

import argparse
import json
import re
from pathlib import Path

from components import (
    boards_panel, cover_panel, depth_panel, e, orby_panel, picture, project_media, route_panel, safe_url, trial_panel,
)
from evidence.placetube import read_trials
from evidence.placetube_clearance import analyze as check_clearance


ROOT = Path(__file__).resolve().parent
SITE = "https://wuhongwei-szu.github.io/wuhongwei-szu/"
REPO = "https://github.com/wuhongwei-szu/wuhongwei-szu"
HUMANOID = "https://github.com/wuhongwei-szu/humanoid-robotics-portfolio"


def ident(value):
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", value):
        raise ValueError(f"Invalid project or category ID: {value}")
    return value


def paragraphs(text, cls=""):
    return "".join(f'<p class="{e(cls)}">{e(p)}</p>' for p in str(text).split("\n") if p.strip())


def add_page(data, title, description, main, project=None):
    prefix = "../../" if project else ""
    home = prefix + "index.html"
    canonical = SITE + ("p/" + ident(project["id"]) + "/" if project else "")
    image = (project or {}).get("image") or "assets/placetube-071.jpg"
    github = e(safe_url(data["github"]))
    interactive = not project or project["id"] == "caiwen" or any(key in project for key in ("views", "sample", "video"))
    script = f'<script defer src="{prefix}assets/interactive.js"></script>' if interactive else ""
    return f"""<!doctype html>
<html lang="zh-Hans">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<link rel="canonical" href="{e(canonical)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{e(canonical)}">
<meta property="og:image" content="{e(safe_url(image, SITE))}">
<link rel="icon" type="image/svg+xml" href="{prefix}assets/mark.svg">
<link rel="stylesheet" href="{prefix}assets/site.css">
{script}
</head>
<body class="{'detail' if project else 'home'}">
<a class="skip" href="#main">跳至正文</a>
<header class="mast wrap">
<a class="brand" href="{home}" aria-label="{e(data['name'])} 首页"><img src="{prefix}assets/mark.svg" width="20" height="20" alt="">Hongwei Wu</a>
<nav aria-label="主导航"><a href="{home}#selected">演示</a><a href="{home}#projects">全部项目</a><a href="{github}">GitHub ↗</a></nav>
</header>
<main id="main" class="wrap" tabindex="-1">{main}</main>
<footer class="wrap"><a href="{home}">{e(data['name'])} · {e(data['name_en'])}</a>
<a href="{home}#projects">项目集</a><a href="{REPO}/tree/main/evidence">实验记录 ↗</a><a href="#main">回到顶部 ↑</a></footer>
</body>
</html>
"""


def feature_preview(project):
    if "sample" not in project:
        return picture(project["image"], project["alt"])
    sample = project["sample"]
    rows = "".join(
        f'<div><span>{e(v["thickness"])} mm</span><strong>{e(v["value"])}</strong>'
        f'<span>第 {e(v["page"])} 页</span></div>' for v in sample["options"]
    )
    return (f'<div class="source-table"><b>{e(sample["name"])} · A1–A3</b>'
            f'<div class="column-names"><span>厚度</span><span>kg CO₂ eq/m²</span><span>来源</span></div>{rows}</div>')


def homepage(data, groups):
    projects = data["projects"]
    lead = next(p for p in projects if p["id"] == "placetube")
    hero = f"""<section class="intro" aria-label="个人简介">
<div><p class="eyebrow">{e(data['handle'])}</p>
<h1>{e(data['name'])} <span lang="en">{e(data['name_en'])}</span></h1>
<p class="intro-text">{e(data['intro'])}</p>
<div class="actions"><a class="primary" href="#projects">全部作品 ↓</a>
<a class="link" href="p/placetube/index.html#trials">看插管实验</a></div></div>
<figure class="hero-demo">
<video id="preview" muted playsinline loop controls preload="metadata" aria-label="PlaceTube 三视角仿真，六倍速"
src="{e(safe_url(lead['video']['src']))}" poster="{e(safe_url(lead['video']['poster']))}"></video>
<figcaption><a href="p/placetube/index.html#replay">PlaceTube · 双臂插管回放 →</a><span>仿真 / 6×</span></figcaption>
</figure></section>"""
    highlights = []
    for p in projects:
        if not p.get("featured"):
            continue
        s = p["spotlight"]
        pid = ident(p["id"])
        anchor = {"lca": "example", "pointcloud": "cloud", "t800": "routes"}.get(pid, "replay")
        highlights.append(f"""<article class="feature">
<a href="p/{pid}/index.html#{anchor}"><div class="visual {pid}">{feature_preview(p)}</div>
<div class="copy"><h3>{e(s['title'])}</h3><p>{e(s['detail'])}</p><span class="link">{e(s['action'])} →</span></div></a></article>""")
    selection = f"""<section id="selected"><div class="section-title"><h2>挑几个看看</h2>
<a href="{REPO}/tree/main/evidence" class="link">实验记录 ↗</a></div>
<div class="highlights">{''.join(highlights)}</div></section>"""
    nav, sections = [], []
    for group in groups.values():
        members = [p for p in projects if p["group"] == group["id"]]
        if not members:
            continue
        anchor = "group-" + ident(group["id"])
        nav.append(f'<a href="#{anchor}">{e(group["title"])}</a>')
        entries = []
        for p in members:
            image = picture(p["image"], "") if p.get("image") else ""
            entries.append(f"""<li><a href="p/{ident(p['id'])}/index.html">{image}
<div><h4>{e(p['title'])}</h4><p>{e(p.get("directory", p["result"]))}</p></div><span aria-hidden="true">↗</span></a></li>""")
        sections.append(f"""<section class="group" id="{anchor}"><h3>{e(group['title'])}</h3>
<ul>{''.join(entries)}</ul></section>""")
    directory = f"""<section id="projects"><div class="section-title"><h2>按方向找项目</h2>
<span>{len(projects)} 个项目</span></div><div class="directory">
<nav aria-label="项目分类">{''.join(nav)}</nav><div>{''.join(sections)}</div></div></section>"""
    title = data["name"] + " · " + data["name_en"] + " · 项目集"
    return add_page(data, title, data["intro"], hero + selection + directory)


def source_link(project, item):
    if item.get("scope") != "public":
        raise ValueError(f"Unknown source visibility or restricted link for {project['id']}")
    href = e(safe_url(item["url"], "../../"))
    return f'<a href="{href}">{e(item["label"])} ↗</a>'


def sources(project, *, start=0):
    items = [f'<li>{source_link(project, item)}</li>' for item in project.get("links", [])[start:]]
    if not items:
        return ""
    return f'<section id="sources" class="sources"><h2>代码和相关资料</h2><ul>{"".join(items)}</ul></section>'


def detail(data, project, group, next_project, holdout):
    pid = ident(project["id"])
    summary = project["summary"]
    primary = ""
    if project["group"] == "tools" and project.get("links"):
        primary = f'<p class="tool-link link">{source_link(project, project["links"][0])}</p>'
    title = f"""<nav class="trail" aria-label="所在位置"><a href="../../index.html#projects">项目索引</a><span>/</span>
<a href="../../index.html#group-{ident(group['id'])}">{e(group['title'])}</a></nav>
<header class="project-head"><p class="eyebrow">{e(project.get('subtitle',''))}</p>
<h1>{e(project['title'])}</h1>{paragraphs(summary,'project-intro')}{primary}</header>"""
    metrics = "".join(f'<div><dt>{e(m["label"])}</dt><dd><strong>{e(m["value"])}</strong>'
                      f'{paragraphs(m.get("detail",""))}</dd></div>' for m in project.get("metrics", []))
    facts = f'<dl class="metrics">{metrics}</dl>' if metrics else paragraphs(project["result"], "takeaway")
    body = "".join(f'<section><h2>{e(part["heading"])}</h2>{paragraphs(part["text"])}</section>\n'
                   for part in project.get("body", []))
    gallery = []
    for item in project.get("gallery", []):
        if item["image"] == project.get("image") and not any(k in project for k in ("views", "sample", "video")):
            continue
        src = e(safe_url(item["image"], "../../"))
        gallery.append(f'<figure><a href="{src}">{picture(item["image"],item["alt"],"../../")}</a>'
                       f'<figcaption>{e(item["caption"])}</figcaption></figure>')
    album = '<section class="album"><h2>图像记录</h2><div>' + "".join(gallery) + "</div></section>" if gallery else ""
    extra = ""
    if pid == "placetube":
        placed = sum(row["placed"] for row in holdout)
        strict = sum(row["strict_end"] and row["placed"] for row in holdout)
        facts = paragraphs(f"换了 {len(holdout)} 个新摆位，{placed} 次松手后管子留在孔里。"
                           f"其中 {strict} 次的深度、倾角和孔壁间隙也都合格。", "takeaway")
        extra = trial_panel(holdout)
    elif pid == "pointcloud":
        extra = depth_panel() + boards_panel()
    elif pid == "t800":
        extra = route_panel()
    elif pid == "caiwen":
        extra = cover_panel()
    elif pid == "orby":
        extra = orby_panel()
    onward = f'<a class="onward" href="../{ident(next_project["id"])}/index.html">下一项　{e(next_project["title"])} →</a>'
    main = (title + project_media(project) + facts + extra +
            f'<div class="article">{body}{album}{sources(project, start=1 if primary else 0)}{onward}</div>')
    return add_page(data, project["title"] + " · " + data["name"], summary, main, project)


def profile_readme(data):
    """Keep GitHub focused on a few demos. The catalog owns the full directory."""
    projects = {item["id"]: item for item in data["projects"]}

    def link(pid, label, anchor=""):
        return f"[{label}]({SITE}p/{ident(projects[pid]['id'])}/{anchor})"

    orby_skill = next(item["url"] for item in projects["orby"]["links"]
                      if item["url"].startswith("https://www.agensi.io/skills/"))
    preview = safe_url("assets/placetube-071.gif")
    return f"""## 你好，我是{data['name']} · {data['name_en']} 👋

我在深圳大学学工程力学，做机器人操作和人形运动。平时也写些自己用的[小工具]({SITE}#group-tools)。

[![PlaceTube 六倍速仿真回放。右手夹起试管，左腕相机靠近孔口，右手对准后松开。]({preview})]({SITE}p/placetube/#replay)

**{link("placetube", "PlaceTube")}**　管子居中时，每边只有 1 mm 余量。我让左腕相机凑近孔口，帮右手对准。{link("placetube", "松手后还稳吗？", "#trials")}

- {link("t800", "T800 走正方形", "#routes")}　同一起点，按时间转弯和看位置纠偏，哪种走法能绕一圈回来？
- {link("pointcloud", "真机点云", "#cloud")}　转动视角，看看透明管架在深度相机里缺了哪一块。
- {link("lca", "LCA Agent", "#example")}　换个石膏板厚度，跟着答案找到碳排数据在原表里的那一格。
- {link("orby", "Orby · 微信助手", "#memory")}　撤回的偏好为什么又出现了？我把记忆隔离和提醒重试做成了[两个免费技能 · Agensi]({orby_skill})。

**[全部作品 ↗]({SITE})**　·　[代码与实验记录]({REPO}/tree/main/evidence)
"""


def render_pages(data):
    """Validate the entire catalog before touching any generated files."""
    groups = {ident(g["id"]): g for g in data["groups"]}
    projects = data["projects"]
    ids = [ident(p["id"]) for p in projects]
    if len(set(ids)) != len(ids) or len(groups) != len(data["groups"]):
        raise ValueError("Duplicate project or category IDs")
    for p in projects:
        if p["group"] not in groups:
            raise ValueError(f"Unknown group {p['group']!r} for project {p['id']}")
    aliases = [ident(alias) for p in projects for alias in p.get("aliases", [])]
    if len(set(ids + aliases)) != len(ids) + len(aliases):
        raise ValueError("Project alias already used")
    trials = read_trials()
    fits = check_clearance(trials)
    holdout = [dict(row, fit=fits.get(case)) for (group, case, _), row in sorted(trials.items())
               if group == "holdout"]
    pages = {"README.md": profile_readme(data), "index.html": homepage(data, groups)}
    for i, project in enumerate(projects):
        following = projects[(i + 1) % len(projects)]
        pages[f"p/{project['id']}/index.html"] = detail(
            data, project, groups[project["group"]], following, holdout
        )
        for old in project.get("aliases", []):
            target = f"../{project['id']}/"
            pages[f"p/{old}/index.html"] = (
                '<!doctype html>\n<html lang="zh-Hans"><meta charset="utf-8">\n'
                f'<meta http-equiv="refresh" content="0;url={target}">\n'
                f'<link rel="canonical" href="{SITE}p/{project["id"]}/">\n'
                f'<title>{e(project["title"])}</title><a href="{target}index.html">{e(project["title"])}</a></html>\n'
            )
    return pages


def build(data, destination, *, check=False):
    stale = []
    for filename, content in render_pages(data).items():
        path = destination / filename
        if path.exists() and path.read_text(encoding="utf-8") == content:
            continue
        if check:
            stale.append(filename)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8", newline="\n")
    if stale:
        raise SystemExit("Run python build.py to update " + ", ".join(stale))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check generated files without writing them")
    build(json.loads((ROOT / "catalog.json").read_bytes()), ROOT, check=parser.parse_args().check)
