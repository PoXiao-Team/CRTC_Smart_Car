"use strict";

const canvas = document.querySelector("#rover");
const context = canvas.getContext("2d");
const fallback = document.querySelector("#fallback");
const shovel = document.querySelector("#shovel");
const explode = document.querySelector("#explode");
const buttons = [...document.querySelectorAll(".controls button")];
const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
const initial = { yaw: 0.58, pitch: 0.53, zoom: 1 };
const view = { ...initial, shovel: 0, exploded: 0 };
const target = { shovel: 0, exploded: 0 };
const solid = [];
const moving = [];
const point = (x, y, z) => [x, y, z];
const add = (a, b) => a.map((value, axis) => value + b[axis]);
const subtract = (a, b) => a.map((value, axis) => value - b[axis]);
const scale = (a, factor) => a.map(value => value * factor);
const cross = ([x, y, z], [a, b, c]) => [y * c - z * b, z * a - x * c, x * b - y * a];
const unit = v => scale(v, 1 / Math.hypot(...v));
const dot = (a, b) => a.reduce((sum, value, axis) => sum + value * b[axis], 0);
const clamp = (value, low, high) => Math.max(low, Math.min(high, value));
const light = unit([-0.45, 0.86, 0.36]);
const colors = {
  chassis: "#178ab9", bracket: "#244eca", red: "#ee352f", redEdge: "#b31c19",
  yellow: "#ffbd27", rubber: "#28343e", hub: "#152232", steel: "#bacbd7",
  electronics: "#1c8d72", black: "#253242", plastic: "#b7e6fb", lip: "#cceefc"
};

function face(mesh, vertices, color, lift = 0, alpha = 1) {
  const normal = unit(cross(subtract(vertices[1], vertices[0]), subtract(vertices[2], vertices[0])));
  const shade = 0.76 + 0.26 * Math.abs(dot(normal, light));
  const rgb = color.slice(1).match(/../g).map(part => Math.min(255, Math.round(parseInt(part, 16) * shade)));
  mesh.push({ vertices, lift, alpha, ink: `rgb(${rgb.join(",")})` });
}

function plate(mesh, outline, bottom, top, color, lift = 0, alpha = 1) {
  const lower = outline.map(([x, z]) => point(x, bottom, z));
  const upper = outline.map(([x, z]) => point(x, top, z));
  face(mesh, lower, color, lift, alpha);
  face(mesh, upper, color, lift, alpha);
  lower.forEach((_, i) => {
    const next = (i + 1) % lower.length;
    face(mesh, [lower[i], lower[next], upper[next], upper[i]], color, lift, alpha);
  });
}

function box(mesh, x, y, z, width, height, depth, color, lift = 0, alpha = 1) {
  plate(mesh, [[x, z], [x + width, z], [x + width, z + depth], [x, z + depth]],
    y, y + height, color, lift, alpha);
}

