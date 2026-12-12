"use strict";

// Each panel starts with a usable static fallback. Reveal controls only after setup.
function choices(root, select, initial) {
  const group = root.querySelector(".switch");
  const buttons = [...group.querySelectorAll("button")];
  const activate = button => {
    for (const item of buttons) item.setAttribute("aria-pressed", String(button === item));
    select(button.dataset.key);
  };
  for (const button of buttons) button.addEventListener("click", () => activate(button));
  activate(buttons.find(item => item.dataset.key === initial) || buttons[0]);
  group.hidden = false;
}

function fitDiagram(figure, rows) {
  const cloud = figure.querySelector(".fit-cloud");
  const current = figure.querySelector(".fit-current");
  const tip = current.querySelector(".at-tip");
  const mouth = current.querySelector(".at-mouth");
  const segment = current.querySelector("line");
  const coords = ([x, y]) => [120 + x * 80, 111 - y * 80];
  const setXY = (el, [x, y], suffix = "") => {
    el.setAttribute(suffix ? "x" + suffix : "cx", x);
    el.setAttribute(suffix ? "y" + suffix : "cy", y);
  };
  for (const { fit } of rows) {
    if (!fit) continue;
    const dot = document.createElementNS("http://www.w3.org/2000/svg", "circle");
    dot.setAttribute("r", 2.5);
    setXY(dot, coords(fit.tip));
    cloud.append(dot);
  }
  return ({ fit, case: id }) => {
    figure.hidden = !fit;
    if (!fit) return;
    current.style.color = fit.strict_end ? "#164abb" : "#a93410";
    setXY(tip, coords(fit.tip));
    setXY(mouth, coords(fit.mouth));
    setXY(segment, coords(fit.tip), "1");
    setXY(segment, coords(fit.mouth), "2");
    const margin = fit.clearance_mm;
    const offset = margin < 0 ? "横向超出" : "最小净空";
    figure.querySelector(".fit-result").textContent =
      id + " · " + offset + " " + Math.abs(margin).toFixed(3) + " mm";
    const xy = point => point.map(n => n.toFixed(3)).join(", ");
    figure.querySelector(".fit-xy").textContent =
      "孔口 (" + xy(fit.mouth) + ")，管尖 (" + xy(fit.tip) + ")，单位 mm。";
  };
}

function trials(root) {
  const { rows, criteria } = JSON.parse(root.querySelector("script").textContent);
  const names = {
    full_success: "完整放管",
    no_stable_grasp: "未稳持",
    held_without_reaching_target: "稳持后未到目标区",
    reached_without_same_grasp_depth: "到孔口但未同夹插过 25 mm",
  };
  const matrix = root.querySelector(".matrix");
  const shortcuts = [...root.querySelectorAll(".quick button")];
  for (const button of shortcuts) {
    const i = rows.findIndex(row => row.case === button.dataset.key);
    button.disabled = i < 0;
    if (i >= 0) button.addEventListener("click", () => show(i));
  }
  const showFit = fitDiagram(root.querySelector(".fit"), rows);
  const note = root.querySelector("output");
  let selected = rows.findIndex(row => row.case === "071");
  const cells = rows.map((row, i) => {
    const button = document.createElement("button");
    button.addEventListener("click", () => show(i));
    matrix.append(button);
    return button;
  });
  function show(i) {
    selected = i;
    const row = rows[i];
    for (const [j, button] of cells.entries()) button.setAttribute("aria-pressed", String(i === j));
    for (const button of shortcuts) button.setAttribute("aria-pressed", String(button.dataset.key === row.case));
    const events = ["摆位 " + row.case, names[row.stage], "共 " + row.steps + " 步"];
    if (row.depth_step) events.push("第 " + row.depth_step + " 步插过 25 mm");
    if (row.open_step) events.push("第 " + row.open_step + " 步张开");
    events.push(row.strict_end ? "末态严格合格" : "末态未达严格要求");
    if (row.fit) events.push("末帧插深 " + row.fit.depth_mm.toFixed(2) + " mm");
    note.textContent = events.join(" · ");
    showFit(row);
  }
  choices(root, key => {
    const [, label, description] = criteria.find(([id]) => key === id);
    root.querySelector(".criterion").textContent = description;
    for (const [i, button] of cells.entries()) {
      const row = rows[i];
      button.classList.toggle("passed", row[key]);
      button.textContent = row.case + (row[key] ? " ✓" : " –");
      button.setAttribute("aria-label", "摆位 " + row.case + "，" + label + (row[key] ? "达标" : "未达标"));
    }
    show(selected);
  });
  root.hidden = false;
}

