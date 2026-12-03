"""Run `python build.py` after editing catalog.json to update the site and profile README.

The one-page CV has its own editable source in resume.html. To refresh resume.pdf,
open that file in Chrome and print to PDF on A4 with backgrounds on and headers off.
"""

import json
import re
from html import escape
from pathlib import Path, PurePosixPath
from urllib.parse import quote, urlsplit


ROOT = Path(__file__).resolve().parent


def e(text):
    return escape(str(text), quote=True)


def safe_url(value, prefix=""):
    url = urlsplit(value)
    if url.scheme in ("https", "http") and url.netloc:
        return value
    if url.scheme or url.netloc or value.startswith(("/", "\\")) or "\\" in value or ".." in PurePosixPath(url.path).parts:
        raise ValueError(f"Expected a project-relative path or web URL: {value}")
    return prefix + quote(value, safe="/#?=&%")


def ident(value):
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", value):
        raise ValueError(f"Invalid project or category ID: {value}")
    return value


def paragraphs(text, cls=""):
    return "".join(f'<p class="{e(cls)}">{e(p)}</p>' for p in str(text).split("\n") if p.strip())


def picture(src, alt, prefix="", eager=False):
    loading = "eager" if eager else "lazy"
    return f'<img src="{e(safe_url(src, prefix))}" alt="{e(alt)}" loading="{loading}" decoding="async">'


def add_page(data, title, description, prefix, main, kind):
    home = prefix + "index.html"
    nav = f"""<a href="{home}#selected">代表项目</a><a href="{home}#projects">项目索引</a>"""
    github = e(safe_url(data["github"]))
    return f"""<!doctype html>
<html lang="zh-Hans"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{e(description)}"><title>{e(title)}</title>
<link rel="stylesheet" href="{prefix}assets/site.css"></head>
<body class="{kind}"><a class="skip" href="#main">跳至正文</a>
<header class="mast wrap"><a class="brand" href="{home}" aria-label="{e(data["name"])}作品集首页"><span class="mark" aria-hidden="true"></span>项目作品集</a>
<nav aria-label="主导航">{nav}<a class="external" href="{github}">GitHub<span aria-hidden="true">↗</span></a></nav></header>
<main id="main" tabindex="-1" class="wrap">{main}</main>
<footer class="wrap"><span>{e(data["name"])}<span class="foot-separator"> / </span>{e(data.get("name_en",""))}</span><a href="#main">回到顶部 ↑</a></footer>
</body></html>
"""


def project_card(project, group, featured=False):
    image = project.get("image")
    media = ""
    if image:
        media = '<div class="card-image">' + picture(image, project.get("alt", ""), eager=featured) + "</div>"
    subtitle = project.get("subtitle", "")
    category = f'<span class="category">{e(group["title"])}</span>' if featured else ""
    caption = f'<span class="subtitle">{e(subtitle)}</span>' if subtitle else ""
    result = f'<p class="card-result">{e(project["result"])}</p>' if project.get("result") else ""
    kind = "feature" if featured else "entry"
    heading = "h3" if featured else "h4"
    return f"""<article class="card {kind} {'with-image' if image else 'text-only'}">
<a href="p/{ident(project["id"])}/index.html" aria-labelledby="link-{project["id"]}">{media}
<div class="card-copy"><div class="card-meta">{category}{caption}</div>
<{heading} id="link-{project["id"]}">{e(project["title"])}<span class="arrow" aria-hidden="true">↗</span></{heading}>
{paragraphs(project.get("summary",""), "summary")}{result}</div></a></article>"""


def homepage(data, groups):
    projects = data["projects"]
    featured = [p for p in projects if p.get("featured")]
    name_en = data.get("name_en")
    mastname = f'<span class="name-en" lang="en">{e(name_en)}</span>' if name_en else ""
    hero = f"""<section class="intro" aria-label="个人简介"><div class="identity"><p class="affiliation">{e(data["affiliation"])}</p>
<h1>{e(data["name"])}</h1>{mastname}</div><div class="intro-text">{paragraphs(data["intro"])}
<a class="resume-link" href="resume.pdf">下载一页简历 <span lang="en">PDF</span> ↗</a></div></section>"""
    features = "".join(project_card(p, groups[p["group"]], True) for p in featured)
    flagship = f'<section id="selected"><div class="section-title"><h2>代表项目</h2></div><div class="features">{features}</div></section>'
    nav, sections = [], []
    for group in groups.values():
        members = [p for p in projects if p["group"] == group["id"]]
        if not members:
            continue
        anchor = "group-" + ident(group["id"])
        nav.append(f'<a href="#{anchor}">{e(group["title"])}</a>')
        compact = "".join(f'<a class="already" href="p/{ident(p["id"])}/index.html">{e(p["title"])} ↗</a>'
                          for p in members if p.get("featured"))
        rows = "".join(project_card(p,group) for p in members if not p.get("featured"))
        sections.append(f'<section class="group" id="{anchor}"><div class="group-heading"><h3>{e(group["title"])}</h3>{compact}</div><div class="entries">{rows}</div></section>')
    directory = f"""<section id="projects" class="directory"><div class="section-title"><h2>项目索引</h2><span class="count">{len(projects)} 个项目</span></div>
<div class="directory-grid"><nav class="group-nav" aria-label="项目分类">{"".join(nav)}</nav>
<div class="groups">{"".join(sections)}</div></div></section>"""
    return add_page(data, data["name"] + " · 项目作品集", data["intro"], "", hero + flagship + directory, "home")


