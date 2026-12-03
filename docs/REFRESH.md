# Data refresh — schedule and procedure

## Schedule

**Monthly check, first week of each month.** The check is a human
review driven by `src/refresh_data.py`; nothing here runs on a cron
job or auto-publishes. Each monthly run:

1. Run `python src/refresh_data.py` from the repo root (use the repo
   `.venv`). It prints the vintages currently in `data/`, probes
   whether the source pages answer, and re-runs the full pipeline
   (`build_data` → `forecast` → `validate_data`).
2. Read the source pages it lists and confirm, for each one, whether a
   **new edition** exists — a new edition means a new report year or
   version, not just a page that loads. Record the outcome in
   `data/SOURCES.md` (vintage log), even when the answer is "no new
   edition".
3. If a new edition exists, transcribe its figures by hand into
   `data/raw/` (never by scraping numbers into a CSV directly),
   update `data/SOURCES.md` with the exact source, URL and access
   date, re-run the pipeline, update the README headline numbers to
   match the new outputs exactly, and re-run `src/validate_data.py`
   until it passes.

## Sources and their publication rhythm

| Source | New edition | What to look for |
|---|---|---|
| worldsteel Short Range Outlook | April + October each year | World/China/ASEAN-5 demand forecasts (external anchor) |
| World Steel in Figures | June each year | China/Indonesia apparent steel use (revises earlier years — record the revision) |
| NBS China | January (full-year release) | Real estate investment, GDP growth |
| CAAM / OICA | January (full-year release) | China vehicle production |
| BPS Statistics Indonesia | February (full-year release) | Indonesia GDP growth |
| Gaikindo | January (full-year release) | Indonesia vehicle PRODUCTION (not wholesales — do not mix them) |
| IISIA / SEAISI | Irregular (webinars, events) | Indonesia apparent steel consumption |

## Rules (non-negotiable)

- **Real data only.** No invented numbers, no guessed prices. If two
  secondary reports conflict (e.g. Indonesia 2025 demand: 19.3 vs
  20.4 Mt), add neither — record the conflict in `data/SOURCES.md`
  and wait for the primary series.
- **Estimates are labelled estimates.** A 2025 figure that is a
  worldsteel estimate stays labelled as one; do not present it as
  reported.
- **Do not invent a current-year full-year figure.** While a year is
  still in progress, only use published forecasts or partial-year
  figures, clearly labelled as such.
- **Vintage revisions are disclosed.** worldsteel revises earlier
  years between editions (e.g. China 2021: 952.0 Mt in SRO Apr 2022
  vs 954.4 Mt in WSIF 2026). One consistent vintage per year, and the
  revision noted in `data/SOURCES.md`.
- **Sector splits are allocations, not reported demand.** China uses
  the worldsteel global end-use split; Indonesia uses the IISIA 78%
  construction share. Say so wherever the split appears.
- **Labelling rule.** Never describe the project as a career-showcase
  item in repo names, READMEs or docs — lead with the case itself.
- **No large raw datasets or binaries** in the repo. Transcribed
  tables only.

## Last refresh

3 December 2026 — SRO October 2026 anchor (China 780.1 / 772.3 Mt);
macro drivers extended to 2025 (China GDP 5.0%, real estate −17.2%,
vehicles 34.53m; Indonesia GDP 5.11%); iron ore imports 2025
(1,258.7 Mt). Indonesia 2025 realised demand NOT added (conflicting
secondary reports). See the vintage log at the top of
`data/SOURCES.md`.
