import { page, param, setTitle, teamLink, mainTeam } from './js/common.js';
import { esc, movement, number, price, yearRanges } from './js/format.js';
import { colours, shortName } from './js/teams.js';

page('Players', (main, data) => {
  const player = data.playerById.get(param('id'));
  if (!player) {
    main.innerHTML = '<section class="wrap opening"><h1>Player not found</h1><p><a href="./players.html">Search all players</a></p></section>';
    return;
  }
  setTitle(player.fullName);
  const { stats: s, timeline } = player;
  const caps = data.seasons.flatMap(({ year, awards }) => [['orangeCap', 'Orange Cap', 'orange'], ['purpleCap', 'Purple Cap', 'purple']]
    .filter(([key]) => awards[key]?.playerId === player.id).map(([, label, colour]) => ({ year, label, colour })));

  main.innerHTML = `
    <section class="banner person" style="${colours(mainTeam(player))}"><div class="wrap">
      ${player.imageUrl ? `<img src="${esc(player.imageUrl)}" alt="${esc(player.fullName)}" width="190" height="230">` : ''}
      <div><h1>${esc(player.fullName)}</h1>
        <p class="lead">${s.matches ? `${number(s.matches)} ${s.matches === 1 ? 'match' : 'matches'}` : 'Yet to play an IPL match'}</p>
        <p>${esc(yearRanges(timeline.map((t) => t.year)))}</p>
        ${caps.length ? `<p class="won-caps">${caps.map((c) => `<span><span class="cap ${c.colour}"></span>${c.label} ${c.year}</span>`).join('')}</p>` : ''}
        ${player.wikiUrl ? `<p><a href="${esc(player.wikiUrl)}">Wikipedia</a></p>` : ''}</div>
    </div></section>
    ${s.matches ? `<section class="wrap figures">
      ${group('Batting', [['Runs', number(s.runs)], ['Average', number(s.battingAverage)], ['Strike rate', number(s.strikeRate)], ['Fours', number(s.fours)], ['Sixes', number(s.sixes)]], s.innings)}
      ${group('Bowling', [['Wickets', number(s.wickets)], ['Economy', number(s.economy)], ['Balls per wicket', number(s.bowlingStrikeRate)], ['Runs conceded', number(s.bowlingRuns)]], s.bowlingBalls)}
      ${group('Fielding', [['Catches', number(s.catches)], ['Run-outs', number(s.runOuts)], ['Stumpings', number(s.stumpings)]], s.catches || s.runOuts || s.stumpings)}
    </section>` : ''}
    <section class="wrap"><h2>Season by season</h2>${careerStrip(data, timeline)}
      <table class="career"><thead><tr><th>Season</th><th>Team</th><th>How they joined</th><th class="n">Price</th></tr></thead><tbody>${
        [...timeline].reverse().map((t) => `<tr><td><a href="./seasons.html?year=${t.year}">${t.year}</a></td><td>${teamLink(data, t.teamId, t.year)}</td>
          <td>${movement(t.movement, t.source)}</td><td class="n">${esc(price(t)) || '–'}</td></tr>`).join('')}</tbody></table></section>`;
});

function group(title, figures, hasPlayed) {
  if (!hasPlayed) return '';
  const [[mainLabel, mainValue], ...rest] = figures;
  return `<div><h2>${title}</h2><p class="big"><b>${mainValue}</b> ${mainLabel.toLowerCase()}</p>
    <dl>${rest.map(([label, value]) => `<div><dt>${label}</dt><dd>${value}</dd></div>`).join('')}</dl></div>`;
}

/** One block per IPL season, in the colours of the team, blank for seasons away. */
function careerStrip(data, timeline) {
  return `<ol class="strip" aria-hidden="true">${data.seasons.map(({ year }) => {
    const teams = timeline.filter((t) => t.year === year);
    return `<li>${teams.length ? teams.map((t) => `<span style="${colours(t.teamId)}">${shortName(t.teamId)}</span>`).join('') : '<span class="away"></span>'}<small>’${String(year).slice(2)}</small></li>`;
  }).join('')}</ol>`;
}
