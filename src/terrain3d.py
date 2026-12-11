"""3D terrain scenes drawn with plain WebGL2 (no libraries to install).

Two scenes share one renderer:
  * login_landscape(): a contour-lined landscape with a trail climbing to the summit.
  * match_landscape(): one mountain per domain; its height is the student's match score.

The terrain rises once when it appears, then turns slowly; students can drag to turn it. With
"reduce motion" switched on in the OS it is drawn still. Rendering pauses when it scrolls out of view.
If the browser has no WebGL2, a plain text fallback is shown instead.
"""
import json
import math

import streamlit as st

_TEMPLATE = r"""<!doctype html><html><head><meta charset="utf-8"><style>
html,body{margin:0;height:100%;background:transparent;overflow:hidden;font-family:'Public Sans',system-ui,sans-serif}
#wrap{position:relative;width:100%;height:100%;touch-action:pan-y}
canvas{width:100%;height:100%;display:block;cursor:grab}
canvas:active{cursor:grabbing}
.lbl{transition:opacity .25s;position:absolute;transform:translate(-50%,-100%);white-space:nowrap;pointer-events:none;
  font-size:12px;color:#5E6E69;padding-bottom:6px;text-align:center;line-height:1.25}
.lbl b{display:block;font-size:13px;color:#1C2925}
.lbl.top b{font-size:15px}
.lbl .sw{display:inline-block;width:8px;height:8px;border-radius:2px;margin-right:5px;vertical-align:0}
.lbl::after{content:"";display:block;width:1px;height:10px;background:#9AA8A3;margin:3px auto 0}
.pin{position:absolute;width:12px;height:12px;border-radius:50%;background:#F2A541;transform:translate(-50%,-50%);
  box-shadow:0 0 0 4px rgba(242,165,65,.25);pointer-events:none}
#fallback{display:none;padding:1rem;color:#5E6E69;font-size:14px}
</style></head><body><div id="wrap"><canvas id="c" role="img"></canvas></div><div id="fallback"></div>
<script>
const D = __DATA__;
const cv = document.getElementById('c'), wrap = document.getElementById('wrap');
cv.setAttribute('aria-label', D.aria);
const gl = cv.getContext('webgl2', {antialias: true, alpha: true, premultipliedAlpha: false});
if (!gl) {
  wrap.style.display = 'none';
  const fb = document.getElementById('fallback'); fb.style.display = 'block'; fb.textContent = D.aria;
} else { start(); }

function start() {
const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const P = D.peaks, N = 120;
const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255);
P.forEach(p => p.rgb = hex(p.color || '#14322B'));

function H(x, z) {
  let y = 0;
  for (const p of P) { const d2 = (x - p.x) ** 2 + (z - p.z) ** 2; y += p.h * Math.exp(-d2 / (2 * p.s * p.s)); }
  y += D.rough * (0.035 * Math.sin(3.1 * x + 1.3) * Math.cos(2.7 * z - 0.4) + 0.018 * Math.sin(7.3 * x + 4.1 * z) + 0.05);
  return Math.max(y, 0);
}
// static data: grid xz, full heights, per-vertex tint
const pos = new Float32Array(N * N * 3), full = new Float32Array(N * N), col = new Float32Array(N * N * 3);
const base = hex(D.base);
for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
  const k = j * N + i, x = -1 + 2 * i / (N - 1), z = -1 + 2 * j / (N - 1);
  pos[k * 3] = x; pos[k * 3 + 2] = z; full[k] = H(x, z);
  let w = 0, c = [0, 0, 0];
  for (const p of P) {
    const g = Math.exp(-((x - p.x) ** 2 + (z - p.z) ** 2) / (2 * p.s * p.s)) * (D.tint ? 1 : 0);
    w += g; c = c.map((v, n) => v + g * p.rgb[n]);
  }
  const a = Math.min(w, 1) * 0.55;
  for (let n = 0; n < 3; n++) col[k * 3 + n] = base[n] * (1 - a) + (w > 0 ? c[n] / w : 0) * a;
}
const idx = new Uint32Array((N - 1) * (N - 1) * 6); let q = 0;
for (let j = 0; j < N - 1; j++) for (let i = 0; i < N - 1; i++) {
  const a = j * N + i; idx.set([a, a + N, a + 1, a + 1, a + N, a + N + 1], q); q += 6;
}

function sh(type, src) { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s);
  if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw gl.getShaderInfoLog(s); return s; }
function prog(vs, fs) { const p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, vs));
  gl.attachShader(p, sh(gl.FRAGMENT_SHADER, fs)); gl.linkProgram(p); return p; }

const terr = prog(`#version 300 es
in vec3 aPos; in vec3 aCol; uniform mat4 uMVP; out vec3 vPos; out vec3 vCol;
void main(){ vPos = aPos; vCol = aCol; gl_Position = uMVP * vec4(aPos, 1.0); }`,
`#version 300 es
precision highp float;
in vec3 vPos; in vec3 vCol; uniform float uBands; uniform vec3 uLine; out vec4 o;
void main(){
  vec3 n = normalize(cross(dFdx(vPos), dFdy(vPos))); if (n.y < 0.0) n = -n;
  float light = clamp(dot(n, normalize(vec3(-0.55, 0.85, 0.35))), 0.0, 1.0);
  vec3 c = vCol * (0.78 + 0.26 * light);
  float f = vPos.y * uBands, d = abs(fract(f + 0.5) - 0.5), w = fwidth(f);
  float line = (1.0 - smoothstep(0.0, 1.3 * w, d)) * smoothstep(0.01, 0.035, vPos.y);
  float major = 1.0 - step(0.5, mod(floor(f + 0.5), 5.0));
  c = mix(c, uLine, line * (0.45 + 0.4 * major));
  float r = length(vPos.xz);
  o = vec4(c, 1.0 - smoothstep(0.78, 0.98, r));
}`);
const flat = prog(`#version 300 es
in vec3 aPos; uniform mat4 uMVP; uniform float uPt;
void main(){ gl_Position = uMVP * vec4(aPos, 1.0); gl_PointSize = uPt; }`,
`#version 300 es
precision highp float; uniform vec4 uC; out vec4 o;
void main(){ vec2 d = gl_PointCoord - 0.5; float r = length(d);
  o = vec4(uC.rgb, uC.a * (1.0 - smoothstep(0.38, 0.5, r))); }`);

const vao = gl.createVertexArray(); gl.bindVertexArray(vao);
const pbuf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, pbuf); gl.bufferData(gl.ARRAY_BUFFER, pos, gl.DYNAMIC_DRAW);
let L = gl.getAttribLocation(terr, 'aPos'); gl.enableVertexAttribArray(L); gl.vertexAttribPointer(L, 3, gl.FLOAT, false, 0, 0);
const cbuf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, cbuf); gl.bufferData(gl.ARRAY_BUFFER, col, gl.STATIC_DRAW);
L = gl.getAttribLocation(terr, 'aCol'); gl.enableVertexAttribArray(L); gl.vertexAttribPointer(L, 3, gl.FLOAT, false, 0, 0);
const ibuf = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ibuf); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, idx, gl.STATIC_DRAW);

// trail: a dashed path that winds up to the summit of the first peak
const trailVao = gl.createVertexArray(), tbuf = gl.createBuffer(); let trailN = 0;
const trailXZ = [];
if (D.trail) {
  const p = P[0];
  for (let i = 0; i <= 70; i++) { const t = i / 70, ang = 2.4 + t * 4.2, r = 0.62 * (1 - t) ** 1.1;
    trailXZ.push([p.x + r * Math.cos(ang), p.z + r * Math.sin(ang)]); }
  trailN = trailXZ.length;
  gl.bindVertexArray(trailVao); gl.bindBuffer(gl.ARRAY_BUFFER, tbuf);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(trailN * 3), gl.DYNAMIC_DRAW);
  L = gl.getAttribLocation(flat, 'aPos'); gl.enableVertexAttribArray(L); gl.vertexAttribPointer(L, 3, gl.FLOAT, false, 0, 0);
  gl.bindVertexArray(null);
}

// labels and the summit pin are HTML, placed on screen every frame
const labels = P.filter(p => p.label).sort((a, b) => b.h - a.h).map(p => {
  const el = document.createElement('div'); el.className = 'lbl' + (p.top ? ' top' : '');
  el.innerHTML = `<b><span class="sw" style="background:${p.color}"></span>${p.label}</b>${p.sub || ''}`;
  wrap.appendChild(el); return [p, el]; });
let pin = null;
if (D.pin !== null) { pin = document.createElement('div'); pin.className = 'pin'; wrap.appendChild(pin); }

// small matrix helpers (column-major)
const persp = (f, a, n, fa) => { const t = 1 / Math.tan(f / 2);
  return [t / a, 0, 0, 0, 0, t, 0, 0, 0, 0, (fa + n) / (n - fa), -1, 0, 0, 2 * fa * n / (n - fa), 0]; };
const sub = (a, b) => a.map((v, i) => v - b[i]), cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const norm = a => { const l = Math.hypot(...a); return a.map(v => v / l); }, dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const look = (e, c) => { const z = norm(sub(e, c)), x = norm(cross([0, 1, 0], z)), y = cross(z, x);
  return [x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -dot(x, e), -dot(y, e), -dot(z, e), 1]; };
const mul = (a, b) => { const r = new Array(16).fill(0);
  for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) for (let k = 0; k < 4; k++) r[j * 4 + i] += a[k * 4 + i] * b[j * 4 + k]; return r; };
const proj = (m, v) => { const x = m[0] * v[0] + m[4] * v[1] + m[8] * v[2] + m[12], y = m[1] * v[0] + m[5] * v[1] + m[9] * v[2] + m[13],
  w = m[3] * v[0] + m[7] * v[1] + m[11] * v[2] + m[15]; return [x / w, y / w, w]; };

let az = D.az, el = D.el, drag = null, idleSince = 0, k = reduce ? 1 : 0, t0 = null, last = null, visible = true, running = false;
cv.addEventListener('pointerdown', e => { drag = [e.clientX, e.clientY, az, el]; cv.setPointerCapture(e.pointerId); });
cv.addEventListener('pointermove', e => { if (!drag) return;
  az = drag[2] - (e.clientX - drag[0]) * 0.008; el = Math.min(1.2, Math.max(0.25, drag[3] + (e.clientY - drag[1]) * 0.005)); kick(); });
cv.addEventListener('pointerup', () => { drag = null; idleSince = performance.now(); });

function size() { const r = Math.min(devicePixelRatio || 1, 2);
  cv.width = Math.round(cv.clientWidth * r); cv.height = Math.round(cv.clientHeight * r); kick(); }
new ResizeObserver(size).observe(cv);
new IntersectionObserver(es => { visible = es[0].isIntersecting; kick(); }).observe(cv);
document.addEventListener('visibilitychange', kick);

function heights(kk) {
  for (let i = 0; i < N * N; i++) pos[i * 3 + 1] = full[i] * kk;
  gl.bindBuffer(gl.ARRAY_BUFFER, pbuf); gl.bufferSubData(gl.ARRAY_BUFFER, 0, pos);
  if (trailN) { const a = new Float32Array(trailN * 3);
    trailXZ.forEach(([x, z], i) => a.set([x, H(x, z) * kk + 0.012, z], i * 3));
    gl.bindBuffer(gl.ARRAY_BUFFER, tbuf); gl.bufferSubData(gl.ARRAY_BUFFER, 0, a); }
}
heights(k);

function frame(now) {
  running = false;
  if (!visible || document.hidden) return;
  if (t0 === null) t0 = now;
  const dt = last === null ? 0 : (now - last) / 1000; last = now;
  if (k < 1) { const u = Math.min((now - t0) / 1700, 1); k = 1 - (1 - u) ** 3; heights(k); }
  if (!reduce && !drag && now - idleSince > 1200) az += dt * 0.07;
  draw();
  if (!reduce || k < 1) { running = true; requestAnimationFrame(frame); }
}
function kick() { if (!running && visible && !document.hidden) { running = true; last = null; requestAnimationFrame(frame); } }

function draw() {
  const w = cv.width, h = cv.height; gl.viewport(0, 0, w, h);
  gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
  gl.enable(gl.DEPTH_TEST); gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
  const R = D.dist, eye = [R * Math.cos(el) * Math.sin(az), R * Math.sin(el), R * Math.cos(el) * Math.cos(az)];
  const mvp = mul(persp(0.62, w / h, 0.1, 20), look(eye, [0, D.lookY, 0]));
  gl.useProgram(terr); gl.bindVertexArray(vao);
  gl.uniformMatrix4fv(gl.getUniformLocation(terr, 'uMVP'), false, mvp);
  gl.uniform1f(gl.getUniformLocation(terr, 'uBands'), D.bands);
  gl.uniform3fv(gl.getUniformLocation(terr, 'uLine'), hex('#14322B'));
  gl.drawElements(gl.TRIANGLES, idx.length, gl.UNSIGNED_INT, 0);
  if (trailN) { gl.useProgram(flat); gl.bindVertexArray(trailVao);
    gl.uniformMatrix4fv(gl.getUniformLocation(flat, 'uMVP'), false, mvp);
    gl.uniform4fv(gl.getUniformLocation(flat, 'uC'), [0.949, 0.647, 0.255, 1]);
    gl.uniform1f(gl.getUniformLocation(flat, 'uPt'), 5 * Math.min(devicePixelRatio || 1, 2));
    gl.disable(gl.DEPTH_TEST); gl.drawArrays(gl.POINTS, 0, Math.round(trailN * k)); }
  gl.bindVertexArray(null);
  const cw = cv.clientWidth, ch = cv.clientHeight;
  const place = (el2, x, y, z) => { const p = proj(mvp, [x, y, z]);
    if (p[2] <= 0) { el2.style.display = 'none'; return; } el2.style.display = '';
    el2.style.left = ((p[0] * 0.5 + 0.5) * cw) + 'px'; el2.style.top = ((0.5 - p[1] * 0.5) * ch) + 'px';
    el2.style.zIndex = String(1000 - Math.round(p[2] * 100)); };
  // the better match keeps its label when two labels collide
  const taken = [];
  for (const [p, el2] of labels) {
    place(el2, p.x, H(p.x, p.z) * k + 0.02, p.z);
    if (el2.style.display === 'none') continue;
    const x = parseFloat(el2.style.left), y = parseFloat(el2.style.top), w = el2.offsetWidth, h = el2.offsetHeight;
    const box = [x - w / 2 - 4, y - h - 2, x + w / 2 + 4, y];
    const hit = taken.some(b => box[0] < b[2] && box[2] > b[0] && box[1] < b[3] && box[3] > b[1]);
    el2.style.opacity = hit ? '0' : '1';
    if (!hit) taken.push(box);
  }
  if (pin) { const p = P[D.pin]; place(pin, p.x, H(p.x, p.z) * k + 0.01, p.z); }
}
}
</script></body></html>"""


