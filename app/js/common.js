export const acqLabel = {
  auction: 'Auction', trade: 'Trade', retained: 'Retained', replacement: 'Replacement', 'right-to-match': 'RTM', inferred: 'Inferred'
};

let cache;
export async function loadData() {
  if (cache) return cache;
  const res = await fetch('./data/ipl-data.json');
  if (!res.ok) throw new Error('Dataset not found. Run build script.');
  cache = await res.json();
  return cache;
}

export function shell(active) {
  const nav = [
    ['index.html', 'Home'],
    ['seasons.html', 'Seasons'],
    ['teams.html', 'Teams'],
    ['players.html', 'Players'],
  ].map(([href, label]) => `<a class="${active===label?'active':''}" href="./${href}">${label}</a>`).join('');
  return `<header class="topbar"><div class="topbar-inner"><div class="brand">IPL Timecapsule</div><nav class="nav">${nav}</nav></div></header>`;
}

export function imgOrFallback(url, cls='avatar') {
  return `<img class="${cls}" src="${url || 'https://upload.wikimedia.org/wikipedia/commons/7/7c/Profile_avatar_placeholder_large.png'}" loading="lazy"/>`;
}

export function fmtCap(c, cls) {
  if (!c) return '<span class="muted">Not available</span>';
  return `<a href="./player.html?id=${encodeURIComponent(c.playerId||'')}" class="tag ${cls}">${c.playerName}${c.value ? ` (${c.value})` : ''}</a>`;
}

export function linkPlayer(id, name) { return `<a href="./player.html?id=${encodeURIComponent(id)}">${name}</a>`; }
export function statBars(player) {
  const s = player.stats;
  const r = Math.min(100, (s.runs / 8000) * 100);
  const w = Math.min(100, (s.wickets / 220) * 100);
  const m = Math.min(100, (s.matches / 280) * 100);
  return `<div class="bar-wrap">
    <div class="muted">Runs ${s.runs}</div><div class="bar"><i style="width:${r}%"></i></div>
    <div class="muted">Wickets ${s.wickets}</div><div class="bar"><i style="width:${w}%"></i></div>
    <div class="muted">Matches ${s.matches}</div><div class="bar"><i style="width:${m}%"></i></div>
  </div>`;
}
