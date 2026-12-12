"""Run `python build.py` after editing catalog.json to update the site and profile README.

The Chinese and English CVs are edited in resume.html and resume-en.html.
Print each on A4 with backgrounds enabled and headers/footers disabled.
"""

import argparse
import json
import re
from html import escape
from pathlib import Path, PurePosixPath
from urllib.parse import quote, urlsplit

from evidence.boards import read_tracks
from evidence.placetube import read_trials


ROOT = Path(__file__).resolve().parent
SITE = "https://wuhongwei-szu.github.io/wuhongwei-szu/"
REPO = "https://github.com/wuhongwei-szu/wuhongwei-szu"
HUMANOID = "https://github.com/wuhongwei-szu/humanoid-robotics-portfolio"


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
<nav aria-label="主导航"><a href="{home}#selected">项目</a><a href="{home}#publication">论文</a><a href="{home}#projects">索引</a><a href="{github}">GitHub ↗</a></nav>
</header>
<main id="main" class="wrap" tabindex="-1">{main}</main>
<footer class="wrap"><a href="{home}">{e(data['name'])} · {e(data['name_en'])}</a>
<a href="{prefix}resume.pdf">简历 PDF ↗</a><a href="{REPO}/tree/main/evidence">实验记录 ↗</a><a href="#main">回到顶部 ↑</a></footer>
</body>
</html>
"""


def publication(data, home=True):
    paper = data["publication"]
    authors = ", ".join(f"<b>{e(a)}</b>" if a == data["name_en"] else e(a) for a in paper["authors"])
    action = '<a class="link" href="p/lca/index.html#example">后续研究 · 试查一份原始声明 →</a>' if home else ""
    return f"""<section class="paper" id="publication">
<div><h2>{e(paper['venue'])}</h2>
<a href="{e(safe_url(paper['url']))}" lang="en" class="track">{e(paper['track'])} ↗</a>
<p>{e(paper['status'])} · {e(paper['role'])}</p></div>
<div><h3 lang="en">{e(paper['title'])}</h3><p class="authors" lang="en">{authors}</p>
<p>{e(paper['contribution'])}</p>{action}</div></section>"""


def homepage(data, groups):
    projects = data["projects"]
    lead = next(p for p in projects if p["id"] == "placetube")
    hero = f"""<section class="intro" aria-label="个人简介">
<div><p class="eyebrow">{e(data['affiliation'])}</p>
<h1>{e(data['name'])} <span lang="en">{e(data['name_en'])}</span></h1>
<p class="intro-text">{e(data['intro'])}</p>
<div class="actions"><a class="primary" href="resume.pdf">一页简历 <small>PDF ↗</small></a>
<a class="link" href="resume-en.pdf" lang="en">English CV ↗</a><a class="link" href="#projects">全部项目 ↓</a></div></div>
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
    selection = f"""<section id="selected"><div class="section-title"><h2>代表项目</h2>
<a href="{REPO}/tree/main/evidence" class="link">数据与复算脚本 ↗</a></div>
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
    directory = f"""<section id="projects"><div class="section-title"><h2>项目索引</h2>
<span>{len(projects)} 项工作</span></div><div class="directory">
<nav aria-label="项目分类">{''.join(nav)}</nav><div>{''.join(sections)}</div></div></section>"""
    title = data["name"] + " · " + data["name_en"] + " | 机器人与 AI 智能体"
    return add_page(data, title, data["intro"], hero + publication(data) + selection + directory)


def toggle(label, value, active=False):
    return (f'<button type="button" aria-pressed="{str(active).lower()}" '
            f'data-key="{e(value)}">{e(label)}</button>')


def embed(data):
    # Keep interactive views usable when the checkout is opened offline.
    payload = json.dumps(data, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return '<script type="application/json">' + payload.replace("<", "\\u003c") + "</script>"


def video_panel(video):
    chapters = controls = readings = ""
    if "chapters" in video:
        buttons = "".join(f'<button type="button" data-time="{step / (video["speed"] * video["fps"]):.5f}">'
                          f'{e(label)}<small>第 {step:,} 步</small></button>' for label, step in video["chapters"])
        chapters = f'<div class="chapters" hidden>{buttons}</div>'
    if "runs" in video:
        series = json.loads((ROOT / video["series"]).read_bytes())
        buttons = []
        for i, (name, label, src) in enumerate(video["runs"]):
            row = series[name]
            if len({len(row[k]) for k in ("command", "measured", "left", "right")}) != 1:
                raise ValueError("Mismatched playback data")
            buttons.append(toggle(label, name, i == 0))
            row["url"] = safe_url(src, "../../")
        controls = f'<div class="switch" role="group" aria-label="运动方向" hidden>{"".join(buttons)}</div>'
        readings = f"""<div id="telemetry" hidden>{embed(series)}
