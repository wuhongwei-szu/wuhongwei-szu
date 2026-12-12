"""HTML components and media panels shared by the public project pages."""

import json
from math import dist
from html import escape
from pathlib import Path, PurePosixPath
from urllib.parse import quote, unquote, urlsplit

from evidence.boards import joint_detections, read_tracks
from evidence.depth_tiles import INSETS, read_tiles, totals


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


def chapter_bar(markers, hz, frames, *, run=None, speed=1, steps=False):
    """Map source step numbers or zero-based MP4 frame indices to seek targets."""
    indices = [index for _, index in markers]
    if (type(hz) is not int or hz < 1 or type(frames) is not int or frames < 1
            or type(speed) is not int or speed < 1 or not indices
            or any(type(i) is not int or i < 0 or i >= frames * speed for i in indices)
            or sorted(set(indices)) != indices or any(not label.strip() for label, _ in markers)):
        raise ValueError("Check chapter order, frame bounds, frame rate and playback speed")
    buttons = []
    for label, index in markers:
        seconds = index / (speed * hz)
        # For frame-based jumps, seek inside the frame to avoid rounding back
        # to the previous presentation timestamp in the browser.
        seek = seconds if steps else (index + 0.25) / hz
        stamp = f"第 {index:,} 步" if steps else f"{seconds:.2f} 秒"
        marker = "step" if steps else "frame"
        buttons.append(f'<button type="button" data-time="{seek:.6f}" data-{marker}="{index}">'
                       f'{e(label)}<small>{stamp}</small></button>')
    label = f' data-run="{e(run)}"' if run else ""
    return (f'<div class="chapters"{label} role="group" aria-label="跳到关键画面" hidden>'
            f'{"".join(buttons)}</div>')


def video_panel(video):
    chapters = controls = readings = ""
    if "chapters" in video:
        chapters = chapter_bar(video["chapters"], video["fps"], video["frames"],
                               speed=video.get("speed", 1), steps="speed" in video)
    if "runs" in video:
        series = json.loads(project_file(video["series"]).read_bytes())
        names = [name for name, _, _ in video["runs"]]
        if not names or len(set(names)) != len(names) or set(names) != set(series):
            raise ValueError("Video runs and telemetry must correspond one-to-one")
        if video["src"] != video["runs"][0][2]:
            raise ValueError("Initial video differs from the selected run")
        jumps = video.get("stops", {})
        if set(jumps) != set(names):
            raise ValueError("Expected key frames for each run")
        buttons = []
        first_run = names[0]
        for i, (name, label, src) in enumerate(video["runs"]):
            row = series[name]
            columns = ("command", "measured", "horizontal", "lateral", "left", "right", "left_speed", "right_speed")
            sizes = {len(row[k]) for k in columns}
            if not row["hz"] > 0 or 0 in sizes or len(sizes) != 1:
                raise ValueError("Mismatched playback data")
            for side in ("left", "right"):
                for down, value in zip(row[side], row[side + "_speed"]):
                    if down not in (0, 1) or bool(down) != (value is not None) or (down and value < 0):
                        raise ValueError("Foot speeds apply to contact frames only")
            chapters += chapter_bar(jumps[name], row["hz"], len(row["command"]), run=name)
            buttons.append(toggle(label, name, i == 0))
            row["url"] = safe_url(src, "../../")
        controls = f'<div class="switch" role="group" aria-label="运动方向" hidden>{"".join(buttons)}</div>'
        readings = f"""<div id="telemetry" hidden>{embed(series)}
<div class="velocity">
<svg viewBox="0 0 132 132" role="img" aria-label="速度俯视图，虚线向上表示指令，蓝线表示当前水平速度">
  <circle cx="66" cy="66" r="60" stroke="#cad8e8" fill="#f3f7fd"/>
  <path d="M8 66H124 M66 8V124" stroke="#d6dfeb"/>
  <path class="v-command" fill="none" stroke="#172d40" stroke-width="2" stroke-dasharray="5 3"/>
  <path class="v-measured" stroke="#164abb" stroke-width="4" stroke-linecap="round"/>
  <circle class="v-tip" r="4" fill="#164abb"/><circle cx="66" cy="66" r="3" fill="#172d40"/>
</svg>
<div class="signals"><span id="step"></span><span class="target"></span><span class="measured"></span>
<span class="horizontal"></span></div></div>
<canvas width="1400" height="265" role="img" aria-label="速度随时间变化，虚线为指令，蓝色实线为沿指令方向的速度。下方两排为左右脚着地时段。"></canvas>
<label class="scrub">逐帧查看<input type="range" min="0" max="{len(series[first_run]['measured']) - 1}" value="0" aria-label="回放帧"></label>
<div class="feet"><span class="foot" id="left"></span><span class="foot" id="right"></span></div>
</div>"""
    transport = """<div class="transport" role="group" aria-label="播放控制" hidden>
<button type="button" class="play">播放</button>
<button type="button" class="prev">上一帧</button><button type="button" class="next">下一帧</button>
<select class="rate" aria-label="播放速度">
<option value="0.25">0.25×</option><option value="0.5">0.5×</option>
<option value="1" selected>1×</option><option value="2">2×</option></select>
<button type="button" class="expand">全屏</button>
</div>""" if readings else ""
    return f"""<figure class="demo player {'gait' if readings else ''}" id="replay">
{controls}<div class="movie"><video src="{e(safe_url(video['src'],'../../'))}" preload="metadata" playsinline controls
poster="{e(safe_url(video['poster'],'../../'))}" aria-label="{e(video['caption'])}"></video>{transport}</div>
{readings}{chapters}<figcaption>{e(video['caption'])}</figcaption></figure>"""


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
<div class="quick" role="group" aria-label="比较两个放稳的摆位">
<span>两次都放稳了，换着看管尖</span>
{toggle("摆位 062", "062")}{toggle("摆位 071", "071", True)}
</div>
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