function clouds(root) {
  const canvas = root.querySelector("canvas");
  const context = canvas.getContext("2d");
  const fallback = root.querySelector("img");
  const slider = root.querySelector("input");
  const output = root.querySelector("output");
  const label = root.querySelector("label");
  let sheet, origin;
  const cache = new Map();

  function paint(index) {
    index = (index % 36 + 36) % 36;
    slider.value = index;
    output.value = index * 10 + "°";
    slider.setAttribute("aria-valuetext", output.value);
    if (!sheet || !sheet.naturalWidth) return;
    const { width, height } = canvas;
    context.drawImage(sheet, (index % 6) * width, Math.floor(index / 6) * height,
                      width, height, 0, 0, width, height);
  }

  const status = root.querySelector(".load-status");
  const views = [...root.querySelectorAll(".switch button")];
  function imageFor(src, priority) {
    if (!cache.has(src)) {
      const image = new Image();
      image.fetchPriority = priority;
      image.src = src;
      cache.set(src, image);
    }
    return cache.get(src);
  }
  function warmOtherView(current) {
    const connection = navigator.connection;
    if (connection?.saveData || /2g/.test(connection?.effectiveType || "")) return;
    for (const button of views) {
      if (button.dataset.key !== current) imageFor(button.dataset.key, "low");
    }
  }

  choices(root, src => {
    const episode = views.find(b => b.dataset.key === src).textContent;
    const next = imageFor(src, "high");
    sheet = next;
    slider.disabled = true;
    canvas.hidden = true;
    // Only the first episode has a static fallback. Never mix its image with the second label.
    fallback.hidden = src !== views[0].dataset.key;
    status.hidden = false;
    status.textContent = "正在载入 " + episode + " 的旋转视角…";
    root.setAttribute("aria-busy", "true");
    next.decode().then(() => {
      if (next !== sheet) return;
      paint(Number(slider.value));
      canvas.setAttribute("aria-label", episode + " · 机械臂与工作台的高度着色点云");
      canvas.hidden = false;
      fallback.hidden = true;
      status.hidden = true;
      label.hidden = false;
      slider.disabled = false;
      root.removeAttribute("aria-busy");
      warmOtherView(src);
    }).catch(() => {
      if (next !== sheet) return;
      cache.delete(src);
      root.removeAttribute("aria-busy");
      status.textContent = episode + " 加载失败。请再次选择该回合重试。";
    });
  });
  slider.addEventListener("input", () => paint(Number(slider.value)));
  canvas.addEventListener("pointerdown", event => {
    if (!event.isPrimary || event.button !== 0) return;
    canvas.setPointerCapture(event.pointerId);
    origin = { x: event.clientX, frame: Number(slider.value) };
  });
  canvas.addEventListener("pointermove", event => {
    if (!canvas.hasPointerCapture(event.pointerId) || !origin) return;
    const delta = (event.clientX - origin.x) * 36 / canvas.clientWidth;
    paint(origin.frame + Math.round(delta));
  });
}

function variants(root, field) {
  const rows = root.querySelectorAll("[data-" + field + "]");
  choices(root, key => {
    for (const row of rows) row.hidden = row.dataset[field] !== key;
  });
}

function chapters(group) {
  const video = group.parentElement.querySelector("video");
  for (const button of group.querySelectorAll("button")) {
    button.addEventListener("click", () => {
      video.pause();
      video.currentTime = Number(button.dataset.time);
    });
  }
  if (group.dataset.run) return;
  group.hidden = false;
  // Only a published frame or step is addressable from an experiment note.
  const query = new URLSearchParams(location.search);
  const target = [...group.querySelectorAll("button")].find(button =>
    ["frame", "step"].some(key => query.has(key) && button.dataset[key] === query.get(key))
  );
  if (target) target.click();
}