function tube(mesh, start, end, radius, color, lift = 0, segments = 12) {
  const axis = unit(subtract(end, start));
  const perpendicular = unit(cross(axis, Math.abs(axis[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0]));
  const other = cross(axis, perpendicular);
  const offsets = Array.from({ length: segments }, (_, i) => {
    const angle = i * 2 * Math.PI / segments;
    return add(scale(perpendicular, radius * Math.cos(angle)), scale(other, radius * Math.sin(angle)));
  });
  const near = offsets.map(offset => add(start, offset));
  const far = offsets.map(offset => add(end, offset));
  face(mesh, near, color, lift);
  face(mesh, far, color, lift);
  near.forEach((_, i) => {
    const next = (i + 1) % segments;
    face(mesh, [near[i], near[next], far[next], far[i]], color, lift);
  });
}

// x points towards the shovel; z crosses the chassis. Geometry follows the photographed assembly.
plate(solid, [[-119, -63], [88, -63], [124, -50], [124, 50], [88, 63], [-119, 63]],
  38, 43, colors.chassis);
for (const side of [-1, 1]) {
  box(solid, -105, 29, side * 56 - 2, 195, 10, 5, colors.chassis);
  for (const x of [-81, 77]) {
    const z = side * 72;
    const wheelLift = -22;
    box(solid, x - 18, 24, side * 43 - 9, 36, 18, 18, colors.yellow, wheelLift);
    tube(solid, [x, 30, z - 12], [x, 30, z + 12], 24, colors.yellow, wheelLift, 22);
    tube(solid, [x, 30, z + side * 12], [x, 30, z + side * 13], 14, colors.hub, wheelLift, 16);
    for (let i = 0; i < 8; i += 1) {
      const angle = i * Math.PI / 4;
      const tilt = Math.sign(x) * side * 0.33;
      const rollEnd = (delta, axial) => [x + 26 * Math.cos(angle + delta), 30 + 26 * Math.sin(angle + delta), z + axial];
      tube(solid, rollEnd(-tilt, -10), rollEnd(tilt, 10), 5.5, colors.rubber, wheelLift, 8);
    }
    tube(solid, [x, 30, z + side * 13], [x, 30, z + side * 16], 4, colors.steel, wheelLift, 10);
  }
}
for (const x of [-105, -62, 62, 107]) {
  for (const z of [-45, 45]) tube(solid, [x, 43, z], [x, 45, z], 2.5, colors.steel);
}
box(solid, -103, 46, -45, 143, 5, 90, "#dce2e8", 25);
box(solid, -17, 51, -26, 52, 7, 24, colors.electronics, 25);
box(solid, -78, 51, -29, 48, 16, 31, colors.black, 25);
for (const z of [-33, 33]) {
  box(solid, 1, 52, z - 7, 22, 5, 14, "#c43033", 25);
  for (let x = 3; x <= 19; x += 5) tube(solid, [x, 57, z], [x, 60, z], 0.9, colors.steel, 25, 6);
}
for (const [z, ink] of [[-23, "#e64935"], [-11, "#f3bb3d"], [19, "#347cd4"], [31, "#2b9d7f"]]) {
  const wire = [[-33, 58, z], [-19, 72, z + 4], [13, 68, z + 6], [35, 57, z + 2]];
  wire.slice(1).forEach((end, index) => tube(solid, wire[index], end, 1.25, ink, 25, 6));
}
for (const x of [-107, 37]) {
  for (const z of [-47, 47]) tube(solid, [x, 43, z], [x, 80, z], 2.2, "#ba9c67", 25, 8);
}
const binLift = 69;
box(solid, -110, 80, -51, 153, 3, 102, colors.plastic, binLift, 0.5);
for (const z of [-51, 49]) {
  face(solid, [[-110, 83, z], [43, 83, z], [50, 122, z], [-117, 122, z]], colors.plastic, binLift, 0.33);
  box(solid, -117, 121, z, 167, 2.5, 2, colors.lip, binLift);
}
for (const x of [-117, 50]) {
  const atBase = x === -117 ? -110 : 43;
  face(solid, [[atBase, 83, -51], [atBase, 83, 51], [x, 122, 51], [x, 122, -51]],
    colors.plastic, binLift, 0.33);
  box(solid, x - 1, 121, -51, 2, 2.5, 102, colors.lip, binLift);
}

// The black servo stays on its blue bracket; the curved spoon rotates from its transverse pivot.
box(solid, 78, 43, -32, 39, 5, 64, colors.bracket);
for (const side of [-1, 1]) box(solid, 86, 48, side * 25 - 4, 20, 36, 8, colors.bracket);
box(solid, 89, 53, -21, 23, 27, 42, colors.black);
tube(solid, [104, 71, -28], [104, 71, 28], 7, colors.steel, 0, 16);
const spoonProfile = [[-6, 0], [12, -9], [30, -11], [48, -7], [66, 2], [78, 14], [90, 16]];
for (let i = 1; i < spoonProfile.length; i += 1) {
  const [a, y] = spoonProfile[i - 1];
  const [b, nextY] = spoonProfile[i];
  face(moving, [[a, y, -37], [b, nextY, -37], [b, nextY, 37], [a, y, 37]], colors.red);
  face(moving, [[a, y - 3, -37], [b, nextY - 3, -37], [b, nextY - 3, 37], [a, y - 3, 37]], colors.redEdge);
  for (const z of [-37, 37]) {
    face(moving, [[a, y - 3, z], [b, nextY - 3, z], [b, nextY + 8, z], [a, y + 8, z]], colors.red);
  }
}
box(moving, 86, 13, -37, 4, 6, 74, "#f94a40");

function clipPath(points) {
  context.beginPath();
  points.forEach(([x, y], i) => { if (i === 0) context.moveTo(x, y); else context.lineTo(x, y); });
}

function draw() {
  const width = canvas.clientWidth;
  const height = canvas.clientHeight;
  const density = Math.min(devicePixelRatio || 1, 2);
  const pixels = [Math.round(width * density), Math.round(height * density)];
  if (canvas.width !== pixels[0] || canvas.height !== pixels[1]) [canvas.width, canvas.height] = pixels;
  context.setTransform(density, 0, 0, density, 0, 0);
  const background = context.createLinearGradient(0, 0, width * 0.5, height);
  background.addColorStop(0, "#f3f8ff");
  background.addColorStop(1, "#c7d9ec");
  context.fillStyle = background;
  context.fillRect(0, 0, width, height);

  const cy = Math.cos(view.yaw), sy = Math.sin(view.yaw);
  const cp = Math.cos(view.pitch), sp = Math.sin(view.pitch);
  const size = Math.min(width / 370, height / 275) * view.zoom / (1 + view.exploded * 0.18);
  function project([x, y, z]) {
    const side = x * cy - z * sy;
    const front = x * sy + z * cy;
    return [width / 2 + side * size, height * 0.63 + (front * sp - (y - 35) * cp) * size,
      front * cp + y * sp];
  }

  for (let grid = -320; grid <= 320; grid += 32) {
    context.strokeStyle = grid === 0 ? "#9fb8ce80" : "#a8bdd140";
    clipPath([project([grid, -4, -320]), project([grid, -4, 320])]);
    context.stroke();
    clipPath([project([-320, -4, grid]), project([320, -4, grid])]);
    context.stroke();
  }
  const [shadowX, shadowY] = project([0, -4, 0]);
  context.save();
  context.translate(shadowX, shadowY);
  context.scale(1, 0.43);
  const shadow = context.createRadialGradient(0, 0, 12 * size, 0, 0, 150 * size);
  shadow.addColorStop(0, "#203a5c54");
  shadow.addColorStop(1, "#203a5c00");
  context.fillStyle = shadow;
  context.fillRect(-150 * size, -150 * size, 300 * size, 300 * size);
  context.restore();

  const angle = 1.49 - view.shovel * 1.93;
  const ca = Math.cos(angle), sa = Math.sin(angle);
  const polygons = [
    ...solid.map(item => ({ ...item, points: item.vertices.map(([x, y, z]) =>
      project([x, y + item.lift * view.exploded, z])) })),
    ...moving.map(item => ({ ...item, points: item.vertices.map(([x, y, z]) =>
      project([104 + ca * x - sa * y, 71 + sa * x + ca * y + view.exploded * 20, z])) }))
  ];
  const depth = item => item.points.reduce((sum, vertex) => sum + vertex[2], 0) / item.points.length;
  polygons.sort((a, b) => depth(a) - depth(b));
  for (const item of polygons) {
    clipPath(item.points);
    context.closePath();
    context.fillStyle = item.ink;
    context.globalAlpha = item.alpha;
    context.fill();
    if (item.alpha < 1) {
      context.strokeStyle = "#dcefff";
      context.stroke();
    }
  }
  context.globalAlpha = 1;
}

let pendingFrame = false;
function update() {
  if (pendingFrame) return;
  pendingFrame = true;
  requestAnimationFrame(() => {
    pendingFrame = false;
    for (const field of ["shovel", "exploded"]) {
      const distance = target[field] - view[field];
      view[field] += reducedMotion.matches || Math.abs(distance) < 0.002 ? distance : distance * 0.2;
    }
    draw();
    if (target.shovel !== view.shovel || target.exploded !== view.exploded) update();
  });
}

function zoom(multiplier) {
  view.zoom = clamp(view.zoom * multiplier, 0.65, 1.85);
  update();
}

function setPose(field, value) {
  target[field] = value;
  const button = field === "shovel" ? shovel : explode;
  button.setAttribute("aria-pressed", Boolean(value));
  button.textContent = field === "shovel" ? (value ? "收起翻铲" : "放下翻铲") : (value ? "合拢装配" : "展开装配");
  update();
}

if (context) {
  draw();
  fallback.hidden = true;
  buttons.forEach(button => { button.disabled = false; });
  new ResizeObserver(update).observe(canvas);
  shovel.addEventListener("click", () => setPose("shovel", 1 - target.shovel));
  explode.addEventListener("click", () => setPose("exploded", 1 - target.exploded));
  document.querySelector("#zoom-in").addEventListener("click", () => zoom(1.17));
  document.querySelector("#zoom-out").addEventListener("click", () => zoom(1 / 1.17));
  document.querySelector("#reset").addEventListener("click", () => {
    Object.assign(view, initial);
    setPose("shovel", 0);
    setPose("exploded", 0);
  });

  let drag = null;
  canvas.addEventListener("pointerdown", event => {
    if (drag || event.button !== 0) return;
    drag = { id: event.pointerId, x: event.clientX, y: event.clientY };
    canvas.setPointerCapture(drag.id);
  });
  canvas.addEventListener("pointermove", event => {
    if (!drag || drag.id !== event.pointerId) return;
    view.yaw += (event.clientX - drag.x) * 0.012;
    view.pitch = clamp(view.pitch - (event.clientY - drag.y) * 0.01, 0.12, 1.43);
    drag.x = event.clientX;
    drag.y = event.clientY;
    update();
  });
  canvas.addEventListener("lostpointercapture", () => { drag = null; });
  canvas.addEventListener("wheel", event => {
    if (document.activeElement !== canvas) return;
    event.preventDefault();
    zoom(event.deltaY < 0 ? 1.08 : 1 / 1.08);
  }, { passive: false });
  canvas.addEventListener("keydown", event => {
    const actions = {
      ArrowLeft: () => { view.yaw -= 0.14; },
      ArrowRight: () => { view.yaw += 0.14; },
      ArrowUp: () => { view.pitch = clamp(view.pitch + 0.1, 0.12, 1.43); },
      ArrowDown: () => { view.pitch = clamp(view.pitch - 0.1, 0.12, 1.43); },
      "+": () => zoom(1.17),
      "=": () => zoom(1.17),
      "-": () => zoom(1 / 1.17)
    };
    if (!Object.hasOwn(actions, event.key)) return;
    event.preventDefault();
    actions[event.key]();
    update();
  });
}
