import { page, param, setTitle, playerLink, chip } from './js/common.js';
import { esc, number } from './js/format.js';
import { clubIds, currentId } from './js/teams.js';

const PAGE_SIZE = 50;
const COLUMNS = [['matches', 'Matches'], ['runs', 'Runs'], ['strikeRate', 'Strike rate', 'wide'], ['wickets', 'Wickets'], ['economy', 'Economy', 'wide']];
const LOWER_IS_BETTER = new Set(['economy']);
// Rates from a handful of balls would top every list.
const ENOUGH = { strikeRate: (s) => s.balls >= 250, economy: (s) => s.bowlingBalls >= 250 };

page('Players', (main, data) => {
  setTitle('Players');
  const clubs = data.teams.filter((t) => currentId(t.id) === t.id).sort((a, b) => a.name.localeCompare(b.name));
  const state = { q: param('q'), team: param('team'), sort: COLUMNS.some(([k]) => k === param('sort')) ? param('sort') : 'matches', shown: PAGE_SIZE };

  main.innerHTML = `<section class="wrap opening"><h1>Players</h1>
      <form class="filters" role="search">
        <label for="q">Name</label><input id="q" type="search" autocomplete="off" placeholder="Kohli, Bumrah, Warne…">
        <label for="team">Team</label><select id="team"><option value="">Any team</option>${clubs.map((t) => `<option value="${t.id}">${esc(t.name)}</option>`).join('')}</select>
      </form><p id="count" role="status"></p></section>
    <section class="wrap"><table class="players"><thead><tr><th>Player</th>${COLUMNS.map(([key, label, cls = '']) => `<th class="n ${cls}"><button type="button" data-sort="${key}">${label}</button></th>`).join('')}</tr></thead><tbody></tbody></table>
      <p><button class="button" id="more" type="button">Show more players</button></p></section>`;

  const $ = (selector) => main.querySelector(selector);
  $('#q').value = state.q;
  $('#team').value = state.team;

  const draw = () => {
    const found = search(data.players, state);
    $('tbody').innerHTML = found.slice(0, state.shown).map((p) => `<tr><td>${playerLink(data, p.id)} <span class="chips">${[...new Set(p.timeline.map((t) => t.teamId))].map(chip).join('')}</span></td>
      ${COLUMNS.map(([key, , cls = '']) => `<td class="n ${cls}">${number(p.stats[key])}</td>`).join('')}</tr>`).join('');
    $('#count').textContent = found.length ? `${number(found.length)} ${found.length === 1 ? 'player' : 'players'}${ENOUGH[state.sort] ? ' with at least 250 balls' : ''}` : 'No players match. Try a surname, or choose “Any team”.';
    $('table').hidden = !found.length;
    $('#more').hidden = found.length <= state.shown;
    for (const button of main.querySelectorAll('[data-sort]')) {
      const isSorted = button.dataset.sort === state.sort;
      button.closest('th').setAttribute('aria-sort', isSorted ? (LOWER_IS_BETTER.has(state.sort) ? 'ascending' : 'descending') : 'none');
    }
  };
  const change = (next) => {
    Object.assign(state, { shown: PAGE_SIZE }, next);
    const query = new URLSearchParams(Object.entries({ q: state.q, team: state.team, sort: state.sort }).filter(([, v]) => v));
    history.replaceState(null, '', `?${query}`);
    draw();
  };
  $('form').addEventListener('submit', (e) => e.preventDefault());
  $('#q').addEventListener('input', (e) => change({ q: e.target.value }));
  $('#team').addEventListener('change', (e) => change({ team: e.target.value }));
  $('thead').addEventListener('click', (e) => { const key = e.target.dataset.sort; if (key) change({ sort: key }); });
  $('#more').addEventListener('click', () => change({ shown: state.shown + PAGE_SIZE }));
  draw();
}, { hasOwnSearch: true });

function search(players, { q, team, sort }) {
  const words = plain(q).split(/\s+/).filter(Boolean);
  const ids = team ? clubIds(team) : null;
  const direction = LOWER_IS_BETTER.has(sort) ? 1 : -1;
  return players.filter((p) => {
    const text = plain(`${p.fullName} ${p.name}`);
    return words.every((w) => text.includes(w)) && (!ids || p.timeline.some((t) => ids.includes(t.teamId))) && (!ENOUGH[sort] || ENOUGH[sort](p.stats));
  }).sort((a, b) => direction * ((a.stats[sort] ?? 0) - (b.stats[sort] ?? 0)) || b.stats.matches - a.stats.matches || a.fullName.localeCompare(b.fullName));
}

const plain = (text) => text.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
