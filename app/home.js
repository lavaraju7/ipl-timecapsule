import { page, playerLink, teamLink, bars, mainTeam } from './js/common.js';
import { esc, number, price, rupeesInLakh } from './js/format.js';
import { colours, currentId, shortName } from './js/teams.js';

const BOUGHT = new Set(['auction', 'right-to-match']);

page('Home', (main, data) => {
  const played = data.seasons.filter((s) => s.champion);
  const last = data.lastPlayed;
  const next = data.seasons.find((s) => s.year > last.year);
  const { orangeCap, purpleCap } = last.awards;

  main.innerHTML = `
    <section class="wrap opening">
      <h1>Every IPL champion, squad and signing since ${data.seasons[0].year}</h1>
      <p>Pick a season to see who won it, who played, and what each team paid.</p>
    </section>
    <ol class="wall" aria-label="Champions by season">${played.map((s) => `
      <li><a href="./seasons.html?year=${s.year}" style="${colours(s.champion)}">
        <b>${s.year}</b><strong>${esc(data.teamById.get(s.champion).name)}</strong>
        <small>beat ${shortName(s.runnerUp)}</small></a></li>`).join('')}</ol>

    <section class="wrap latest">
      <h2>${esc(data.teamById.get(last.champion).name)} are the reigning champions</h2>
      <p>They beat ${teamLink(data, last.runnerUp, last.year)} in the ${last.year} final.
        ${orangeCap ? `${playerLink(data, orangeCap.playerId, orangeCap.playerName)} was the top scorer with ${number(orangeCap.value)} runs` : ''}${orangeCap && purpleCap ? ', and ' : ''}${purpleCap ? `${playerLink(data, purpleCap.playerId, purpleCap.playerName)} took the most wickets, ${number(purpleCap.value)}` : ''}.</p>
      <p><a class="button" href="./seasons.html?year=${last.year}">${last.year} season</a>
        ${next ? `<a class="button quiet" href="./seasons.html?year=${next.year}">${next.year} squads so far</a>` : ''}</p>
    </section>

    <section class="wrap pair">
      <div><h2>Most runs</h2>${leaders(data, 'mostRuns')}<p><a href="./players.html?sort=runs">All run scorers</a></p></div>
      <div><h2>Most wickets</h2>${leaders(data, 'mostWickets')}<p><a href="./players.html?sort=wickets">All wicket takers</a></p></div>
    </section>

    <section class="wrap pair">
      <div><h2>Titles by team</h2>${titles(data, played)}</div>
      <div><h2>Highest auction prices</h2>${costliest(data)}</div>
    </section>`;
});

function leaders(data, board) {
  return bars(data.leaderboards[board].slice(0, 10).map((r) => ({
    label: playerLink(data, r.playerId, r.name), value: r.value, text: number(r.value), team: mainTeam(data.playerById.get(r.playerId)),
  })));
}

function titles(data, played) {
  const wins = new Map();
  for (const s of played) wins.set(currentId(s.champion), [...(wins.get(currentId(s.champion)) ?? []), s.year]);
  return `<table class="titles"><thead><tr><th>Team</th><th>Won in</th><th class="n">Titles</th></tr></thead><tbody>${
    [...wins].sort((a, b) => b[1].length - a[1].length).map(([id, years]) => `<tr><td>${teamLink(data, id)}</td>
      <td>${years.map((y) => `<a class="won" style="${colours(id)}" href="./seasons.html?year=${y}">${y}</a>`).join(' ')}</td>
      <td class="n">${years.length}</td></tr>`).join('')}</tbody></table>`;
}

function costliest(data) {
  const buys = data.seasons.flatMap((s) => s.teams.flatMap((t) => t.players
    .filter((x) => BOUGHT.has(x.acquisition) && rupeesInLakh(x) != null)
    .map((x) => ({ ...x, year: s.year, teamId: t.teamId }))));
  return bars(buys.sort((a, b) => b.priceInLakh - a.priceInLakh).slice(0, 10).map((x) => ({
    label: `${playerLink(data, x.playerId, x.playerName)} <small>${shortName(x.teamId)}, ${x.year}</small>`,
    value: x.priceInLakh, text: price(x), team: x.teamId,
  })));
}
