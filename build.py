"""Regenerate the project collection and GitHub profile from catalog.json."""

import argparse
import json
import re
from pathlib import Path

from components import boards_panel, e, picture, project_media, safe_url, trial_panel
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
    interactive = not project or any(key in project for key in ("views", "sample", "video"))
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


def homepage(data, groups):
    projects = data["projects"]
    lead = next(p for p in projects if p["id"] == "placetube")
    hero = f"""<section class="intro" aria-label="个人简介">
<div><p class="eyebrow">{e(data['handle'])}</p>
<h1>{e(data['name'])} <span lang="en">{e(data['name_en'])}</span></h1>
<p class="intro-text">{e(data['intro'])}</p>
<div class="actions"><a class="primary" href="#projects">逛逛这 {len(projects)} 个项目 ↓</a>
<a class="link" href="#selected">先看演示</a></div></div>
<figure class="hero-demo">
<video id="preview" muted playsinline loop controls preload="metadata" aria-label="PlaceTube 三视角仿真，六倍速"
src="{e(safe_url(lead['video']['src']))}" poster="{e(safe_url(lead['video']['poster']))}"></video>
<figcaption><a href="p/placetube/index.html#replay">PlaceTube · 三机位分段回放 ↗</a><span>仿真 / 6×</span></figcaption>
</figure></section>"""
    highlights = []
    for p in projects:
        if not p.get("featured"):
            continue
        s = p["spotlight"]
        pid = ident(p["id"])
        image = "assets/lca-evidence.png" if pid == "lca" else p["image"]
        alt = p["gallery"][0]["alt"] if pid == "lca" else p["alt"]
        highlights.append(f"""<article class="feature">
<a href="p/{pid}/index.html"><div class="visual {pid}">{picture(image,alt)}</div>
<div class="copy"><h3>{e(s['title'])}</h3><p>{e(s['detail'])}</p><span class="link">{e(s['action'])} →</span></div></a></article>""")
    selection = f"""<section id="selected"><div class="section-title"><h2>可以动手试试</h2>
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
<div><h4>{e(p['title'])}</h4><p>{e(p['result'])}</p></div><span aria-hidden="true">↗</span></a></li>""")
        sections.append(f"""<section class="group" id="{anchor}"><h3>{e(group['title'])}</h3>
<ul>{''.join(entries)}</ul></section>""")
    directory = f"""<section id="projects"><div class="section-title"><h2>按方向找项目</h2>
<span>{len(projects)} 个项目</span></div><div class="directory">
<nav aria-label="项目分类">{''.join(nav)}</nav><div>{''.join(sections)}</div></div></section>"""
    title = data["name"] + " · " + data["name_en"] + " · 项目集"
    return add_page(data, title, data["intro"], hero + selection + directory)


def sources(project):
    public, private = [], []
    for item in project.get("links", []):
        if item.get("scope") not in ("public", "private"):
            raise ValueError(f"Unknown source visibility for {project['id']}")
        group = private if item["scope"] == "private" else public
        group.append(f'<li><a href="{e(safe_url(item["url"],"../../"))}">{e(item["label"])} ↗</a></li>')
    result = f'<ul>{"".join(public)}</ul>' if public else ""
    if private:
        result += f'<details><summary>源码与归档（需项目权限）</summary><ul>{"".join(private)}</ul></details>'
    return f'<section id="sources" class="sources"><h2>代码和相关资料</h2>{result}</section>' if result else ""


def detail(data, project, group, next_project, holdout):
    pid = ident(project["id"])
    summary = project["summary"]
    title = f"""<nav class="trail" aria-label="所在位置"><a href="../../index.html#projects">项目索引</a><span>/</span>
<a href="../../index.html#group-{ident(group['id'])}">{e(group['title'])}</a></nav>
<header class="project-head"><p class="eyebrow">{e(project.get('subtitle',''))}</p>
<h1>{e(project['title'])}</h1>{paragraphs(summary,'project-intro')}</header>"""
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
        extra = trial_panel(holdout)
    elif pid == "pointcloud":
        extra = boards_panel()
    onward = f'<a class="onward" href="../{ident(next_project["id"])}/index.html">下一项　{e(next_project["title"])} →</a>'
    main = (title + project_media(project) + facts + extra +
            f'<div class="article">{body}{album}{sources(project)}{onward}</div>')
    return add_page(data, project["title"] + " · " + data["name"], summary, main, project)


def profile_readme(data, holdout):
    projects = {item["id"]: item for item in data["projects"]}

    def link(pid, label, anchor=""):
        return f"[{label}]({SITE}p/{ident(projects[pid]['id'])}/{anchor})"

    return f"""# 你好，我是{data['name']} 👋

{data['intro']}

**[逛逛我的项目集 ↗]({SITE})**　·　[按方向找项目]({SITE}#projects)　·　[代码、数据和实验记录](evidence/README.md)

[![PlaceTube 仿真回放，机身相机和两只手腕的视角同步播放](assets/placetube-071.gif)]({SITE}p/placetube/#replay)

这段是 **{link("placetube", "PlaceTube")}**。机器人要把一根 28 mm 的管放进 30 mm 的方孔，居中时每边只剩 1 mm。我分别适配了抓取和搬运策略，快到孔口时再让左腕相机换个角度看。换一批摆位试，**{sum(t["placed"] for t in holdout)}/{len(holdout)}** 次放稳了。再要求管子最后的姿态和孔壁间隙也合格，还有 **{sum(t["strict_end"] for t in holdout)}/{len(holdout)}** 次。{link("placetube", "切换判据看看差在哪儿 →", "#trials")}

## 机器人

- {link("t800", "T800 行走和转向", "#replay")}　换方向的时候，脚到底在迈步还是在滑？我把指令、实测速度和两只脚的接触状态放到了同一条时间轴上。
- {link("pointcloud", "真机相机和点云", "#cloud")}　从基座深度图重建桌面，再接了一台侧面相机，逐帧检查它能看清哪块棋盘。
- {link("blindpeg", "BlindPeg")}、{link("piper", "PiPER 插销")} 和 {link("stackcube", "StackCube")}　我用这几个任务试过遥操作、模仿学习、双目定位和指腹受力纠偏。
- {link("g1", "G1 羽毛球动作")}、{link("celebration", "T800 庆祝动作")} 和 {link("punch", "出拳与转身")}　从视频和参考动作出发，看看机器人能跟到哪一帧。

## 机器人之外

- {link("lca", "LCA Agent", "#example")}　做建材碳数据查询。换一块不同厚度的石膏板，答案和引用的表格都要跟着变。
- 我也做过{link("rescue", "救援机器人")}、{link("winter", "视觉运载小车")}、{link("arduino", "红外循迹搬运车")}和{link("caiwen", "菜问")}。页面里留了实物、装配和调试记录。
- 机械设计这边有{link("gyroid", "增材制造比赛做的 Gyroid 晶格护颈枕")}，还有{link("optics", "精密模压项目的资料整理")}。

## 自己也在用的小工具

- [Orby]({data["github"]}/orby)　能收语音、记偏好、发提醒的微信助手。
- [Big Fish Terminal]({data["github"]}/big-fish-terminal)　给 Windows Terminal 做的鲸鱼主题，连提示符和安装器一起打包。
- [DeepSeek Balance Widget]({data["github"]}/DeepSeekBalanceWidget)　在桌面上看余额和用量，按月补齐历史记录。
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
    pages = {"README.md": profile_readme(data, holdout), "index.html": homepage(data, groups)}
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