def depth_panel():
    views = read_tiles()
    buttons, bands = [], []
    for px in INSETS:
        label = f"内收 {px} 像素" if px else "原轮廓"
        buttons.append(toggle(label, str(px), px == 0))
        figures = []
        for view, name in (("base", "基座相机"), ("side", "侧面相机")):
            cells = views[view][px]
            total, lost = totals(cells)
            # The same scale and framing for both crops and all three insets.
            dx, dy = (24 - 1 - max(x for x, _ in cells)), (16 - 1 - max(y for _, y in cells))
            paths = [[] for _ in range(5)]
            for (x, y), (n, missing) in cells.items():
                if n:
                    level = 0 if not missing else (4 * missing + n - 1) // n
                    paths[level].append(f"M{10*x+5*dx} {10*y+5*dy}h9v9h-9Z")
            shapes = "".join(f'<path class="level-{i}" d="{"".join(path)}"/>'
                             for i, path in enumerate(paths) if path)
            figures.append(f"""<figure>
<figcaption><b>{name}</b><strong>{lost/total:.1%}</strong> 缺深度 <span>({lost:,}/{total:,})</span></figcaption>
<svg viewBox="-4 -4 248 168" aria-hidden="true">{shapes}</svg></figure>""")
        bands.append(f'<div class="tile-pair" data-inset="{px}"><h3>{label}</h3>{"".join(figures)}</div>')
    return f"""<section id="depth" class="demo">
<h2>管架上的深度缺口，集中在边缘吗？</h2>
<p>同一次静止采集，分别圈出两幅画面里的管架。把轮廓往里收，看看靠近中心的区域还有多少位置读不到深度。</p>
<div class="switch" role="group" aria-label="选择管架轮廓的内收距离" hidden>{"".join(buttons)}</div>
<div aria-live="polite">{"".join(bands)}</div>
<div class="tile-key"><span>都有深度</span>{"".join(f'<i class="level-{i}"></i>' for i in range(5))}<span>缺得更多</span></div>
<p class="legend">每格最多 4 × 4 个采样位置，颜色表示格内缺失的比例。两幅图各自取景，未做空间配准，左右同一格不一定拍到同一处。</p>
</section>"""