// Draw the full trace only once per run. Each frame needs just a cursor and four values.
function speedChart(canvas, run) {
  const chart = document.createElement("canvas");
  const width = chart.width = canvas.width;
  const height = chart.height = canvas.height;
  const context = chart.getContext("2d");
  const scale = width / run.measured.length;
  const max = Math.max(1.2, ...run.measured, ...run.command);
  const min = Math.min(0, ...run.measured);
  const y = speed => 12 + (max - speed) * (height - 72) / (max - min);
  context.fillStyle = "#f3f6fa";
  context.fillRect(0, 0, width, height);
  function trace(values, color, dotted) {
    context.strokeStyle = color;
    context.lineWidth = 3;
    context.setLineDash(dotted ? [10, 8] : []);
    context.beginPath();
    values.forEach((value, i) => context.lineTo(scale * (i + 0.5), y(value)));
    context.stroke();
  }
  trace(run.measured, "#184ed3", false);
  trace(run.command, "#172d40", true);
  for (const [i, foot] of [run.left, run.right].entries()) {
    context.fillStyle = i === 0 ? "#087563" : "#9e5510";
    foot.forEach((on, j) => {
      if (on) context.fillRect(j * scale, height - 44 + 21 * i, scale + 0.4, 14);
    });
  }
  const display = canvas.getContext("2d");
  return index => {
    display.drawImage(chart, 0, 0);
    display.fillStyle = "#bd2f41";
    display.fillRect((index + 0.5) * scale - 2, 0, 4, height);
  };
}

function gaitControls(root, video, skip) {
  const bar = root.querySelector(".transport");
  const play = bar.querySelector(".play");
  const rate = bar.querySelector(".rate");
  const expand = bar.querySelector(".expand");
  const label = () => { play.textContent = video.paused ? (video.ended ? "重播" : "播放") : "暂停"; };
  const toggle = () => {
    if (video.paused) video.play().catch(() => { video.controls = true; });
    else video.pause();
  };
  play.addEventListener("click", toggle);
  video.addEventListener("click", () => { if (!video.controls) toggle(); });
  for (const event of ["play", "pause", "ended", "loadeddata"]) video.addEventListener(event, label);
  const applyRate = () => { video.defaultPlaybackRate = video.playbackRate = Number(rate.value); };
  rate.addEventListener("change", applyRate);
  video.addEventListener("loadedmetadata", applyRate);
  bar.querySelector(".prev").addEventListener("click", () => skip(-1));
  bar.querySelector(".next").addEventListener("click", () => skip(1));
  expand.hidden = !document.fullscreenEnabled || !video.requestFullscreen;
  expand.addEventListener("click", () => {
    video.requestFullscreen().catch(() => { video.controls = true; });
  });
  document.addEventListener("fullscreenchange", () => {
    video.controls = document.fullscreenElement === video;
  });
  video.addEventListener("error", () => { video.controls = true; });
  // Keep controls below the feet, with native controls in full screen and without JS.
  video.controls = false;
  bar.hidden = false;
  label();
}

function gait(panel) {
  const root = panel.parentElement;
  const runs = JSON.parse(panel.querySelector("script").textContent);
  const video = root.querySelector("video");
  const slider = panel.querySelector("input");
  const step = panel.querySelector("#step");
  const command = panel.querySelector(".target");
  const measured = panel.querySelector(".measured");
  const horizontal = panel.querySelector(".horizontal");
  const vTarget = panel.querySelector(".v-command");
  const vLine = panel.querySelector(".v-measured");
  const tip = panel.querySelector(".v-tip");
  const bars = root.querySelectorAll(".chapters[data-run]");
  const left = panel.querySelector("#left");
  const right = panel.querySelector("#right");
  let run, cursor, last;
  function foot(node, label, speed) {
    node.textContent = label + (speed == null ? "离地" : "着地 · " + speed.toFixed(3) + " m/s");
    node.classList.toggle("down", speed != null);
  }
  function display(time) {
    const index = Math.max(0, Math.min(run.measured.length - 1, Math.floor(time * run.hz + 1e-5)));
    if (index === last) return;
    last = index;
    slider.value = index;
    step.textContent = (index + 1) + " / " + run.measured.length + " 步";
    slider.setAttribute("aria-valuetext", step.textContent);
    // In a ground-plane view with the command pointing up, left is negative SVG x.
    const scale = 54 / Math.max(1, run.command[index], run.horizontal[index]);
    const x = 66 - scale * run.lateral[index];
    const y = 66 - scale * run.measured[index];
    vTarget.setAttribute("d", "M66 66V" + (66 - scale * run.command[index]));
    vLine.setAttribute("d", "M66 66L" + x + " " + y);
    tip.setAttribute("cx", x);
    tip.setAttribute("cy", y);
    command.textContent = "指令 " + run.command[index].toFixed(2) + " m/s";
    measured.textContent = "沿指令方向 " + run.measured[index].toFixed(3) + " m/s";
    horizontal.textContent = "水平合速度 " + run.horizontal[index].toFixed(3) + " m/s";
    foot(left, "左脚", run.left_speed[index]);
    foot(right, "右脚", run.right_speed[index]);
    cursor(index);
  }
  choices(root, key => {
    const resume = !video.paused;
    const previous = run;
    run = runs[key];
    if (run === previous) return;
    // Only the two turns share the same time line. Allow immediate switching
    // before metadata arrives by setting the default playback position.
    const paired = previous && previous.measured.length === run.measured.length && previous.hz === run.hz;
    const index = paired ? last : 0;
    for (const bar of bars) bar.hidden = bar.dataset.run !== key;
    last = -1;
    slider.max = run.measured.length - 1;
    cursor = speedChart(panel.querySelector("canvas"), run);
    video.removeAttribute("poster");
    if (previous) video.src = run.url;
    video.currentTime = (index + 0.25) / run.hz;
    if (resume) video.play().catch(() => {});
    display(index / run.hz);
  });
  function seek(frame) {
    const clamped = Math.max(0, Math.min(run.measured.length - 1, frame));
    const position = (clamped + 0.25) / run.hz;
    video.pause();
    video.currentTime = position;
    display(position);
  }
  slider.addEventListener("input", () => seek(Number(slider.value)));
  gaitControls(root, video, offset => seek(last + offset));
  for (const name of ["seeked", "loadeddata", "ended", "pause"]) {
    video.addEventListener(name, () => display(video.currentTime));
  }
  if (video.requestVideoFrameCallback) {
    const frame = (_, info) => {
      if (!video.paused && !video.seeking) display(info.mediaTime);
      video.requestVideoFrameCallback(frame);
    };
    video.requestVideoFrameCallback(frame);
  } else {
    video.addEventListener("timeupdate", () => display(video.currentTime));
  }
  panel.hidden = false;
  root.classList.add("synchronized");
}