<div class="signals"><span id="step"></span><span class="target"></span><span class="measured"></span>
<span class="foot" id="left"></span><span class="foot" id="right"></span></div>
<canvas width="1400" height="190" role="img" aria-label="速度随时间变化，虚线为指令，蓝色实线为实测，下方两排为左右脚着地时段"></canvas>
<label class="scrub">逐帧查看<input type="range" min="0" max="499" value="0" aria-label="回放帧"></label>
</div>"""
    return f"""<figure class="demo player {'gait' if readings else ''}" id="replay">
{controls}<video src="{e(safe_url(video['src'],'../../'))}" preload="metadata" playsinline controls
poster="{e(safe_url(video['poster'],'../../'))}" aria-label="{e(video['caption'])}"></video>
{chapters}{readings}<figcaption>{e(video['caption'])}</figcaption></figure>"""


def trial_panel():
    rows = [v for (group, _, _), v in sorted(read_trials().items()) if group == "holdout"]
    criteria = [
        ("placed", "完整放管", "同一次夹持插过 25 mm，张开起连续八步和末步均留孔。"),
        ("strict_entry", "严格首入", "同一次夹持下，闭爪时曾达到严格的深度、倾角和孔壁净空要求。"),
        ("strict_end", "严格末态", "最后一步两指张开，管件仍符合严格的深度、姿态和净空要求。"),
    ]
    buttons = "".join(toggle(f"{label}  {sum(t[key] for t in rows)}/{len(rows)}", key, i == 0)
                      for i, (key, label, _) in enumerate(criteria))
    return f"""<section id="trials" class="demo experiment" hidden>
<h2>同样 50 次试验，换一种判据</h2>
<p>原版 C 独立复测 · 每格一个新摆位，选中编号可查原始事件。</p>
<div class="switch" role="group" aria-label="选择判据">{buttons}</div>
<p class="criterion"></p><div class="matrix" role="group" aria-label="50 个摆位"></div>
<div class="legend">✓ 达标　·　– 未达标</div><output class="case-note"></output>
{embed({"rows": rows, "criteria": criteria})}</section>"""


def cloud_panel(project):
    controls = "".join(toggle(view["label"], safe_url(view["src"], "../../"), i == 0)
                       for i, view in enumerate(project["views"]))
    return f"""<figure id="cloud" class="demo">
<div class="switch" role="group" aria-label="真机操作回合" hidden>{controls}</div>
<div class="cloud-stage">{picture(project['image'],project['alt'],'../../',True)}
<canvas width="768" height="480" role="img" aria-label="机械臂与工作台的高度着色点云" hidden></canvas>
<p class="load-status" role="status" hidden></p></div>
<label class="scrub" hidden>水平旋转<input type="range" min="0" max="35" value="0" aria-label="水平角度"><output>0°</output></label>
<figcaption>基座单机深度 · 每帧取 20,000 点。蓝色较低，黄色较高。拖动切换 36 个预渲染视角，空白处保留原有深度缺口。</figcaption>
</figure>"""


def boards_panel():
    tracks = read_tracks()
    rows = []
    for label, key in [("桌面", "table"), ("画面右侧", "image-right"), ("画面左侧", "image-left")]:
        sequence = tracks[key]
        total = len(sequence)
        detected = total - sequence.count(0)
        complete = sequence.count(2)
        # One stripe per frame. Merge adjacent identical runs to keep the SVG small.
        spans, start = [], 0
        for i in range(1, total + 1):
            state = sequence[start]
            if i == total or sequence[i] != state:
                spans.append(f'<rect class="state-{state}" x="{start}" width="{i-start}" height="1"/>')
                start = i
        rows.append(f"""<tr><th scope="row">{label}</th>
<td><svg aria-hidden="true" viewBox="0 0 {total} 1" preserveAspectRatio="none">{''.join(spans)}</svg></td>
<td>{detected}/{total}</td><td>{complete}/{total}</td></tr>""")
    return f"""<section class="boards demo" id="boards"><h2>新侧机位能识别哪块棋盘？</h2>
