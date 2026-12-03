# Data sources

Accessed 3 December 2026 (refresh of the 2 December 2026 vintage).
All figures are published values; derivations are documented in
`src/build_data.py` and in the notes below.

## Vintage log — what changed in this refresh (3 December 2026)

- **worldsteel Short Range Outlook, October 2026 (replaces April 2026
  as the external anchor):** world demand essentially flat in 2026 at
  1,722.2 Mt, +1.7% in 2027 to 1,751.9 Mt (April: 1,724.1 Mt and
  1,762.0 Mt). China: -2.0% in 2026 (780.1 Mt) and -1.0% in 2027
  (772.3 Mt), revised down from -1.5% and flat (784.1 / 796.0 Mt).
  ASEAN-5: 86.4 Mt in 2026 (+5.2%) and 89.2 Mt in 2027 (+3.2%),
  from 82.1 Mt in 2025. The `sro_anchor` scenario in
  `outputs/total_forecasts.csv` now uses the October figures; the
  model forecasts themselves are unchanged (the demand series did not
  move).
- **Macro drivers extended to 2025 (all published in Jan–Feb 2026):**
  China GDP growth 5.0% (NBS/World Bank); China real estate
  investment -17.2% to CNY 8,278.8bn (NBS); China vehicle production
  34.53 million, a record (CAAM); Indonesia GDP growth 5.11% (BPS).
  Driver correlations recomputed with the extra year: GDP -0.37 and
  vehicle production -0.79 (n=7, was -0.41 / -0.74 on n=6); real
  estate investment now reportable at +0.18 (n=5, was too few years).
- **Iron ore imports extended to 2025:** 1,258.7 Mt (GACC), a record
  high, +1.8% YoY. Supplier shares for 2025 are not yet published in
  the sources checked, so only the total is added. Coking coal imports
  for 2025 were not verified (total coal imports fell 9.6% to
  490.3 Mt, but that is all coal, not coking coal) — not added.
- **Indonesia 2025 realised demand NOT added.** Secondary reports
  conflict: the Coordinating Ministry for Economic Affairs reports
  steel consumption of 19.3 Mt in 2025 (from 18.6 Mt in 2024), while
  SMM puts apparent steel consumption at 20.4 Mt in 2025. Neither is
  the IISIA/SEAISI series this repo uses, and they disagree by 1.1 Mt,
  so no 2025 point enters `steel_demand.csv`. For the record, the
  ministry's 19.3 Mt is within 1.5% of the SEAISI 2025 forecast
  (19.6 Mt) the repo already uses for validation. Indonesia 2025
  vehicle PRODUCTION was also not verified (Gaikindo wholesales were
  0.804m, which is sales, not production), so that cell is blank.
- **Editions checked and not available (3 December 2026):** World
  Steel in Figures 2027 (expected June 2027) and the worldsteel SRO
  April 2027 (expected April 2027) do not exist yet. No 2026
  full-year demand figure is used — 2026 is not over, so no 2026
  annual actual is invented; the SRO October 2026 forecasts are the
  latest published word on 2026–2027.

## Steel demand

| File | Source | Notes |
|---|---|---|
| `steel_demand.csv` (China 2018-2020) | worldsteel Short Range Outlook, April 2021 and April 2022, as reproduced in the Nippon Steel factbook — https://www.nipponsteel.com/en/factbook/13-03.html and https://Www.nipponsteel.com/en/factbook/2022/13-03.html | Apparent consumption of finished steel products. 2018: 836.1 Mt (SRO Apr 2021 vintage); 2019: 911.9 Mt; 2020: 1006.3 Mt (SRO Apr 2022 vintage). worldsteel revises earlier years between editions — see Limitations in the README. |
| `steel_demand.csv` (China 2021-2025) | World Steel Association, *World Steel in Figures 2026* (worldsteel.org) | Apparent steel use, finished steel products: 2021: 954.4; 2022: 926.7; 2023: 905.1; 2024: 856.6; 2025: 796.0 Mt. 2025 is a worldsteel estimate. Cross-checked against the WSIF 2026 reproduction at https://www.globalbrandsdrive.com/global-steel-industry/ (read 2 Dec 2026). Note the 2021 revision: SRO April 2022 had reported 952.0 Mt. |
| `steel_demand.csv` (Indonesia 2021-2024) | Indonesian Iron and Steel Association (IISIA) via SEAISI reporting; SEAISI demand-forecast webinar (worldsteel SRO-based table) | Apparent steel consumption: 2021: 15.46 Mt; 2022: 16.6 Mt (derived from the reported +7.3% growth: 15.46 × 1.073 = 16.59); 2023: 17.4 Mt (+5.0%); 2024: 18.3 Mt (+5.3%). SEAISI event reported via https://www.seaisi.org/details/25312?type=news-rooms and https://www.steelorbis.com/steel-news/latest-news/seaisi-webinar-cautiousoptimism-for-asean-steel-demand-for-2023-2024-despite-weak-h1-1303399.htm |
| Indonesia 2025 forecast (validation only) | SEAISI demand forecast event, August 2024, reported by Kallanish via https://www.seaisi.org/details/25312?type=news-rooms | 19.6 Mt (+5.5% on 2024). A forecast, not realised demand — it is not in `steel_demand.csv`; it is used only to validate the scenario model. |

## Sector shares

