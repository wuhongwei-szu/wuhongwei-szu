"""HTML components and media panels shared by the public project pages."""

import json
from html import escape
from pathlib import Path, PurePosixPath
from urllib.parse import quote, unquote, urlsplit

from evidence.boards import joint_detections, read_tracks


ROOT = Path(__file__).resolve().parent


def e(text):
    return escape(str(text), quote=True)


def project_file(value):
    """Check local inputs while rendering, before any generated page is replaced."""
    url = urlsplit(value)
    name = unquote(url.path)
    if (url.scheme or url.netloc or name.startswith("/") or "\\" in name
            or ".." in PurePosixPath(name).parts):
        raise ValueError(f"Expected a project-relative path: {value}")
    path = (ROOT / name).resolve()
    if not path.is_relative_to(ROOT) or not path.is_file():
        raise ValueError(f"Missing project file: {value}")
    return path


def safe_url(value, prefix=""):
    url = urlsplit(value)
    if url.scheme in ("https", "http") and url.hostname and url.username is None:
        return value
    if url.path or url.scheme or url.netloc:
        project_file(value)
    elif not url.fragment:
        raise ValueError("Missing URL or local anchor")
    return prefix + quote(value, safe="/#?=&%")


def picture(src, alt, prefix="", eager=False):
    loading = "eager" if eager else "lazy"
    return f'<img src="{e(safe_url(src, prefix))}" alt="{e(alt)}" loading="{loading}" decoding="async">'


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
        steps = [step for _, step in video["chapters"]]
        if (not steps or steps[0] < 0 or sorted(set(steps)) != steps
                or video["fps"] <= 0 or video["speed"] <= 0):
            raise ValueError("Check chapter order, frame rate and playback speed")
        buttons = "".join(f'<button type="button" data-time="{step / (video["speed"] * video["fps"]):.5f}">'
                          f'{e(label)}<small>第 {step:,} 步</small></button>' for label, step in video["chapters"])
        chapters = f'<div class="chapters" hidden>{buttons}</div>'
    if "runs" in video:
        series = json.loads(project_file(video["series"]).read_bytes())
        names = [name for name, _, _ in video["runs"]]
        if not names or len(set(names)) != len(names) or set(names) != set(series):
            raise ValueError("Video runs and telemetry must correspond one-to-one")
        if video["src"] != video["runs"][0][2]:
            raise ValueError("Initial video differs from the selected run")
        buttons = []
        first_run = names[0]
        for i, (name, label, src) in enumerate(video["runs"]):
            row = series[name]
            sizes = {len(row[k]) for k in ("command", "measured", "left", "right")}
            if not row["hz"] > 0 or 0 in sizes or len(sizes) != 1:
                raise ValueError("Mismatched playback data")
            buttons.append(toggle(label, name, i == 0))
            row["url"] = safe_url(src, "../../")
        controls = f'<div class="switch" role="group" aria-label="运动方向" hidden>{"".join(buttons)}</div>'
        readings = f"""<div id="telemetry" hidden>{embed(series)}
<div class="signals"><span id="step"></span><span class="target"></span><span class="measured"></span>
<span class="foot" id="left"></span><span class="foot" id="right"></span></div>
<canvas width="1400" height="190" role="img" aria-label="速度随时间变化，虚线为指令，蓝色实线为实测，下方两排为左右脚着地时段"></canvas>
<label class="scrub">逐帧查看<input type="range" min="0" max="{len(series[first_run]['measured']) - 1}" value="0" aria-label="回放帧"></label>
</div>"""
    return f"""<figure class="demo player {'gait' if readings else ''}" id="replay">
{controls}<video src="{e(safe_url(video['src'],'../../'))}" preload="metadata" playsinline controls
poster="{e(safe_url(video['poster'],'../../'))}" aria-label="{e(video['caption'])}"></video>
{chapters}{readings}<figcaption>{e(video['caption'])}</figcaption></figure>"""


