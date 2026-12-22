import { loadData, shell, imgOrFallback, fmtCap, linkPlayer } from './js/common.js';

(async () => {
  const data = await loadData();
  const latest = data.seasons[data.seasons.length - 1];
  const topRun = data.leaderboards.mostRuns.slice(0, 8);
  const topWkt = data.leaderboards.mostWickets.slice(0, 8);

  document.body.innerHTML = `${shell('Home')}<main class="container">
    <section class="hero"><h1>IPL Explorer, now split by journey.</h1><p>Choose your lens: season story, franchise evolution, or player career arc. Data includes movement type, prices, Orange Cap and Purple Cap holders, team logos, and player images where available.</p></section>
    <section class="grid grid-3">
      <article class="panel"><div class="panel-header">Latest Edition: ${latest.edition}</div><div class="panel-body list">
        <div class="item"><b>Orange Cap</b><div>${fmtCap(latest.awards.orangeCap, 'orange')}</div></div>
        <div class="item"><b>Purple Cap</b><div>${fmtCap(latest.awards.purpleCap, 'purple')}</div></div>
        <a class="item" href="./seasons.html"><b>Open Season Lens</b><div class="muted">Timeline -> Team -> Players</div></a>
      </div></article>
      <article class="panel"><div class="panel-header">Top Run Scorers</div><div class="panel-body list">${topRun.map((r,i)=>`<div class="item">${i+1}. ${linkPlayer(r.playerId,r.name)}<div class="muted">${r.value} runs</div></div>`).join('')}</div></article>
      <article class="panel"><div class="panel-header">Top Wicket Takers</div><div class="panel-body list">${topWkt.map((r,i)=>`<div class="item">${i+1}. ${linkPlayer(r.playerId,r.name)}<div class="muted">${r.value} wickets</div></div>`).join('')}</div></article>
    </section>
    <section class="grid grid-3" style="margin-top:.9rem;">
      <a class="panel" href="./seasons.html"><div class="panel-header">Season Lens</div><div class="panel-body">Jump edition by edition, with Orange/Purple cap and team rosters.</div></a>
      <a class="panel" href="./teams.html"><div class="panel-header">Franchise Lens</div><div class="panel-body">Team cards, logos, yearly timeline, player movement and prices.</div></a>
      <a class="panel" href="./players.html"><div class="panel-header">Player Lens</div><div class="panel-body">Search players, open profile page, and inspect career timeline + stats bars.</div></a>
    </section>
  </main>`;
})();