| File | Source | Notes |
|---|---|---|
| `sector_shares.csv` (China) | World Steel Association — global end-use split of apparent steel use, 2025: building & infrastructure 52%, mechanical equipment 16%, automotive 12%, metal products 10%, other transport 5%, electrical equipment 3%, domestic appliances 2% | Applied as a labelled scenario to China's total: Construction & infrastructure 52%, Manufacturing 31% (16+10+3+2), Automotive 12%, Other transport 5%. No annual China-specific sector split is published; this is an allocation, not reported sectoral demand. |
| `sector_shares.csv` (Indonesia) | IISIA: construction accounts for 78% of Indonesia's steel consumption (reported via https://theomnibuzz.com/a-brief-introduction-to-the-indonesian-steel-industry) | Remaining 22% allocated by worldsteel global non-construction proportions: Manufacturing 14.2%, Automotive 5.5%, Other transport 2.3%. See `src/build_data.py`. |

## Macro drivers

| File | Source | Notes |
|---|---|---|
| `macro_drivers.csv` (China GDP growth) | World Bank, GDP growth (annual %) | 2018: 6.8; 2019: 6.0; 2020: 2.2; 2021: 8.6; 2022: 3.0; 2023: 5.2; 2024: 5.0; 2025: 5.0 (NBS, 19 Jan 2026). |
| `macro_drivers.csv` (China real estate investment) | National Bureau of Statistics of China — https://www.stats.gov.cn/english/PressRelease/202601/t20260120_1962353.html | Investment in real estate development: 2021: CNY 14.8 trillion (+4.4%); 2022: 13.3 (-10.0%); 2023: 11.1 (-9.6%); 2024: 10.028 trillion (-10.6%); 2025: 8.279 trillion (-17.2%). |
| `macro_drivers.csv` (China vehicle production) | OICA (International Organization of Motor Vehicle Manufacturers), via CEIC — https://www.ceicdata.com/en/indicator/china/motor-vehicle-production ; 2025: CAAM via Xinhua | Million units: 2018: 27.81; 2019: 25.72; 2020: 25.23; 2021: 26.08; 2022: 27.02; 2023: 30.16; 2024: 31.28; 2025: 34.53 (record). |
| `macro_drivers.csv` (Indonesia GDP growth) | BPS Statistics Indonesia — https://web-api.bps.go.id/ (release No. 18/02/Th. XXIX, 5 February 2026) | 2018: 5.17; 2019: 5.02; 2020: -2.07; 2021: 3.70; 2022: 5.31; 2023: 5.05; 2024: 5.03; 2025: 5.11. |
| `macro_drivers.csv` (Indonesia vehicle production) | GAIKINDO, via PT Indonesia Kendaraan Terminal production report — https://indonesiacarterminal.co.id/cfind/source/files/production-report-maret-2026.pdf | Million units: 2020: 0.690; 2021: 1.122; 2022: 1.470; 2023: 1.396; 2024: 1.197. Wholesales 2024: 0.866 million units. 2025 production not verified (wholesales 0.804m); cell left blank. |

## Logistics

| File | Source | Notes |
|---|---|---|
| `iron_ore_coal_imports.csv` (iron ore total) | General Administration of Customs of China | China imported 1,237.8 Mt of iron ore in 2024, a record high; 1,258.7 Mt in 2025, a new record (+1.8% YoY, via HKTDC China Customs Statistics, Dec 2025). |
| `iron_ore_coal_imports.csv` (iron ore shares) | Banchero Costa vessel-tracking data, Jan-Nov 2024 (via https://www.hellenicshippingnews.com/dry-bulk-market-chinas-iron-ore-imports/) and CEPII BACI reconciled customs data | Australia 62% and Brazil 22% by volume (vessel tracking); South Africa 3% and India 2.4% by value (BACI). |
| `iron_ore_coal_imports.csv` (coking coal) | EURACOAL Market Report 2025 no.1 — https://public.euracoal.eu/download/Public-Archive/Library/Market-Reports/EURACOAL-Market-Report-2025-1_v03-jav.pdf ; SSY Global — https://www.ssyglobal.com/news/research/chinese-coking-coal-and-overland-trade | Coking coal imports 115 Mt in 2024. Mongolia about half (52.0 Mt Mongolian exports per EURACOAL; 56.8 Mt per SSY); Russia ~30.5 Mt (~26%); Australia 10.4 Mt (~9%); United States 10.7 Mt (~9%). |
| `logistics_routes.csv` (distances) | Approximate route distances (Port Hedland-Qingdao ~3,300 nm; Tubarao-Qingdao ~10,800 nm via Cape of Good Hope; Saldanha Bay-Qingdao ~6,900 nm; Dampier-Qingdao ~3,400 nm; Hay Point-Qingdao ~4,000 nm; Vanino-Qingdao ~1,400 nm) | Approximate, not surveyed. Transit days recomputed in code at 13 knots. The Mongolia route is overland (truck and rail), not seaborne. |

## External forecast anchor

- worldsteel Short Range Outlook, October 2026 (released 12 October
  2026; replaces the April 2026 edition as the anchor): world steel
  demand 1,722.2 Mt in 2026 (essentially flat, -0.1%) and 1,751.9 Mt
  in 2027 (+1.7%); China demand -2.0% in 2026 and -1.0% in 2027;
  ASEAN-5 demand 86.4 Mt in 2026 (+5.2%) and 89.2 Mt in 2027 (+3.2%).
  Used in `outputs/total_forecasts.csv` as the `sro_anchor` scenario
  (2026: 780.1 Mt; 2027: 772.3 Mt) — a published external forecast
  shown alongside the models, not a model input. April 2026 SRO for
  comparison: world 1,724.1 Mt in 2026 (+0.3%) and 1,762.0 Mt in 2027
  (+2.2%); China -1.5% in 2026 and flat in 2027 (784.1 / 796.0 Mt).
  Source: https://worldsteel.org/media/press-releases/2026/worldsteel-short-range-outlook-october-2026/
  and the SRO October 2026 tables (worldsteel.org).