def trial_panel(rows):
    criteria = [
        ("placed", "完整放管", "同一次夹持插过 25 mm，张开起连续八步和末步均留孔。"),
        ("strict_entry", "严格首入", "同一次夹持下，闭爪时曾达到严格的深度、倾角和孔壁净空要求。"),
        ("strict_end", "严格末态", "最后一步两指张开，管件仍符合严格的深度、姿态和净空要求。"),
    ]
    buttons = "".join(toggle(f"{label}  {sum(t[key] for t in rows)}/{len(rows)}", key, i == 0)
                      for i, (key, label, _) in enumerate(criteria))
    return f"""<section id="trials" class="demo experiment" hidden>
<h2>同样 {len(rows)} 次试验，换一种判据</h2>
<p>原版 C 独立复测 · 每格一个新摆位，选中编号可查原始事件。</p>
<div class="switch" role="group" aria-label="选择判据">{buttons}</div>
<p class="criterion"></p><div class="matrix" role="group" aria-label="{len(rows)} 个摆位"></div>
<div class="legend">✓ 达标　·　– 未达标</div><output class="case-note"></output>
<figure class="fit" hidden>
<svg viewBox="0 0 240 225" aria-hidden="true">
  <rect x="40" y="31" width="160" height="160" rx="1" fill="#e7f4f1" stroke="#107568" stroke-width="1.3"/>
  <path d="M20 111H220 M120 10V211" stroke="#74889c" stroke-width=".8" stroke-dasharray="3 4"/>
  <g fill="#52687e" font-size="11" text-anchor="middle">
    <text x="40" y="211">−1</text><text x="120" y="211">0</text><text x="200" y="211">+1</text>
    <text x="17" y="35">+1</text><text x="17" y="195">−1</text><text x="218" y="16">mm</text>
  </g>
  <g class="fit-cloud" fill="#738ba3" opacity=".55"></g>
  <g class="fit-current" stroke="currentColor" fill="currentColor">
    <line stroke-width="2"/><circle class="at-mouth" r="6" fill="none" stroke-width="2"/>
    <circle class="at-tip" r="3"/>
  </g>
</svg>
<figcaption>
<h3>松手后，管子离孔壁还有多远？</h3>
<p class="fit-result"></p>
<p class="fit-xy"></p>
<p>俯视管轴。绿色方框是中心允许偏移的范围，每轴 ±1 mm。圆环表示孔口处，实心点表示管尖，灰点是其他放稳回合的管尖。</p>
<p>对比 062 和 071，看看两次都放稳了，为什么只有一次满足严格末态。</p>
</figcaption>
</figure>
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
    both = "、".join(map(str, joint_detections(tracks)))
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
<table><thead><tr><th scope="col">区域</th><th scope="col">帧 0 → {len(tracks['table']) - 1}</th>
<th scope="col">定位</th><th scope="col">完整</th></tr></thead><tbody>{''.join(rows)}</tbody></table>
<div class="legend"><i class="state-0"></i>无候选<i class="state-1"></i>仅定位<i class="state-2"></i>289 个角点齐全</div>
<p>同一侧机画面中，只有第 {both} 帧同时找齐桌面和画面右侧的角点。双机融合还需要两台相机之间的相对位姿。</p></section>"""


def example_panel(sample):
    buttons, rows = [], []
    for i, opt in enumerate(sample["options"]):
        buttons.append(toggle(f"{opt['thickness']} mm", opt["thickness"], i == 0))
        url = e(safe_url(sample["url"] + "#page=" + str(opt["page"])))
        rows.append(f"""<div class="answer" data-thickness="{e(opt['thickness'])}">
<span>{e(opt['thickness'])} mm · 第 {e(opt['group'])} 组</span>
<div><strong>{e(opt['value'])}</strong> kg CO₂ eq</div>
<a class="link" href="{url}">核对原件第 {e(opt['page'])} 页 ↗</a></div>""")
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
