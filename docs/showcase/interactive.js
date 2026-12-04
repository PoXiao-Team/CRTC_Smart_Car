"use strict";

// 1. Interactive Mecanum Wheel Vector Visualizer (O-type roller kinematics)
(function initMecanumLab() {
  const buttons = Array.from(document.querySelectorAll(".dir-btn"));
  const vecLabel = document.querySelector("#mecanum-vector");
  const noteLabel = document.querySelector("#mecanum-note");
  const wheels = {
    lf: document.querySelector("#w-lf strong"),
    rf: document.querySelector("#w-rf strong"),
    lr: document.querySelector("#w-lr strong"),
    rr: document.querySelector("#w-rr strong")
  };
  if (!buttons.length || !vecLabel || !wheels.lf) return;

  const MODES = {
    fwd:   { w: [ 1,  1,  1,  1], title: "↑ 整车直行前进", note: "四轮同向正转，侧向分力相互抵消" },
    back:  { w: [-1, -1, -1, -1], title: "↓ 整车直行后退", note: "四轮同向反转，沿车体纵轴向后退" },
    left:  { w: [-1,  1,  1, -1], title: "← 原地向左横移", note: "左前/右后反转，右前/左后正转，纵向抵消产生向左合力" },
    right: { w: [ 1, -1, -1,  1], title: "→ 原地向右横移", note: "左前/右后正转，右前/左后反转，纵向抵消产生向右合力" },
    fl:    { w: [ 0,  1,  1,  0], title: "↖ 左前 45° 斜移", note: "右前与左后正转，另一对角轮保持静止" },
    fr:    { w: [ 1,  0,  0,  1], title: "↗ 右前 45° 斜移", note: "左前与右后正转，另一对角轮保持静止" },
    ccw:   { w: [-1,  1, -1,  1], title: "↺ L1 原地逆时针旋转", note: "左侧两轮反转、右侧两轮正转（旋转优先）" },
    cw:    { w: [ 1, -1,  1, -1], title: "↻ R1 原地顺时针旋转", note: "左侧两轮正转、右侧两轮反转（L1+R1 同按停车）" },
    stop:  { w: [ 0,  0,  0,  0], title: "■ 整车停止保持", note: "四轮 PWM 归零，舵机维持当前指令脉宽" }
  };

  function dirText(val) {
    if (val > 0) return "↑ 正转";
    if (val < 0) return "↓ 反转";
    return "· 静止";
  }

  function applyMode(cmd) {
    const mode = MODES[cmd] || MODES.fwd;
    const [lf, rf, lr, rr] = mode.w;
    const map = { lf, rf, lr, rr };
    for (const [k, el] of Object.entries(wheels)) {
      el.dataset.dir = String(map[k]);
      el.textContent = dirText(map[k]);
    }
    vecLabel.textContent = mode.title;
    noteLabel.textContent = mode.note;
    for (const btn of buttons) {
      const active = btn.dataset.cmd === cmd;
      btn.classList.toggle("is-active", active);
      btn.setAttribute("aria-pressed", String(active));
    }
  }

  for (const btn of buttons) {
    btn.addEventListener("click", () => applyMode(btn.dataset.cmd));
  }
  applyMode("fwd");
})();

// 2. PCB Blueprint Gallery Switcher
(function initPcbGallery() {
  const tabs = Array.from(document.querySelectorAll(".pcb-tab"));
  const img = document.querySelector("#pcb-img");
  const link = document.querySelector("#pcb-img-link");
  const caption = document.querySelector("#pcb-caption");
  if (!tabs.length || !img || !link || !caption) return;

  function selectTab(tab) {
    for (const item of tabs) item.setAttribute("aria-selected", String(item === tab));
    if (tab.dataset.src) {
      img.src = tab.dataset.src;
      link.href = tab.dataset.src;
    }
    if (tab.dataset.alt) img.alt = tab.dataset.alt;
    if (tab.dataset.caption) caption.textContent = tab.dataset.caption;
  }

  for (const tab of tabs) {
    tab.addEventListener("click", () => selectTab(tab));
  }
})();

// 3. Active Navigation Highlight
(function initScrollSpy() {
  const links = Array.from(document.querySelectorAll('header nav a[href^="#"]'));
  const sections = links.map(l => document.querySelector(l.getAttribute("href"))).filter(Boolean);
  if (!sections.length || !("IntersectionObserver" in window)) return;

  const observer = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      const id = `#${entry.target.id}`;
      for (const link of links) link.classList.toggle("is-active", link.getAttribute("href") === id);
    }
  }, { rootMargin: "-25% 0px -60% 0px" });

  for (const sec of sections) observer.observe(sec);
})();
