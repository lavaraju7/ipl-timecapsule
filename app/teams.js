import { page, param, setTitle, playerLink, yearStrip, revealSelectedYear, squadList, bars } from './js/common.js';
import { esc, yearRanges } from './js/format.js';
import { clubIds, colours, currentId, shortName } from './js/teams.js';

page('Teams', (main, data) => {
  const id = param('id');
  if (data.teamById.has(id)) showTeam(main, data, currentId(id));
  else showAll(main, data);
});

/** Everything the seasons say about one club, under all its names. */
function clubRecord(data, id) {
  const ids = clubIds(id);
  const entries = data.seasons.flatMap((s) => s.teams.filter((t) => ids.includes(t.teamId)).map((t) => ({ season: s, team: t })));
  const yearsWhere = (key) => data.seasons.filter((s) => ids.includes(s[key])).map((s) => s.year);
  return { entries, years: entries.map((e) => e.season.year), won: yearsWhere('champion'), lost: yearsWhere('runnerUp') };
}

function showAll(main, data) {
  setTitle('Teams');
  const active = new Set(data.seasons.at(-1).teams.map((t) => t.teamId));
  const clubs = data.teams.filter((t) => currentId(t.id) === t.id).map((t) => ({ ...t, ...clubRecord(data, t.id) }))
    .sort((a, b) => b.won.length - a.won.length || b.lost.length - a.lost.length || a.name.localeCompare(b.name));
  const tile = (c) => `<li><a href="./teams.html?id=${c.id}" style="${colours(c.id)}">
    <b>${shortName(c.id)}</b><strong>${esc(c.name)}</strong>
    <span>${c.won.length ? `Champions ${c.won.join(', ')}` : c.lost.length ? `Runners-up ${c.lost.join(', ')}` : 'No finals yet'}</span>
    <span>${active.has(c.id) ? `Since ${c.years[0]}` : `Played ${yearRanges(c.years)}`}</span></a></li>`;
  main.innerHTML = `<section class="wrap opening"><h1>Teams</h1><p>Ordered by titles won, then by finals lost.</p></section>
    <section class="wrap"><ul class="clubs">${clubs.filter((c) => active.has(c.id)).map(tile).join('')}</ul></section>
    <section class="wrap"><h2>No longer playing</h2><ul class="clubs">${clubs.filter((c) => !active.has(c.id)).map(tile).join('').replaceAll('No finals yet', 'Never reached a final')}</ul></section>`;
}

function showTeam(main, data, id) {
  const { entries, years, won, lost } = clubRecord(data, id);
  const chosen = entries.find((e) => e.season.year === Number(param('year'))) ?? entries.at(-1);
  const formerIds = clubIds(id).filter((x) => x !== id);
  const lastUnder = (old) => entries.findLast((e) => e.team.teamId === old).season.year;
  setTitle(data.teamById.get(id).name);

  main.innerHTML = `
    <section class="banner" style="${colours(id)}"><div class="wrap">
      <h1>${esc(data.teamById.get(id).name)}</h1>
      <div><p class="lead">${won.length ? `Champions ${won.join(', ')}` : 'Yet to win a title'}</p>
      <p>${lost.length ? `Runners-up ${lost.join(', ')}. ` : ''}Seasons: ${yearRanges(years)}.
        ${formerIds.map((old) => `Called ${esc(data.teamById.get(old).name)} until ${lastUnder(old)}.`).join('')}</p></div>
    </div></section>
    <div class="wrap under">${yearStrip(entries.map((e) => e.season), chosen.season.year, (y) => `./teams.html?id=${id}&year=${y}`, () => id)}</div>
    <div class="wrap split">
      <section><h2 id="squad">${chosen.season.year} squad</h2>
        ${squadList(data, chosen.team.players)}
        <p><a href="./seasons.html?year=${chosen.season.year}">All ${chosen.season.year} squads</a></p></section>
      <section><h2>Most seasons here</h2>${longestServing(data, id)}</section>
    </div>`;
  revealSelectedYear(main);
}

function longestServing(data, id) {
  const ids = clubIds(id);
  const rows = data.players.map((p) => ({ p, seasons: new Set(p.timeline.filter((t) => ids.includes(t.teamId)).map((t) => t.year)).size }))
    .filter((r) => r.seasons).sort((a, b) => b.seasons - a.seasons || b.p.stats.matches - a.p.stats.matches).slice(0, 12);
  return bars(rows.map((r) => ({ label: playerLink(data, r.p.id), value: r.seasons, text: String(r.seasons), team: id })));
}