def _render(data, height):
    # The HTML is built only from PathFinder's own data files, never from user input.
    page = _TEMPLATE.replace("__DATA__", json.dumps(data))
    if hasattr(st, "iframe"):                       # Streamlit 1.5x and newer
        st.iframe(page, height=height)
    else:                                           # older Streamlit
        from streamlit.components.v1 import html as legacy_html
        legacy_html(page, height=height)


def login_landscape(height=360):
    """The login page's signature: contour-lined hills and a trail winding to a summit."""
    peaks = [dict(x=0.12, z=-0.08, h=0.62, s=0.21), dict(x=-0.52, z=0.34, h=0.3, s=0.16),
             dict(x=0.55, z=0.42, h=0.24, s=0.14), dict(x=-0.36, z=-0.52, h=0.27, s=0.17),
             dict(x=0.62, z=-0.5, h=0.18, s=0.12)]
    _render(dict(peaks=peaks, rough=1.0, tint=False, base="#F1F4F2", bands=22, trail=True, pin=0,
                 az=0.6, el=0.62, dist=2.7, lookY=0.12,
                 aria="A 3D map of hills with a trail winding up to a summit."), height)


def match_landscape(domains, results, top, height=460):
    """One mountain per domain. The best match stands in the middle; height is the match score."""
    order = sorted(domains, key=lambda d: results.get(d, {}).get("score", 0), reverse=True)
    peaks = []
    ring = order[1:]
    for i, d in enumerate(order):
        score = results.get(d, {}).get("score", 0)
        if i == 0:
            x, z = 0.0, 0.0
        else:
            ang = (i - 1) / len(ring) * 2 * math.pi + 0.35
            r = 0.5 if i % 2 else 0.64
            x, z = r * math.cos(ang), r * math.sin(ang)
        peaks.append(dict(x=round(x, 3), z=round(z, 3), h=round(0.05 + 0.55 * score / 100, 3), s=0.12 if i else 0.15,
                          color=domains[d]["color"], top=d in top,
                          label=domains[d].get("short", domains[d]["name"]), sub=f"{score:.0f}% match"))
    names = ", ".join(f'{domains[d].get("short", domains[d]["name"])} {results[d]["score"]:.0f}%' for d in top)
    _render(dict(peaks=peaks, rough=0.6, tint=True, base="#F1F4F2", bands=26, trail=False, pin=0,
                 az=0.25, el=0.68, dist=2.55, lookY=0.1,
                 aria=f"3D landscape of your matches. Your top matches: {names}."), height)