const preview = document.querySelector("#preview");
if (preview && !matchMedia("(prefers-reduced-motion: reduce)").matches && !navigator.connection?.saveData) {
  preview.play().catch(() => {});
}
document.querySelectorAll("#trials").forEach(trials);
document.querySelectorAll("#cloud").forEach(clouds);
document.querySelectorAll("#example").forEach(panel => variants(panel, "thickness"));
document.querySelectorAll("#fit").forEach(panel => variants(panel, "lid"));
document.querySelectorAll("#depth").forEach(panel => variants(panel, "inset"));
document.querySelectorAll(".chapters").forEach(chapters);
document.querySelectorAll("#telemetry").forEach(gait);

function routes(root) {
  const { runs, trials, side_mm: side, radius_mm: radius, hz } = JSON.parse(root.querySelector("script").textContent);
  const find = selector => root.querySelector(selector);
  const seed = find("select"), slider = find("input"), goals = find(".route-goals");
  const params = new URLSearchParams(location.search);
  const status = { finished: "走完一圈", terminated: "提前终止", timeout: "用尽时间" };
  const time = step => (step / hz).toFixed(2) + " 秒";
  const labels = ["1", "2", "3", "起点 4"].map(text => {
    const circle = document.createElementNS(goals.namespaceURI, "circle");
    const label = document.createElementNS(goals.namespaceURI, "text");
    label.textContent = text;
    goals.append(circle, label);
    return { circle, label };
  });
  const play = find(".route-play");
  const examples = [...root.querySelectorAll(".examples button")];
  for (const button of examples) button.addEventListener("click", () => {
    seed.value = button.dataset.start;
    slider.value = slider.max;
    find('.route-view [data-key="' + button.dataset.way + '"]').click();
  });
  let direction, tracks, endStep, frame = null;
  // Announce waypoint changes, not 50 timestamps per second.
  find("output").setAttribute("aria-live", "off");

  function pause() {
    if (frame !== null) cancelAnimationFrame(frame);
    frame = null;
    play.textContent = "播放路线";
  }

  function compare() {
    pause();
    const pair = runs.filter(r => r.seed === Number(seed.value) && r.direction === direction);
    for (const button of examples) {
      const selected = seed.value === button.dataset.start && direction === button.dataset.way;
      button.setAttribute("aria-pressed", String(selected));
    }
    const atEnd = slider.value === slider.max;
    endStep = Math.max(...pair.map(r => r.steps));
    slider.max = endStep;
    if (atEnd) slider.value = endStep;
    slider.disabled = play.disabled = !endStep;
    const dy = direction === "ccw" ? side : -side;
    const corners = [[side, 0], [side, dy], [0, dy], [0, 0]];
    // Use the full pair so the scale stays fixed while scrubbing, even after a missed turn.
    const points = corners.concat(pair.flatMap(r => r.trace.map(([, x, y]) => [x, y])));
    const xs = points.map(p => p[0]), ys = points.map(p => p[1]);
    const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
    const scale = 304 / (Math.max(x1 - x0, y1 - y0) + 2 * radius);
    const xy = ([x, y]) => [180 + (x - (x0 + x1) / 2) * scale, 180 - (y - (y0 + y1) / 2) * scale];
    find(".route-guide").setAttribute("points", corners.map(xy).join(" "));
    corners.map(xy).forEach(([x, y], i) => {
      const { circle, label } = labels[i];
      circle.setAttribute("cx", x);
      circle.setAttribute("cy", y);
      circle.setAttribute("r", radius * scale);
      label.setAttribute("x", x);
      label.setAttribute("y", y + (corners[i][1] > dy / 2 ? -1 : 1) * (radius * scale + 14) + 5);
    });
    tracks = pair.map(run => {
      const alt = run.mode !== "feedback";
      const cls = alt ? ".route-alternate" : ".route-feedback";
      const trace = run.trace.map(([step, x, y]) => [step, ...xy([x, y])]);
      return { run, trace, line: find("polyline" + cls), marker: find("rect" + cls + ",circle" + cls),
               note: find(alt ? ".alternate-note" : ".feedback-note") };
    });
    draw();
  }

  function draw() {
    const step = Number(slider.value);
    find("output").value = time(step);
    slider.setAttribute("aria-valuetext", time(step) + "，第 " + step + " 步");
    for (const { run, trace, line, marker, note } of tracks) {
      const path = [];
      let [last, x, y] = trace[0];
      for (const [t, nx, ny] of trace) {
        if (t > step) {
          const f = (step - last) / (t - last);
          x += (nx - x) * f;
          y += (ny - y) * f;
          path.push([x, y]);
          break;
        }
        [last, x, y] = [t, nx, ny];
        path.push([x, y]);
      }
      line.setAttribute("points", path.join(" "));
      marker.setAttribute("transform", "translate(" + x + " " + y + ")");
      const count = run.visits.filter(t => t <= step).length;
      // A reset frame is excluded from the trace. A zero-step trace stopped on the first action.
      const result = run.status === "terminated" ? "第 " + (run.steps + 1) + " 步提前终止" :
        time(run.steps) + " " + status[run.status];
      const state = step >= run.steps ? result :
        step ? "前往 " + (count + 1) + " 号点" : "尚未出发";
      const text = "已到 " + count + "/4 个点 · " + state;
      if (note.textContent !== text) note.textContent = text;
    }
  }
  function study(key) {
    for (const group of root.querySelectorAll("[data-study]")) {
      group.hidden = group.dataset.study !== key;
      if (group.hidden) group.querySelector("video").pause();
    }
    seed.replaceChildren(...trials[key].map(id => new Option(String(id), String(id))));
    for (const button of examples) button.hidden = !trials[key].includes(Number(button.dataset.start));
    if (trials[key].map(String).includes(params.get("seed"))) seed.value = params.get("seed");
    find("dt.route-alternate").textContent = key === "preview" ? "提前转向" : "按时转向";
    find("dt.route-feedback").textContent = key === "preview" ? "进圆再转" : "按位置纠偏";
    slider.value = slider.max;
    if (direction) {
      // Open each study on the pair shown in its fixed video.
      const way = key === "preview" ? "cw" : "ccw";
      find('.route-view [data-key="' + way + '"]').click();
    }
  }
  choices(root, study, params.get("study"));
  const startDirection = params.get("direction") || (params.get("study") === "preview" ? "cw" : "ccw");
  choices(find(".route-view"), key => { direction = key; compare(); }, startDirection);
  seed.addEventListener("change", compare);
  slider.addEventListener("input", () => { pause(); draw(); });
  play.addEventListener("click", () => {
    if (frame !== null) { pause(); return; }
    const first = Number(slider.value) >= endStep ? 0 : Number(slider.value);
    let start;
    function advance(now) {
      if (start === undefined) start = now;
      const step = Math.min(endStep, first + Math.floor((now - start) * hz / 1000));
      if (step !== Number(slider.value)) { slider.value = step; draw(); }
      if (step >= endStep) pause();
      else frame = requestAnimationFrame(advance);
    }
    play.textContent = "暂停路线";
    frame = requestAnimationFrame(advance);
  });
  document.addEventListener("visibilitychange", () => { if (document.hidden) pause(); });
  find(".route-view").hidden = false;
  find(".examples").hidden = false;
}

document.querySelectorAll("#routes").forEach(routes);
