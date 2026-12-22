import { loadData, shell, imgOrFallback, acqLabel } from './js/common.js';

(async () => {
  const data = await loadData();
  let teamId = data.teams[0]?.id;
  let year = null;
  const root = document.body;

  function render() {
    const team = data.teams.find(t=>t.id===teamId) || data.teams[0];
    const years = team.timeline.map(t=>t.year);
    if (!year || !years.includes(year)) year = years[years.length-1];
    const slot = team.timeline.find(t=>t.year===year) || team.timeline[team.timeline.length-1];

    root.innerHTML = `${shell('Teams')}<main class="container"><section class="hero"><h1>Franchise Lens</h1><p>Pick a franchise, navigate season timeline, and jump into player profiles.</p></section>
      <div class="controls"><select id="team">${data.teams.sort((a,b)=>a.name.localeCompare(b.name)).map(t=>`<option value="${t.id}" ${t.id===team.id?'selected':''}>${t.name}</option>`).join('')}</select>
      <select id="year">${years.map(y=>`<option value="${y}" ${y===year?'selected':''}>${y}</option>`).join('')}</select></div>
      <section class="grid grid-2" style="margin-top:.8rem;">
      <article class="panel"><div class="panel-header">${imgOrFallback(team.logoUrl,'logo')} ${team.name} Timeline</div><div class="panel-body timeline">${team.timeline.slice().reverse().map(y=>`<div class="tnode"><b>${y.year}</b><div class="muted">${y.players.length} player entries</div></div>`).join('')}</div></article>
      <article class="panel"><div class="panel-header">${team.name} ${year} Squad</div><div class="panel-body list">${slot.players.map(p=>`<a class="player-card" href="./player.html?id=${encodeURIComponent(p.playerId)}"><div class="player-head">${imgOrFallback(p.playerImage,'avatar')}<div><b>${p.playerName}</b><div class="muted">${acqLabel[p.acquisition]||p.acquisition}${p.priceLabel?` • ${p.priceLabel}`:''}</div></div></div></a>`).join('')}</div></article>
      </section></main>`;

    document.getElementById('team').onchange = (e)=>{ teamId=e.target.value; year=null; render(); };
    document.getElementById('year').onchange = (e)=>{ year=Number(e.target.value); render(); };
  }
  render();
})();
