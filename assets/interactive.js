"use strict";

// Each panel starts with a usable static fallback. Reveal controls only after setup.
function choices(root, select) {
  const group = root.querySelector(".switch");
  const buttons = [...group.querySelectorAll("button")];
  const activate = button => {
    for (const item of buttons) item.setAttribute("aria-pressed", String(button === item));
    select(button.dataset.key);
  };
  for (const button of buttons) button.addEventListener("click", () => activate(button));
  activate(buttons[0]);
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

function example(root) {
  const rows = root.querySelectorAll(".answer");
  choices(root, key => {
    for (const row of rows) row.hidden = row.dataset.thickness !== key;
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
  group.hidden = false;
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

function gait(panel) {
  const root = panel.parentElement;
  const runs = JSON.parse(panel.querySelector("script").textContent);
  const video = root.querySelector("video");
  const slider = panel.querySelector("input");
  const step = panel.querySelector("#step");
  const command = panel.querySelector(".target");
  const measured = panel.querySelector(".measured");
  const left = panel.querySelector("#left");
  const right = panel.querySelector("#right");
  let run, cursor, last;
  function display(time) {
    const index = Math.max(0, Math.min(run.measured.length - 1, Math.floor(time * run.hz + 1e-5)));
    if (index === last) return;
    last = index;
    slider.value = index;
    step.textContent = (index + 1) + " / " + run.measured.length + " 步";
    slider.setAttribute("aria-valuetext", step.textContent);
    command.textContent = "指令 " + run.command[index].toFixed(2) + " m/s";
    measured.textContent = "实测 " + run.measured[index].toFixed(3) + " m/s";
    left.textContent = run.left[index] ? "左脚着地" : "左脚离地";
    right.textContent = run.right[index] ? "右脚着地" : "右脚离地";
    left.classList.toggle("down", Boolean(run.left[index]));
    right.classList.toggle("down", Boolean(run.right[index]));
    cursor(index);
  }
  choices(root, key => {
    const resume = !video.paused;
    const switching = run && run !== runs[key];
    run = runs[key];
    if (switching) {
      video.removeAttribute("poster");
      video.src = run.url;
      if (resume) video.play().catch(() => {});
    }
    last = -1;
    slider.max = run.measured.length - 1;
    cursor = speedChart(panel.querySelector("canvas"), run);
    display(video.currentTime);
  });
  slider.addEventListener("input", () => {
    const position = (Number(slider.value) + 0.25) / run.hz;
    video.pause();
    video.currentTime = position;
    display(position);
  });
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
}

const preview = document.querySelector("#preview");
if (preview && !matchMedia("(prefers-reduced-motion: reduce)").matches && !navigator.connection?.saveData) {
  preview.play().catch(() => {});
}
document.querySelectorAll("#trials").forEach(trials);
document.querySelectorAll("#cloud").forEach(clouds);
document.querySelectorAll("#example").forEach(example);
document.querySelectorAll(".chapters").forEach(chapters);
document.querySelectorAll("#telemetry").forEach(gait);
