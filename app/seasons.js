import { loadData, shell, imgOrFallback, acqLabel, fmtCap } from './js/common.js';

(async () => {
  const data = await loadData();
  let year = data.seasons[data.seasons.length - 1].year;
  const root = document.body;
  function render() {
    const season = data.seasons.find(s => s.year === year) || data.seasons[data.seasons.length - 1];
    root.innerHTML = `${shell('Seasons')}<main class="container"><section class="hero"><h1>Season Lens</h1><p>Select IPL year, inspect cap holders, open teams and player cards with acquisition mode.</p></section>
      <div class="controls"><select id="year">${data.seasons.map(s=>`<option value="${s.year}" ${s.year===season.year?'selected':''}>${s.edition} (${s.year})</option>`).join('')}</select></div>
      <section class="grid grid-2" style="margin-top:.8rem;">
        <article class="panel"><div class="panel-header">Awards</div><div class="panel-body list"><div class="item"><b>Orange Cap</b><div>${fmtCap(season.awards.orangeCap,'orange')}</div></div><div class="item"><b>Purple Cap</b><div>${fmtCap(season.awards.purpleCap,'purple')}</div></div></div></article>
        <article class="panel"><div class="panel-header">Teams (${season.teams.length})</div><div class="panel-body list">${season.teams.map(t=>`<div class="team-card"><div class="team-head">${imgOrFallback(t.logoUrl,'logo')}<div><b>${t.teamName}</b><div class="muted">${t.players.length} players</div></div></div><details><summary class="muted">Open squad</summary><div class="list">${t.players.slice(0,30).map(p=>`<a class="item" href="./player.html?id=${encodeURIComponent(p.playerId)}"><b>${p.playerName}</b><div class="muted">${acqLabel[p.acquisition]||p.acquisition}${p.priceLabel?` • ${p.priceLabel}`:''}</div></a>`).join('')}</div></details></div>`).join('')}</div></article>
      </section></main>`;
    document.getElementById('year').onchange = (e) => { year = Number(e.target.value); render(); };
  }
  render();
})();
