// Every word and button on the page: is it cut off, covered, or on top of another one?
window.__layout = () => {
  const bad = [], seen = [], W = innerWidth, H = innerHeight;
  const vis = e => { for (let x = e; x && x !== document.documentElement; x = x.parentElement) { const c = getComputedStyle(x); if (c.display === 'none' || c.visibility === 'hidden' || +c.opacity < .05) return false; } return true; };
  const open = document.querySelector('dialog[open]') || (!document.getElementById('album').hidden && (document.getElementById('one').hidden ? document.getElementById('album') : document.getElementById('one'))) || document.body;
  const els = [...open.querySelectorAll('button,b,h1,h2,p,strong,small,span,label')].filter(e => (e.tagName === 'BUTTON' ? !e.classList.contains('spot') : e.children.length === 0 && e.textContent.trim()) && vis(e));
  for (const e of els) { const r = e.getBoundingClientRect(); if (r.width < 2 || r.height < 2) continue; const name = (e.id || e.getAttribute('aria-label') || e.textContent.trim().slice(0, 24) || e.tagName), scroller = e.closest('dialog,#album');
    if ((r.left < -1 || r.right > W + 1 || r.top < -1 || r.bottom > H + 1) && !(scroller && scroller.scrollHeight > scroller.clientHeight + 1)) bad.push(`${name} runs off the page (${[r.left, r.top, r.right, r.bottom].map(Math.round)})`);
    if (e.scrollWidth > e.clientWidth + 1 && e.clientWidth && getComputedStyle(e).display !== 'inline') bad.push(`${name} text is wider than its box`);
    const x = Math.min(W - 2, Math.max(1, r.left + r.width / 2)), y = Math.min(H - 2, Math.max(1, r.top + r.height / 2)), top = document.elementFromPoint(x, y);
    if (e.tagName === 'BUTTON' && r.top >= 0 && r.bottom <= H && top && !e.contains(top) && !top.contains(e)) bad.push(`${name} is covered by ${top.id || top.tagName}`);
    if (e.tagName === 'BUTTON' && (r.width < 26 || r.height < 26)) bad.push(`${name} is small ${Math.round(r.width)}x${Math.round(r.height)}`);
    for (const [o, q, n] of seen) if (!o.contains(e) && !e.contains(o)) { const w = Math.min(q.right, r.right) - Math.max(q.left, r.left), h = Math.min(q.bottom, r.bottom) - Math.max(q.top, r.top); if (w > 2 && h > 2) bad.push(`${name} overlaps ${n} by ${Math.round(w)}x${Math.round(h)}`); }
    seen.push([e, r, name]); }
  return bad;
};
