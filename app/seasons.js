import { page, param, setTitle, playerLink, teamLink, yearStrip, revealSelectedYear, squadList } from './js/common.js';
import { esc, number } from './js/format.js';
import { colours, shortName } from './js/teams.js';

const FILTERS = [['', 'Everyone'], ['auction', 'Auction buys'], ['retained', 'Retained'], ['trade', 'Trades'], ['replacement', 'Replacements'], ['right-to-match', 'Right to match']];

page('Seasons', (main, data) => {
  const season = data.seasonByYear.get(Number(param('year'))) ?? data.lastPlayed;
  setTitle(`IPL ${season.year}`);
  const name = (id) => data.teamById.get(id).name;
  const { orangeCap, purpleCap } = season.awards;
  const everyone = season.teams.flatMap((t) => t.players);
  const available = FILTERS.filter(([kind]) => !kind || everyone.some((x) => matches(x, kind)));

  main.innerHTML = `
    <div class="wrap">${yearStrip(data.seasons, season.year, (y) => `./seasons.html?year=${y}`, (s) => s.champion)}</div>
    <section class="banner" style="${season.champion ? colours(season.champion) : '--team:#111;--on-team:#fff'}"><div class="wrap">
      <h1>${season.year}</h1>
      <div><p class="lead">${season.champion ? `${esc(name(season.champion))} won the title` : 'Squads named so far'}</p>
      <p>${season.champion ? `Beat ${esc(name(season.runnerUp))} in the final` : 'No matches have been played yet, so squads can still change.'}</p></div>
    </div></section>
    ${orangeCap || purpleCap ? `<section class="wrap caps">
      ${orangeCap ? `<p><span class="cap orange"></span>Orange Cap <strong>${playerLink(data, orangeCap.playerId, orangeCap.playerName)}</strong> ${number(orangeCap.value)} runs</p>` : ''}
      ${purpleCap ? `<p><span class="cap purple"></span>Purple Cap <strong>${playerLink(data, purpleCap.playerId, purpleCap.playerName)}</strong> ${number(purpleCap.value)} wickets</p>` : ''}
    </section>` : ''}
    <section class="wrap">
      <div class="tools"><h2>Squads</h2>
        <nav class="jump" aria-label="Jump to a team">${season.teams.map((t) => `<a href="#${t.teamId}" title="${esc(t.teamName)}">${shortName(t.teamId)}</a>`).join('')}</nav>
        <label for="kind">Show</label><select id="kind">${available.map(([kind, label]) => `<option value="${kind}">${label}</option>`).join('')}</select>
      </div>
      <div class="squads" id="squads"></div>
    </section>`;

  const select = main.querySelector('#kind');
  const draw = () => {
    main.querySelector('#squads').innerHTML = season.teams.map((t) => {
      const squad = t.players.filter((x) => !select.value || matches(x, select.value));
      return `<article id="${t.teamId}" style="${colours(t.teamId)}"><h3>${teamLink(data, t.teamId, season.year)}<span>${squad.length}</span></h3>
        ${squad.length ? squadList(data, squad) : '<p class="none">None this season</p>'}</article>`;
    }).join('');
  };
  select.addEventListener('change', draw);
  draw();
  revealSelectedYear(main);
});

/** Players with no published source are only assumed to be auction buys, so leave them out of that filter. */
function matches(entry, kind) {
  return entry.acquisition === kind && (kind !== 'auction' || String(entry.source).startsWith('http'));
}
