# IPL Timecapsule

A multi-page IPL explorer with richer visuals and timeline journeys.

Live site: https://lavaraju7.github.io/ipl-timecapsule/ (deployed from `app/` on every push to `main`)

## Pages

- `index.html` - overview dashboard
- `seasons.html` - Season Lens (edition -> teams -> players)
- `teams.html` - Franchise Lens (team timeline)
- `players.html` - Player Lens (search cards)
- `player.html?id=<playerId>` - detailed player profile

## Data model and storage strategy

This project is static-first (best for IPL data that changes mainly during auction and season windows):

- Generated dataset: `data/generated/ipl-data.json`
- App runtime dataset: `app/data/ipl-data.json`
- Raw downloads/cache: `data/raw/`
- Generator script: `scripts/build_ipl_dataset.py`

## Data sources

- Cricsheet IPL JSON archive (match stats and participation)
- Wikipedia personnel-change pages (auction/trade/retained/replacement movements)
- Wikipedia season pages (most runs/most wickets used for Orange/Purple cap holders)
- Wikipedia summary API (team logos and player images where available)

## Setup

```bash
cd ipl-timecapsule
python -m pip install -r requirements.txt
python scripts/build_ipl_dataset.py
python -m http.server 4173 --directory app
```

Open [http://localhost:4173](http://localhost:4173)

## Refreshing the data

- The Cricsheet archive is cached: delete `data/raw/ipl_json.zip` first, or the build reuses old matches.
- The build stops at the current calendar year. Set `IPL_END_SEASON` (e.g. `2027`) to include squads for a season that has been auctioned but not played.

## Image enrichment tuning

Player image discovery can be expensive. By default each run attempts a limited number of new player lookups and caches results.

- Default: `IPL_MEDIA_LOOKUPS=120`
- To enrich more player images in one run:

```bash
set IPL_MEDIA_LOOKUPS=400
python scripts/build_ipl_dataset.py
```

Re-running the script improves coverage over time due to cache reuse.

## Notes on consistency

- Match stats come from Cricsheet (authoritative match data)
- Player movement is from personnel pages where available, otherwise inferred from roster continuity
- Some seasons/pages may not expose complete acquisition metadata for every player
- Ongoing seasons may not yet have final Orange/Purple cap values
