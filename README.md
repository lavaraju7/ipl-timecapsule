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

## Player photos

Players are matched to Wikidata by their ESPNcricinfo ID (from Cricsheet's people register), which gives their full name, Wikipedia page and a freely licensed photo. Players who never played a match have no ID, so they are looked up by name, and only pages about a cricketer are accepted. Anyone without a free photo gets a team shirt on their profile. Answers are stored in `data/raw/wiki_media_cache.json`, so a build only asks about new players. Delete the `playerPages` entry there to look everyone up again (about two minutes).

## Tests

```bash
python scripts/test_build_ipl_dataset.py
node --test scripts/test_format.mjs
```

## Notes on consistency

- Match stats come from Cricsheet (authoritative match data)
- Player movement is from personnel pages where available, otherwise inferred from roster continuity
- Some seasons/pages may not expose complete acquisition metadata for every player
- Ongoing seasons may not yet have final Orange/Purple cap values