def cover_panel():
    """The cropped Y-Z section and a separate full-span comparison share a datum."""
    results = json.loads((ROOT / "evidence/cover_fit.json").read_bytes())
    offset = results["shift_y_mm"]
    if offset != 13:
        raise ValueError("The enclosure section is drawn for the 13 mm revision")
    variants = (
        ("june", "6 月后盖", 0, -offset, "榫头碰到了底座的实心部分，右端短了 13 mm。"),
        ("translated_june", "平移 13 mm", offset, 0, "把旧盖的榫头移到槽里，左端就短了 13 mm。"),
        ("august", "8 月后盖", 0, 0, "榫头落在槽内，后盖两端都与底座对齐。"),
    )
    # Section at X = 1.5 mm, cropped to Z = 113…127 mm. The upper corner
    # round starts above this crop. All Y changes here are rigid translations.
    tenon = ("M-.622 121V119.6798L-2.5902 118.6346 -2.4321 118H5.7881"
             "L5.9462 118.6346 3.978 119.6798V121Z")
    slot = ("M-8 121H12.178V119.8L10.178 118.738 10.4116 117.8H18.9444"
            "L19.178 118.738 17.178 119.8V121H22.178V112H-8Z")
    buttons, panels = [], []
    for key, label, low, high, note in variants:
        row = results[key]
        volume = row["overlap_mm3"]
        if ((low, high) != (row["low_edge_delta_mm"], row["high_edge_delta_mm"]) or
                row["removed_mm3"] != volume or volume != (54.76437 if high else 0)):
            raise ValueError("CAD measurement and illustration differ")
        shift = offset + high
        buttons.append(toggle(label, key, not buttons))
        value = f"{volume:.2f} mm³ 重叠" if volume else "无实体重叠"
        panels.append(f"""<figure data-lid="{key}">
<h3>{label}</h3>
<svg viewBox="0 0 32 14" role="img" aria-label="{e(label)}的局部剖面。{e(note)}">
<g transform="translate(8 127) scale(1 -1)">
<path fill="#294c73" d="{slot}"/>
<path fill="#146d61" d="M-8 128H{22.178 + high:.3f}V121H-8Z"/>
<path fill="{'#de5127' if volume else '#146d61'}" transform="translate({shift} 0)" d="{tenon}"/>
</g>
<g fill="white" font-size="1.36" font-weight="600"><text x="1.2" y="3.3">后盖</text>
<text x="1.2" y="12.3">底座</text></g>
</svg>
<figcaption><b>{value}</b><span>{note}</span>
<span class="lid-width">两端对照</span>
<svg viewBox="0 0 72.178 6" aria-hidden="true">
<rect width="72.178" height="2.5" fill="#eadcc8"/>
<rect x="{low}" width="{72.178 + high - low:.3f}" height="2.5" fill="#146d61"/>
<rect y="3.5" width="72.178" height="2.5" fill="#294c73"/>
</svg></figcaption></figure>""")
    return f"""<section id="fit" class="demo">
<h2>榫头对上了，后盖就能装好吗？</h2>
<p>整理图纸时，我把 6 月和 8 月的调料盒后盖分别配到 8 月的底座上。剖面放大榫槽，两条色带对照整块后盖和底座的宽度。</p>
<div class="switch" role="group" aria-label="比较后盖版本" hidden>{"".join(buttons)}</div>
<div aria-live="polite">{"".join(panels)}</div>
<p class="legend">剖面取自底座侧壁。橙色表示两个零件占了同一块空间。重叠体积由完整三维模型计算，打印公差和实际插拔手感需要装配后再试。</p>
</section>"""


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
<a class="link" href="{url}">原件第 {e(opt['page'])} 页（PDF）↗</a></div>""")
    return f"""<section class="demo example" id="example"><div><h2>一平方米石膏板，生产阶段排放多少？</h2>
<p>{e(sample['name'])} · {e(sample['document'])}<br>总全球变暖潜势 · A1–A3</p>
<div class="switch" role="group" aria-label="石膏板厚度" hidden>{''.join(buttons)}</div></div>
<div aria-live="polite">{''.join(rows)}</div>
<p class="legend">按每平方米展示同一份声明的两组原值。切换厚度即可核对结果和页码，网页不调用模型。</p></section>"""


def orby_panel():
    """Only the demo's published synthetic rows are used here. No live chat input."""
    rows = json.loads(project_file("evidence/orby-demo.json").read_bytes())
    if ([(r["day"], r["speaker"]) for r in rows] != [(1, "a"), (1, "b"), (3, "a"), (2, "a"), (4, "a"), (5, "a")]
            or any(set(row) != {"day", "speaker", "message", "a", "b"} for row in rows)):
        raise ValueError("Unexpected synthetic conversation")
    lines = []
    for number, row in enumerate(rows, 1):
        suffix = " · 迟到" if number == 4 else ""
        lines.append(f"""<tr><th scope="row">{number}</th>
<td><small>第 {row['day']} 天 · {row['speaker'].upper()}{suffix}</small>{e(row['message'])}</td>
<td>{e(row['a'] or '未设置')}</td><td>{e(row['b'] or '未设置')}</td></tr>""")
    return f"""<section id="memory" class="demo">
<h2>第二天的消息，第四条才送到</h2>
<p>A 和 B 共用一个助手，各自记下喜欢的饮料。沿着收到消息的顺序，看看每一步后助手还记得什么。</p>
<table><caption>离线回放 · 六条合成消息，每一行都从临时数据库读回。</caption>
<thead><tr><th scope="col">序号</th><th scope="col">收到的消息</th>
<th scope="col">A 的偏好</th><th scope="col">B 的偏好</th></tr></thead>
<tbody>{"".join(lines)}</tbody></table>
<p>第 4 条来得更晚，可它说得更早。A 的记录仍是桂花茶，直到第 5 条才清空。B 的柠檬水一直保留。</p>
</section>"""


