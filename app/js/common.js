import { esc, movement, price } from './format.js';
import { colours, shortName } from './teams.js';

const NAV = [['seasons.html', 'Seasons'], ['teams.html', 'Teams'], ['players.html', 'Players']];

/** Draw the page frame at once, then load the data and hand it to `render(main, data)`. */
export async function page(active, render, { hasOwnSearch = false } = {}) {
  document.body.innerHTML = `
    <a class="skip" href="#main">Skip to content</a>
    <header class="site"><div class="wrap">
      <a class="wordmark" href="./index.html">IPL Timecapsule</a>
      <nav aria-label="Main">${NAV.map(([href, label]) => `<a href="./${href}"${label === active ? ' aria-current="page"' : ''}>${label}</a>`).join('')}</nav>
      ${hasOwnSearch ? '' : `<form class="find" action="./players.html" role="search">
        <label class="sr" for="find">Find a player</label>
        <input id="find" name="q" type="search" placeholder="Find a player" autocomplete="off"></form>`}
    </div></header>
    <main id="main"><p class="wrap status" role="status">Loading the records…</p></main>
    <footer class="site"><div class="wrap">
      <p>Match figures are computed from <a href="https://cricsheet.org/">Cricsheet</a> ball-by-ball data. Squads, prices, caps and photos come from <a href="https://en.wikipedia.org/wiki/Indian_Premier_League">Wikipedia</a>.</p>
      <p>A fan project, not connected with the IPL or the BCCI.<span id="updated"></span></p>
    </div></footer>`;
  const main = document.getElementById('main');
  try {
    const data = await loadData();
    const updated = new Date(data.meta.generatedAt).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' });
    document.getElementById('updated').textContent = ` Data updated ${updated}.`;
    render(main, data);
  } catch (error) {
    console.error(error);
    main.innerHTML = '<p class="wrap status">The records couldn’t be loaded. Check your connection and reload the page.</p>';
  }
}

async function loadData() {
  const response = await fetch('./data/ipl-data.json');
  if (!response.ok) throw new Error(`Dataset request failed: ${response.status}`);
  const data = await response.json();
  data.playerById = new Map(data.players.map((p) => [p.id, p]));
  data.teamById = new Map(data.teams.map((t) => [t.id, t]));
  data.seasonByYear = new Map(data.seasons.map((s) => [s.year, s]));
  data.lastPlayed = data.seasons.findLast((s) => s.champion);
  return data;
}

export const param = (name) => new URLSearchParams(location.search).get(name) ?? '';
export const setTitle = (text) => { document.title = `${text} | IPL Timecapsule`; };

export function playerLink(data, id, fallback = '') {
  const player = data.playerById.get(id);
  return player ? `<a href="./player.html?id=${encodeURIComponent(id)}">${esc(player.fullName)}</a>` : esc(fallback);
}

export const teamLink = (data, id, year) =>
  `<a href="./teams.html?id=${id}${year ? `&year=${year}` : ''}">${esc(data.teamById.get(id)?.name ?? id)}</a>`;

export const chip = (id) => `<span class="chip" style="${colours(id)}">${esc(shortName(id))}</span>`;

/** Row of year links. `teamOf(season)` picks the club whose colour marks each year. */
export function yearStrip(seasons, selected, href, teamOf) {
  return `<nav class="years" aria-label="Season">${seasons.map((s) => {
    const team = teamOf(s);
    return `<a href="${href(s.year)}"${s.year === selected ? ' aria-current="true"' : ''} style="${team ? colours(team) : ''}"${team ? '' : ' class="unplayed"'}>${s.year}</a>`;
  }).join('')}</nav>`;
}

/** Bring the selected year into view inside its own scroller, without moving the page. */
export function revealSelectedYear(root) {
  const strip = root.querySelector('.years');
  const current = strip?.querySelector('[aria-current]');
  if (current) strip.scrollLeft = current.offsetLeft - strip.offsetLeft - strip.clientWidth / 2 + current.clientWidth / 2;
}

export function squadList(data, squad) {
  const byName = (x) => data.playerById.get(x.playerId)?.fullName ?? x.playerName;
  const rows = [...squad].sort((a, b) => (b.priceInLakh ?? -1) - (a.priceInLakh ?? -1) || byName(a).localeCompare(byName(b)));
  return `<ul class="squad">${rows.map((x) => `<li><span>${playerLink(data, x.playerId, x.playerName)}</span>
    <span class="how">${movement(x.acquisition, x.source)}</span><span class="price">${esc(price(x))}</span></li>`).join('')}</ul>`;
}

/** Ranked list with a bar behind each figure. rows: [{ label, value, text, team }] */
export function bars(rows) {
  const top = Math.max(...rows.map((r) => r.value));
  return `<ol class="bars">${rows.map((r) => `<li><span class="who">${r.label}</span><b>${esc(r.text)}</b>
    <i style="width:${(r.value / top) * 100}%;${colours(r.team)}"></i></li>`).join('')}</ol>`;
}

/** The club a player has spent most seasons with. */
export function mainTeam(player) {
  const seasons = {};
  for (const { teamId } of player.timeline) seasons[teamId] = (seasons[teamId] ?? 0) + 1;
  return Object.keys(seasons).sort((a, b) => seasons[b] - seasons[a])[0];
}