def detail(data, project, group):
    prefix = "../../"
    subtitle = f'<p class="subtitle">{e(project["subtitle"])}</p>' if project.get("subtitle") else ""
    title = f"""<div class="trail"><a href="{prefix}index.html#projects">项目索引</a><span aria-hidden="true">/</span>
<a href="{prefix}index.html#group-{group["id"]}">{e(group["title"])}</a></div>
<header class="project-head">{subtitle}<h1>{e(project["title"])}</h1>
{paragraphs(project.get("summary",""),"project-intro")}</header>"""
    image = project.get("image")
    cover = ""
    if image:
        cover = f'<figure class="cover"><a href="{e(safe_url(image,prefix))}" aria-label="打开原图：{e(project.get("alt",""))}">{picture(image,project.get("alt",""),prefix,True)}</a></figure>'
    metrics = "".join(f'<div><dt>{e(m["label"])}</dt><dd><strong>{e(m["value"])}</strong>{paragraphs(m.get("detail",""))}</dd></div>' for m in project.get("metrics", []))
    facts = f'<dl class="metrics">{metrics}</dl>' if metrics else ""
    result = paragraphs(project.get("result",""),"detail-result")
    body = "".join(f'<section><h2>{e(part["heading"])}</h2>{paragraphs(part["text"])}</section>' for part in project.get("body", []))
    gallery = []
    for item in project.get("gallery", []):
        image = item.get("image")
        if image:
            gallery.append(f'<figure><a href="{e(safe_url(image,prefix))}" aria-label="打开原图：{e(item.get("alt",""))}">{picture(image,item.get("alt",""),prefix)}</a><figcaption>{e(item.get("caption",""))}</figcaption></figure>')
    album = '<section class="album"><h2>项目图像</h2><div>' + "".join(gallery) + "</div></section>" if gallery else ""
    links = []
    for item in project.get("links", []):
        private = '<span class="scope">需仓库权限</span>' if item.get("scope") == "private" else ""
        links.append(f'<li><a href="{e(safe_url(item["url"],prefix))}">{e(item["label"])} <span aria-hidden="true">↗</span></a>{private}</li>')
    evidence = '<section class="sources"><h2>资料与证据</h2><ul>' + "".join(links) + "</ul></section>" if links else ""
    main = title + cover + facts + f'<div class="article">{result}{body}{album}{evidence}</div>'
    return add_page(data, project["title"] + " · " + data["name"], project.get("summary",""), prefix, main, "detail")


def profile_readme(data):
    site = "https://wuhongwei-szu.github.io/wuhongwei-szu/"
    projects = data["projects"]
    featured = [project for project in projects if project["featured"]]

    def project_link(project, label):
        return f"[{label}]({site}p/{project['id']}/)"

    def row(cells):
        return "| " + " | ".join(cells) + " |"

    lines = [
        "# 吴鸿威 · Hongwei Wu", "",
        "**深圳大学 · 工程力学**", "",
        "我做机器人视觉控制、示范学习与人形运动训练，也把建筑材料的碳数据检索到原始声明的具体页和表格。这里收录了我的研究、实体机器人、机械设计和开源软件。", "",
        f"**[打开图文作品集 ↗]({site})**　·　[一页简历 PDF](resume.pdf)　·　[项目与结果出处](evidence/README.md)", "",
        "## 代表项目", "",
        row(project_link(p, f"**{p['title']}**") for p in featured),
        row("---" for p in featured),
        row(project_link(p, f"![{p['alt']}]({p['image']})") for p in featured),
        row(p["result"] for p in featured),
        row(p["summary"] for p in featured), "",
    ]
    for group in data["groups"]:
        remaining = [p for p in projects if p["group"] == group["id"] and not p["featured"]]
        if not remaining:
            continue
        lines.extend([f"## {group['title']}", "", "| 项目 | 我的工作与成果 |", "| --- | --- |"])
        for project in remaining:
            label = project_link(project, f"**{project['title']}**")
            if group["id"] in ("manipulation", "motion", "tools"):
                evidence = next((link for link in project["links"] if link["scope"] == "public"), None)
                if evidence:
                    label += f"<br>[{evidence['label']}]({evidence['url']})"
            description = project["summary"]
            if project["result"] not in description:
                description += " " + project["result"]
            lines.append(row([label, description]))
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def build(data, destination):
    groups = {ident(g["id"]):g for g in data["groups"]}
    ids = [ident(p["id"]) for p in data["projects"]]
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate project IDs")
    destination.mkdir(parents=True, exist_ok=True)
    (destination/"README.md").write_text(profile_readme(data), encoding="utf-8", newline="\n")
    (destination/"index.html").write_text(homepage(data,groups), encoding="utf-8", newline="\n")
    for project in data["projects"]:
        folder = destination/"p"/project["id"]
        folder.mkdir(parents=True, exist_ok=True)
        (folder/"index.html").write_text(detail(data,project,groups[project["group"]]), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    build(json.loads((ROOT/"catalog.json").read_text(encoding="utf-8-sig")), ROOT)