def shell_preview(project):
    # This is static HTML. Never run a terminal or read visitors' settings.
    image = picture(project["image"], project["alt"], "../../", True)
    prompt = ('<strong>🐋 主人</strong> in <b>~/lab</b> <em>main</em> 21:08')
    return f"""<figure class="shell-preview">
<div>{image}<samp>{prompt}<br><em>❯</em> <span>git status -sb<br>## main</span><br><br>{prompt}<br><em>❯ ▋</em></samp></div>
<figcaption>Big Fish Blue · 网页预览。沿用主题的默认背景、Starship 提示符和配色，目录和命令是示例。</figcaption>
</figure>"""


def project_media(project):
    if project["id"] == "big-fish":
        return shell_preview(project)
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


def check_routes(data, *, preview=False):
    """Validate the compact replay before writing any page."""
    runs = data["runs"]
    seeds = range(4001, 4021) if preview else range(3001, 3011)
    other = "preview" if preview else "timed"
    keys = {(seed, way, mode) for seed in seeds for way in ("ccw", "cw") for mode in (other, "feedback")}
    if (len(runs) != len(keys) or {(r["seed"], r["direction"], r["mode"]) for r in runs} != keys
            or (data["hz"], data["limit"], data["side_mm"], data["radius_mm"]) != (50, 1000, 3000, 400)):
        raise ValueError("Expected paired T800 square routes for both directions and all planned initial states")
    for run in runs:
        end, visits, trace = run["steps"], run["visits"], run["trace"]
        ticks = [t for t, x, y in trace]
        if (any(type(t) is not int for t in [end, *ticks, *visits]) or not 0 <= end <= data["limit"]
                or run["status"] not in ("finished", "terminated", "timeout")
                or (run["status"] == "timeout" and end != data["limit"])
                or not trace or trace[0] != [0, 0, 0]
                or any(type(n) is not int for xyz in trace for n in xyz)
                or ticks != sorted({*range(0, end+1, 5), *visits, end})
                or (run["status"] == "terminated" and end >= data["limit"])
                or len(visits) > 4 or visits != sorted(set(visits)) or any(not 1 <= t <= end for t in visits)
                or (run["status"] == "finished") != (len(visits) == 4)
                or (len(visits) == 4 and visits[-1] != end)):
            raise ValueError(f"Check T800 route steps and visits for {run['seed']} {run['direction']} {run['mode']}")

        side = data["side_mm"]
        y2 = side if run["direction"] == "ccw" else -side
        goals = [(side, 0), (side, y2), (0, y2), (0, 0)]
        index = 0
        for t, x, y in trace:
            gap = dist((x, y), goals[index]) - data["radius_mm"]
            # Nearest-mm XY can shift the distance by sqrt(0.5) mm.
            if (t in visits and gap > .708) or (t not in visits and gap < -.708):
                raise ValueError("Trace does not match the reported waypoint visits")
            if t in visits:
                index += 1
    # These two pairs are also the annotated videos. A different clip needs
    # new explanatory captions as well as a different set of states.
    seed, way = (4001, "cw") if preview else (3001, "ccw")
    demo = {r["mode"]: r["visits"] for r in runs if r["seed"] == seed and r["direction"] == way}
    expected = ({"preview": [162, 368, 571, 767], "feedback": [162, 399, 602, 798]} if preview else
                {"timed": [150], "feedback": [141, 408, 675, 900]})
    if demo != expected or (not preview and not any(
            r["seed"] == seed and r["direction"] == way and r["mode"] == "timed" and r["status"] == "timeout"
            for r in runs)):
        raise ValueError("Square video differs from the published paired replay")
    return seeds