<table><thead><tr><th scope="col">区域</th><th scope="col">帧 0 → 420</th>
<th scope="col">定位</th><th scope="col">完整</th></tr></thead><tbody>{''.join(rows)}</tbody></table>
<div class="legend"><i class="state-0"></i>无候选<i class="state-1"></i>仅定位<i class="state-2"></i>289 个角点齐全</div>
<p>同一侧机画面中，只有第 16、219、235 帧同时找齐桌面和画面右侧的角点。双机融合还需要两台相机之间的相对位姿。</p></section>"""


def example_panel(sample):
    buttons, rows = [], []
    for i, opt in enumerate(sample["options"]):
        buttons.append(toggle(f"{opt['thickness']} mm", opt["thickness"], i == 0))
        url = e(safe_url(sample["url"] + "#page=" + str(opt["page"])))
        rows.append(f"""<div class="answer" data-thickness="{opt['thickness']}">
<span>{opt['thickness']} mm · 第 {opt['group']} 组</span>
<div><strong>{e(opt['value'])}</strong> kg CO₂ eq</div>
<a class="link" href="{url}">核对原件第 {opt['page']} 页 ↗</a></div>""")
    return f"""<section class="demo example" id="example"><div><h2>一平方米石膏板，生产阶段排放多少？</h2>
<p>{e(sample['name'])} · {e(sample['document'])}<br>总全球变暖潜势 · A1–A3</p>
<div class="switch" role="group" aria-label="石膏板厚度" hidden>{''.join(buttons)}</div></div>
<div aria-live="polite">{''.join(rows)}</div>
<p class="legend">原文查表示例。切换厚度查看对应的结果组和页码，页面不调用模型。</p></section>"""


def project_media(project):
    if "views" in project:
        return cloud_panel(project)
    if "sample" in project:
        return example_panel(project["sample"])
    if "video" in project:
        return video_panel(project["video"])
    if project.get("image"):
        src = e(safe_url(project["image"], "../../"))
        caption = next((g["caption"] for g in project.get("gallery", []) if g["image"] == project["image"]), "")
        note = f'<figcaption>{e(caption)}</figcaption>' if caption else ""
        return f'<figure class="cover"><a href="{src}">{picture(project["image"],project["alt"],"../../",True)}</a>{note}</figure>'
    return ""


def sources(project):
    public, private = [], []
    for item in project.get("links", []):
        group = private if item["scope"] == "private" else public
        group.append(f'<li><a href="{e(safe_url(item["url"],"../../"))}">{e(item["label"])} ↗</a></li>')
    result = f'<ul>{"".join(public)}</ul>' if public else ""
    if private:
        result += f'<details><summary>团队资料与归档（需权限）</summary><ul>{"".join(private)}</ul></details>'
    return f'<section id="sources" class="sources"><h2>资料与证据</h2>{result}</section>' if result else ""


def detail(data, project, group):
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
        extra = trial_panel()
    elif pid == "pointcloud":
        extra = boards_panel()
    elif pid == "lca":
        extra = publication(data, home=False)
    next_project = data["projects"][(data["projects"].index(project) + 1) % len(data["projects"])]
    onward = f'<a class="onward" href="../{ident(next_project["id"])}/index.html">下一项　{e(next_project["title"])} →</a>'
    main = (title + project_media(project) + facts + extra +
            f'<div class="article">{body}{album}{sources(project)}{onward}</div>')
    return add_page(data, project["title"] + " · " + data["name"], summary, main, project)


def profile_readme(data):
    paper = data["publication"]
    names = ", ".join(f"**{a}**" if a == data["name_en"] else a for a in paper["authors"])
    projects = {p["id"]:p for p in data["projects"]}

    def link(pid, label, anchor=""):
        return f"[{label}]({SITE}p/{ident(projects[pid]['id'])}/{anchor})"

    return f"""# {data['name']} · {data['name_en']}

**深圳大学 · 工程力学**　/　Robot Learning · Humanoid Control · AI Agents

{data['intro']}

**[交互作品集]({SITE})**　·　[中文简历]({SITE}resume.pdf)　·　[English CV]({SITE}resume-en.pdf)　·　[公开数据与复算方法](evidence/README.md)

## PlaceTube　让双臂机器人把管放稳

