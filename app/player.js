import { loadData, shell, imgOrFallback, statBars, acqLabel } from './js/common.js';

(async () => {
  const data = await loadData();
  const id = new URLSearchParams(window.location.search).get('id');
  const p = data.players.find(x=>x.id===id) || data.players[0];

  document.body.innerHTML = `${shell('Players')}<main class="container">
    <section class="hero">
      <div class="player-head">${imgOrFallback(p.imageUrl,'avatar big')}<div><h1 style="margin:.2rem 0;">${p.name}</h1>
      <div class="muted">${p.stats.matches} matches • ${p.stats.runs} runs • ${p.stats.wickets} wickets</div>
      <div>${p.caps.orange?`<span class="tag orange">Orange Cap x${p.caps.orange}</span>`:''} ${p.caps.purple?`<span class="tag purple">Purple Cap x${p.caps.purple}</span>`:''}</div>
      ${p.wikiUrl?`<div class="actions"><a href="${p.wikiUrl}" target="_blank">Wikipedia profile</a></div>`:''}
      </div></div>
    </section>
    <section class="grid grid-2">
      <article class="panel"><div class="panel-header">Career Stats</div><div class="panel-body">
        <div class="stat-grid">
          <div class="stat"><span>Matches</span><b>${p.stats.matches}</b></div><div class="stat"><span>Runs</span><b>${p.stats.runs}</b></div>
          <div class="stat"><span>Bat Avg</span><b>${p.stats.battingAverage ?? '-'}</b></div><div class="stat"><span>SR</span><b>${p.stats.strikeRate ?? '-'}</b></div>
          <div class="stat"><span>Wickets</span><b>${p.stats.wickets}</b></div><div class="stat"><span>Economy</span><b>${p.stats.economy ?? '-'}</b></div>
          <div class="stat"><span>Bowling SR</span><b>${p.stats.bowlingStrikeRate ?? '-'}</b></div><div class="stat"><span>Catches</span><b>${p.stats.catches}</b></div>
        </div>
        <div style="margin-top:.7rem;">${statBars(p)}</div>
      </div></article>
      <article class="panel"><div class="panel-header">Timeline</div><div class="panel-body timeline">${p.timeline.map(t=>`<div class="tnode"><b>${t.year} • ${t.teamName}</b><div class="muted">${acqLabel[t.movement] || t.movement}${t.priceLabel?` • ${t.priceLabel}`:''}</div></div>`).join('')}</div></article>
    </section>
    <section class="panel" style="margin-top:.9rem;"><div class="panel-header">Achievements</div><div class="panel-body list">${(p.achievements?.length?p.achievements:[{title:'No major records tagged yet',value:''}]).map(a=>`<div class="item"><b>${a.title}</b><div class="muted">${a.value ?? ''}</div></div>`).join('')}</div></section>
  </main>`;
})();