def route_panel():
    data = json.loads(project_file("assets/routes.json").read_bytes())
    second = json.loads(project_file("assets/preview-routes.json").read_bytes())
    trials = {"timed": list(check_routes(data)), "preview": list(check_routes(second, preview=True))}

    def score(panel, mode):
        group = [r for r in panel["runs"] if r["mode"] == mode]
        return f"{sum(r['status'] == 'finished' for r in group)}/{len(group)}"

    def clip(stem, description, caption):
        mp4 = safe_url(f"assets/{stem}.mp4", "../../")
        cover = safe_url(f"assets/{stem}.png", "../../")
        return (f'<figure class="route-movie"><video src="{mp4}" poster="{cover}" muted controls playsinline '
                f'preload="none" aria-label="{e(description)}"></video><figcaption>{e(caption)}</figcaption></figure>')

    first_movie = clip("square-3001", "T800 逆时针绕行，左侧按时转向，右侧按位置纠偏",
                       "初始状态 3001 · 逆时针。右边在 18 秒到达最后一个点，随后定格。左边错过第二个点，继续走到 20 秒。")
    second_movie = clip("preview-4001", "T800 顺时针绕行，左侧提前转向，右侧进圆后转向",
                        "初始状态 4001 · 顺时针。两边都经过了四个路点。左边在 15.34 秒完成后定格，右边在 15.96 秒完成。")
    replay = dict(data, runs=data["runs"] + second["runs"], trials=trials)
    return f"""<section class="demo" id="routes">
<h2>转三个弯，能回到起点吗？</h2>
<p>同一套行走策略，走边长 3 米的正方形。20 秒内依次进入四个半径 40 厘米的圆就算完成。两段仿真都按每秒 50 帧原速回放。</p>
<div class="switch study" role="group" aria-label="选择路线实验" hidden>
{toggle("按时转还是看位置？", "timed", True)}{toggle("提前转会怎样？", "preview")}</div>
<div data-study="timed">
<p>左边按时间转弯，右边每步用仿真器给出的位置修正方向。10 组初始状态各走两个方向，按时转向完成 <strong>{score(data, 'timed')}</strong> 条，按位置纠偏完成 <strong>{score(data, 'feedback')}</strong> 条。</p>
{first_movie}</div>
<div data-study="preview">
<p>另外 20 组初始状态，两边都看位置。左边接近弯心时就可以转向，右边等进圆再转。提前转向完成 <strong>{score(second, 'preview')}</strong> 条，进圆再转完成 <strong>{score(second, 'feedback')}</strong> 条。两边都必须实际进入每个圆。</p>
{second_movie}</div>
<h3>换个起步姿态再比较</h3>
<div class="quick examples" role="group" aria-label="选择一组有代表性的路线" hidden>
<button type="button" data-start="3001" data-way="ccw">3001 · 错过第二个弯</button>
<button type="button" data-start="3004" data-way="cw">3004 · 计时反而更快</button>
<button type="button" data-start="4005" data-way="ccw">4005 · 提前转才赶上</button>
<button type="button" data-start="4015" data-way="ccw">4015 · 提前转却超时</button>
</div>
<div class="route-view" hidden>
<div class="route-select"><label>初态 <select aria-label="初始状态编号"></select></label>
<div class="switch" role="group" aria-label="绕行方向">{toggle("逆时针", "ccw", True)}{toggle("顺时针", "cw")}</div></div>
<svg viewBox="0 0 360 360" role="img" aria-label="仿真俯视图，从起点依次走到 1、2、3，再回到起点 4">
<polygon class="route-guide"/><g class="route-goals"></g>
<polyline class="route-feedback"/><polyline class="route-alternate"/>
<rect class="route-alternate" x="-7" y="-7" width="14" height="14"/><circle class="route-feedback" r="4.5"/>
</svg>
<dl aria-live="polite">
<dt class="route-alternate">按时转向</dt><dd class="alternate-note"></dd>
<dt class="route-feedback">按位置纠偏</dt><dd class="feedback-note"></dd>
</dl>
<div><div class="route-player"><button type="button" class="route-play">播放路线</button>
<label class="scrub">进度<input type="range" min="0" max="{data['limit']}" value="{data['limit']}" aria-label="两条路线的共同时间"><output></output></label></div>
<p class="legend">上方视频固定展示一对路线。切换编号和方向会更新俯视图，拖动进度可以比较同一时刻。进度到两条路线中较晚结束的时刻为止。每 5 步取一点，另保留进圆和最后有效位置。提前终止时只画到重置前。中间按步号插值，到点次数按完整轨迹计算。</p></div>
</div>{embed(replay)}</section>"""
