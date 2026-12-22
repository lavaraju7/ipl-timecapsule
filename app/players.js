import { loadData, shell, imgOrFallback } from './js/common.js';

(async () => {
  const data = await loadData();
  let q = '';
  const root = document.body;
  function render() {
    const filtered = data.players
      .filter(p => !q || p.name.toLowerCase().includes(q.toLowerCase()))
      .sort((a,b)=>(b.stats.runs+b.stats.wickets*25)-(a.stats.runs+a.stats.wickets*25))
      .slice(0, 240);

    root.innerHTML = `${shell('Players')}<main class="container"><section class="hero"><h1>Player Lens</h1><p>Search directly and open full profile timeline with records, cap wins, and stat bars.</p></section>
      <div class="controls"><input id="q" placeholder="Search player name" value="${q.replace(/"/g,'&quot;')}"/></div>
      <section class="panel" style="margin-top:.8rem;"><div class="panel-header">Players (${filtered.length})</div><div class="panel-body list">${filtered.map(p=>`<a class="player-card" href="./player.html?id=${encodeURIComponent(p.id)}"><div class="player-head">${imgOrFallback(p.imageUrl,'avatar')}<div><b>${p.name}</b><div class="muted">${p.stats.matches} matches • ${p.stats.runs} runs • ${p.stats.wickets} wickets</div>${p.caps.orange?`<span class="tag orange">Orange Cap x${p.caps.orange}</span>`:''} ${p.caps.purple?`<span class="tag purple">Purple Cap x${p.caps.purple}</span>`:''}</div></div></a>`).join('')}</div></section>
    </main>`;
    document.getElementById('q').oninput = (e)=>{ q=e.target.value; render(); };
  }
  render();
})();
