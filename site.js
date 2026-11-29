/* Renders the portfolio sections from window.SITE (assets/data.js) and runs the point-cloud viewer. */
(function () {
  const S = window.SITE;
  const $ = (id) => document.getElementById(id);
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const logo = (domain) => `https://www.google.com/s2/favicons?domain=${encodeURIComponent(domain)}&sz=64`;
  /* Official logo, else a custom icon (assets/icons.js), else a letter tile */
  const icon = (o, name) => {
    if (o.logo) return `<img src="${logo(o.logo)}" alt="" loading="lazy">`;
    const svg = window.ICONS && ICONS.get(name);
    if (svg) return `<span class="glyph${ICONS.flag(name) ? ' glyph--flag' : ''}">${svg}</span>`;
    return `<span class="mono" aria-hidden="true">${esc((name || '?').trim().charAt(0).toUpperCase())}</span>`;
  };
  $('year').textContent = new Date().getFullYear();

  /* Tabs helper: a row of buttons that switches what a render function shows */
  function tabs(host, names, onPick) {
    host.innerHTML = names.map((n, i) => `<button type="button" role="tab" aria-selected="${i === 0}">${esc(n)}</button>`).join('');
    const btns = [...host.children];
    btns.forEach((b, i) => b.addEventListener('click', () => {
      btns.forEach((x, j) => x.setAttribute('aria-selected', String(j === i)));
      onPick(i);
    }));
    onPick(0);
  }

  /* Skills */
  const skillGroups = [
    ['AI and simulation', ['AI and machine learning', 'Simulation']],
    ['Robotics and hardware', ['Robotics', 'Embedded and hardware', 'Design and fabrication']],
    ['Code and tools', ['Programming languages', 'DevOps and tools']],
    ['Ways of working and languages', ['Ways of working', 'Spoken languages']],
  ];
  const rank = { Expert: 0, Proficient: 1, Familiar: 2 };
  tabs($('skill-tabs'), skillGroups.map((g) => g[0]), (i) => {
    const list = S.skills.filter((s) => skillGroups[i][1].includes(s.t))
      .sort((a, b) => (rank[a.lv] ?? 3) - (rank[b.lv] ?? 3)
        || (!a.lv && !b.lv ? skillGroups[i][1].indexOf(a.t) - skillGroups[i][1].indexOf(b.t) : 0)
        || a.n.localeCompare(b.n, 'en', { sensitivity: 'base' }));
    /* By proficiency, then A to Z; unrated items (ways of working, then languages) keep their sub-group */
    $('skill-list').innerHTML = list.map((s) => {
      const tag = s.url ? 'a' : 'div';
      const href = s.url ? ` href="${esc(s.url)}" target="_blank" rel="noopener"` : '';
      return `<${tag} class="skill"${href}><span class="ico">${icon(s, s.n)}</span><span class="name">${esc(s.n)}</span>${s.lv ? `<span class="lvl lvl--${esc(s.lv.toLowerCase())}">${esc(s.lv)}</span>` : ''}</${tag}>`;
    }).join('');
  });

  /* Projects */
  const projCard = (p) => `
    <a class="card" href="project.html?id=${encodeURIComponent(p.id)}">
      <img class="card__img" src="${esc(p.cover)}" alt="" loading="lazy">
      <div class="card__body">
        <div class="card__title">${p.thumb ? `<img class="thumb" src="${esc(p.thumb)}" alt="" loading="lazy">` : `<img class="thumb" src="${esc(p.cover)}" alt="" loading="lazy">`}<span>${esc(p.name)}</span></div>
        <p class="card__text">${esc(p.text)}</p>
        <div class="tags">${(p.tags || []).map((t) => `<span class="tag">${esc(t)}</span>`).join('')}</div>
      </div>
    </a>`;
  const words = ['Zero', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten', 'Eleven', 'Twelve', 'Thirteen', 'Fourteen', 'Fifteen', 'Sixteen', 'Seventeen', 'Eighteen', 'Nineteen', 'Twenty', 'Twenty-one', 'Twenty-two', 'Twenty-three', 'Twenty-four', 'Twenty-five'];
  const n = S.projects.length;
  $('projects-lede').textContent = `${words[n] || n} builds, most of them with motors: robot learning, swarms, perception, embedded control and a few experiments.`;
  const projectViews = [['Featured', (p) => p.featured], ['All projects', () => true]]
    .concat(S.categories.map((c) => [c, (p) => p.cat === c]));
  tabs($('project-tabs'), projectViews.map((v) => v[0]), (i) => {
    $('project-list').innerHTML = S.projects.filter(projectViews[i][1]).map(projCard).join('');
  });

  /* Papers */
  const thumbOf = (id) => { const q = S.projects.find((x) => x.id === id) || {}; return q.thumb || q.cover || ''; };
  $('paper-list').innerHTML = S.papers.map((p) => `
    <article class="entry paper">
      <div class="ico"><img class="thumb" src="${esc(thumbOf(p.project))}" alt="" loading="lazy"></div>
      <div>
        <h3><a href="project.html?id=${encodeURIComponent(p.project)}">${esc(p.title)}</a></h3>
        <p class="when">${esc(p.status)}, ${esc(p.year)}${p.areas ? `<span class="tag">${esc(p.areas)}</span>` : ''}</p>
        <p class="org">${esc(p.summary)}</p>
      </div>
    </article>`).join('');

  /* Experience, education, activities */
  const entry = (e) => `
    <article class="entry">
      <div class="ico">${icon(e, e.org)}</div>
      <div>
        <h3>${esc(e.role)}</h3>
        <p class="org">${e.url ? `<a href="${esc(e.url)}" target="_blank" rel="noopener">${esc(e.org)}</a>` : esc(e.org)}</p>
        <p class="when">${esc(e.when)}</p>
        ${e.points ? `<ul>${e.points.map((x) => `<li>${esc(x)}</li>`).join('')}</ul>` : ''}
      </div>
    </article>`;
  $('exp-list').innerHTML = S.experience.map(entry).join('');
  $('edu-list').innerHTML = S.education.map(entry).join('');
  $('act-list').innerHTML = S.activities.map(entry).join('');

  /* Certificates */
  $('cert-list').innerHTML = S.certs.map((c) => `
    <tr>
      <td><div class="cert"><img src="${logo(c.logo)}" alt="" loading="lazy"><span>${esc(c.name)}</span></div></td>
      <td class="muted">${esc(c.issuer)}</td>
      <td class="muted">${esc(c.topics)}</td>
      <td><a href="${esc(c.verify)}" target="_blank" rel="noopener">Verify</a></td>
    </tr>`).join('');

  /* Point-cloud viewer: same data as the robots section of the previous site */
  const robots = [
    ['quadruped', 'Quadruped'], ['so-arm', 'SO-ARM'], ['balance', 'Balancing robot'],
    ['turtlebot', 'TurtleBot3'], ['revo2', 'Revo 2 hand'],
    ['piper', 'Piper arm'], ['ur5e', 'UR5e'], ['dobot', 'Dobot Magician'], ['picar', 'PiCar-X'],
  ];
  const canvas = $('cloud');
  const ctx = canvas.getContext('2d');
  const cache = {};
  let slide = 0, elapsed = 0, shown = -1;
  const SLIDE_MS = 5000;
  let cur = null, yaw = 0.6, pitch = 0.42, drag = null, idle = 2000, last = performance.now(), visible = true;
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;

  function decode(j) {
    const raw = atob(j.pts), buf = new ArrayBuffer(raw.length), u8 = new Uint8Array(buf);
    for (let i = 0; i < raw.length; i++) u8[i] = raw.charCodeAt(i);
    const q = new Int16Array(buf), n = j.n;
    const x = new Float32Array(n), y = new Float32Array(n), z = new Float32Array(n), m = new Uint8Array(n);
    const fr = atob(j.found);
    let zmin = Infinity, zmax = -Infinity;
    for (let i = 0; i < n; i++) {
      x[i] = q[i * 3] / 32767; y[i] = q[i * 3 + 1] / 32767; z[i] = q[i * 3 + 2] / 32767;
      m[i] = (fr.charCodeAt(i >> 3) >> (7 - (i & 7))) & 1;
      if (z[i] < zmin) zmin = z[i]; if (z[i] > zmax) zmax = z[i];
    }
    const zc = (zmin + zmax) / 2; let r = 0;
    for (let i = 0; i < n; i++) { z[i] -= zc; r = Math.max(r, Math.hypot(x[i], y[i], z[i])); }
    return { x, y, z, m, n, r: r || 1, order: new Uint32Array(n), depth: new Float32Array(n), px: new Float32Array(n), py: new Float32Array(n) };
  }
  function load(key) {
    if (!cache[key]) cache[key] = fetch(`assets/clouds/${key}.json`).then((r) => r.json()).then(decode);
    return cache[key];
  }
  function pick(i) {
    slide = i; elapsed = 0;
    [...$('cloud-pick').children].forEach((b, j) => b.setAttribute('aria-pressed', String(j === i)));
    canvas.setAttribute('aria-label', `Point cloud of the ${robots[i][1]}, rebuilt from its 3D model. Drag to turn it.`);
    load(robots[i][0]).then((d) => { cur = d; });
  }
  $('cloud-pick').innerHTML = robots.map((r) => `<button type="button" aria-pressed="false">${esc(r[1])}</button>`).join('');
  [...$('cloud-pick').children].forEach((b, i) => b.addEventListener('click', () => pick(i)));
  pick(0);

  function size() {
    const d = Math.min(devicePixelRatio || 1, 2);
    canvas.width = Math.round(canvas.clientWidth * d);
    canvas.height = Math.round(canvas.clientHeight * d);
  }
  new ResizeObserver(size).observe(canvas);
  canvas.addEventListener('pointerdown', (e) => { drag = { x: e.clientX, y: e.clientY }; canvas.setPointerCapture(e.pointerId); });
  canvas.addEventListener('pointermove', (e) => {
    if (!drag) return;
    yaw += (e.clientX - drag.x) * 0.01;
    pitch = Math.max(-1.3, Math.min(1.3, pitch + (e.clientY - drag.y) * 0.01));
    drag = { x: e.clientX, y: e.clientY }; idle = 0;
  });
  const end = () => { drag = null; };
  canvas.addEventListener('pointerup', end); canvas.addEventListener('pointercancel', end);
  new IntersectionObserver((es) => { visible = es[0].isIntersecting; }).observe(canvas);

  function frame(t) {
    const dt = Math.min(t - last, 50); last = t; idle += dt;
    if (visible && cur) {
      if (!drag && !still && idle > 1500) yaw += dt * 0.00035;
      /* Slideshow: a click jumps to that robot and restarts the countdown; dragging only pauses it */
      if (!still && !drag && !document.hidden) {
        elapsed += dt;
        if (elapsed >= SLIDE_MS) pick((slide + 1) % robots.length);
      }
      $('cloud-progress').style.width = `${(100 * elapsed / SLIDE_MS).toFixed(2)}%`;
      const left = Math.max(1, Math.ceil((SLIDE_MS - elapsed) / 1000));
      if (left !== shown && !still) { shown = left; $('cloud-next').textContent = `Next: ${robots[(slide + 1) % robots.length][1]} in ${left} s.`; }
      const d = cur, W = canvas.width, H = canvas.height;
      const sc = Math.min(W, H) * 0.46 / d.r, cx = W / 2, cy = H / 2;
      const cyw = Math.cos(yaw), syw = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch);
      for (let i = 0; i < d.n; i++) {
        const X = d.x[i] * cyw - d.y[i] * syw, Y = d.x[i] * syw + d.y[i] * cyw;
        d.px[i] = cx + X * sc; d.py[i] = cy - (d.z[i] * cp - Y * sp) * sc; d.depth[i] = d.z[i] * sp + Y * cp; d.order[i] = i;
      }
      d.order.sort((a, b) => d.depth[b] - d.depth[a]);
      ctx.clearRect(0, 0, W, H);
      const dot = Math.max(1.2, (Math.min(devicePixelRatio || 1, 2)) * 1.25);
      for (let k = 0; k < d.n; k++) {
        const i = d.order[k], f = 0.45 + 0.55 * (0.5 - 0.5 * d.depth[i] / d.r);
        ctx.fillStyle = d.m[i] ? `rgba(0,113,227,${0.55 + 0.45 * f})` : `rgba(${150 - 110 * f | 0},${150 - 108 * f | 0},${155 - 105 * f | 0},${0.3 + 0.65 * f})`;
        ctx.fillRect(d.px[i], d.py[i], dot, dot);
      }
    }
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
})();