[![PlaceTube 仿真第 071 回合，机身和双腕三路画面同步，点击查看各阶段](assets/placetube-071.gif)]({SITE}p/placetube/#replay)

直径 28 mm 的管要放进 30 mm 宽的方孔，居中时每侧只有 **1 mm** 间隙。我在 OpenArm 仿真中接入三路相机和 PICO 示范，适配抓取扩散策略的视觉编码器，再用纠正示范微调另一套搬运策略。抓取时沿参考动作实时纠偏，靠近孔口后由左腕主动取景，右手对孔下插。

**38/50 个新摆位完成放管**。从离桌到插深超过 25 mm 必须保持同一次夹持，松手后还要留在孔内。同一组试验里，有 **16/50** 在最后一帧也达到了更严的深度、姿态和孔壁净空要求。另用 4 条录制轨迹核对重构前后的控制输出，4,702 条动作一致。

{link('placetube','三机位分段回放','#replay')} · {link('placetube','逐例切换判据','#trials')} · [150 条评测记录](evidence/placetube.csv) · [用 Python 复算](evidence/placetube.py)

## 论文与 AI 智能体

**{paper['venue']} · [{paper['track']}]({paper['url']}) · {paper['status']} · {paper['role']}**

*{paper['title']}*<br>
{names}

{paper['contribution']}

后续在 {link('lca','LCA Agent')} 中，我把检索延伸到 1,528 份环境产品声明的 28,615 页原文。保持 161 个答案不变，只换错引用单元格，单看数字仍有 161/161 通过，加入证据核验后为 0/161。

{link('lca','切换石膏板厚度，核对原文页码','#example')} · [评分器对照与模型实测](evidence/lca.md)

## 机器人实验

| 项目 | 我的工作与测量结果 |
| --- | --- |
| {link('pointcloud','真机点云','#cloud')} | 接入侧面深度相机，完成四机位静止联采。回放另两条基座序列共 809 帧，逐帧核对新侧机位的[棋盘格检测](evidence/pointcloud.md)。 |
| {link('piper','PiPER 动态插销')} | 用双指受力修正倾转孔座上的下插，仿真触底从 27/48 提至 36/48。再加入边缘停压，保持 36/48，实际下插的 46 次全程腕力峰值中位数从 32.02 N 降至 9.66 N。 |
| {link('blindpeg','BlindPeg')} | 训练融合三路视觉和四路模拟触觉的右臂 ACT 策略，两批仿真连续落座 3 秒分别为 47/50 和 48/50。[遥操作与采集实现](https://github.com/wuhongwei-szu/AIRSEAI-2.0/commit/4eeb205e369ea8c9fb63c829233709eb488d0d16) |
| {link('stackcube','StackCube')} | 把双臂关节示范重定向到末端控制，调整时序后跟踪误差的 95 分位从 7.7 mm 降到 4.4 mm。 |
| {link('t800','T800 行走与转向','#replay')} | 适配 25 关节运动先验，0.75 m/s 指令下仿真直行均速 0.738 m/s，448/500 步单脚支撑。顺、逆时针转向各 1,000 步。[代码与训练曲线]({HUMANOID}) |
| {link('g1','G1 全身跟踪','#replay')} | 从单目视频恢复动作，完成 236 帧羽毛球风格跟踪。另在 T800 上复现{link('celebration','庆祝动作')}和{link('punch','快速出拳')}。 |

## 设计、制造与开源工具

- **实物与竞赛**　{link('rescue','救援机器人')} · {link('winter','视觉运载车')} · {link('arduino','循迹搬运车')} · {link('caiwen','菜问 · 嵌入式芯片与系统设计竞赛南部赛区三等奖')}
- **机械设计**　{link('additive','高教杯增材制造二等奖')} · {link('gyroid','Gyroid 晶格样件')} · {link('optics','光学玻璃精密模压成果整理')}
- **开源软件**　[Orby · 微信 AI 助手]({data['github']}/orby) · [Big Fish Terminal]({data['github']}/big-fish-terminal) · [DeepSeek Balance Widget]({data['github']}/DeepSeekBalanceWidget)
"""


def build(data, destination, *, check=False):
    groups = {ident(g["id"]):g for g in data["groups"]}
    ids = [ident(p["id"]) for p in data["projects"]]
    if len(set(ids)) != len(ids) or len(groups) != len(data["groups"]):
        raise ValueError("Duplicate project or category IDs")
    pages = {"README.md": profile_readme(data), "index.html": homepage(data, groups)}
    for p in data["projects"]:
        pages[f"p/{p['id']}/index.html"] = detail(data, p, groups[p["group"]])
    stale = []
    for filename, content in pages.items():
        path = destination / filename
        if check:
            if not path.exists() or path.read_text(encoding="utf-8") != content:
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
