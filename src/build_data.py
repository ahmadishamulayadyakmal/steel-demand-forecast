"""Build cleaned datasets from transcribed raw tables in data/raw/.

Every number in data/ comes from a published source listed in
data/SOURCES.md. Nothing here is invented: where a value is derived
(e.g. Indonesia 2022 from a reported growth rate, sector allocations
from published shares), the derivation is shown in code and in the
output CSVs' source columns.
"""

import pathlib

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
DATA = ROOT / "data"

# worldsteel global end-use split, 2025 (finished steel):
# building & infrastructure 52%, mechanical equipment 16%, automotive 12%,
# metal products 10%, other transport 5%, electrical equipment 3%,
# domestic appliances 2%.
GLOBAL_SPLIT = {
    "construction": 52.0,
    "mechanical_equipment": 16.0,
    "automotive": 12.0,
    "metal_products": 10.0,
    "other_transport": 5.0,
    "electrical_equipment": 3.0,
    "appliances": 2.0,
}

# Our four reporting sectors, mapped from the worldsteel split.
SECTOR_MAP = {
    "Construction & infrastructure": ["construction"],
    "Manufacturing": ["mechanical_equipment", "metal_products",
                      "electrical_equipment", "appliances"],
    "Automotive": ["automotive"],
    "Other transport": ["other_transport"],
}


def china_sector_shares():
    """China: worldsteel global split applied as a labelled scenario."""
    return {s: round(sum(GLOBAL_SPLIT[c] for c in comps), 1)
            for s, comps in SECTOR_MAP.items()}


def indonesia_sector_shares():
    """Indonesia: construction 78% (IISIA); the remaining 22% is allocated
    by worldsteel global non-construction proportions (48 points)."""
    non_construction = 100.0 - GLOBAL_SPLIT["construction"]
    residual = 100.0 - 78.0
    scaled = {c: GLOBAL_SPLIT[c] / non_construction * residual
              for c in GLOBAL_SPLIT if c != "construction"}
    shares = {"Construction & infrastructure": 78.0}
    for sector, comps in SECTOR_MAP.items():
        if sector == "Construction & infrastructure":
            continue
        shares[sector] = round(sum(scaled[c] for c in comps), 1)
    return shares


def main():
    DATA.mkdir(parents=True, exist_ok=True)

    # --- 1. Steel demand (apparent use, finished steel, Mt) ---
    china = pd.read_csv(RAW / "china_asu_raw.csv")
    indo = pd.read_csv(RAW / "indonesia_asc_raw.csv")
    # Indonesia 2025 is a forecast, not realised demand: keep it out of the
    # demand series and store it separately for scenario validation.
    indo_realised = indo[indo["year"] != 2025].copy()
    assert len(china) == 8 and len(indo_realised) == 4, "unexpected row counts"
    assert china["apparent_steel_use_mt"].isna().sum() == 0
    assert indo_realised["apparent_steel_consumption_mt"].isna().sum() == 0

    demand = pd.concat([
        china.assign(country="China").rename(
            columns={"apparent_steel_use_mt": "demand_mt"}),
        indo_realised.assign(country="Indonesia").rename(
            columns={"apparent_steel_consumption_mt": "demand_mt"}),
    ], ignore_index=True)
    demand = demand[["country", "year", "demand_mt", "source", "note"]]
    demand = demand.rename(columns={"note": "vintage_note"})
    # The 2021 China revision: SRO Apr 2022 said 952.0, WSIF 2026 says 954.4.
    assert abs(demand.query("country=='China' and year==2021")
               ["demand_mt"].iloc[0] - 954.4) < 1e-9
    demand.to_csv(DATA / "steel_demand.csv", index=False)

    # --- 2. Sector shares ---
    shares = []
    for country, fn, src in [
        ("China", china_sector_shares,
         "worldsteel global end-use split 2025, applied as a scenario"),
        ("Indonesia", indonesia_sector_shares,
         "IISIA construction share 78%; residual allocated by worldsteel "
         "global non-construction proportions"),
    ]:
        s = fn()
        assert abs(sum(s.values()) - 100.0) < 0.11, (country, s)
        for sector, share in s.items():
            shares.append({"country": country, "sector": sector,
                           "share_pct": share, "source": src})
    shares_df = pd.DataFrame(shares)
    shares_df.to_csv(DATA / "sector_shares.csv", index=False)

    # --- 3. Sector demand (total x share), 2018-2025 / 2021-2024 ---
    rows = []
    for _, d in demand.iterrows():
        for _, s in shares_df[shares_df["country"] == d["country"]].iterrows():
            rows.append({
                "country": d["country"], "year": int(d["year"]),
                "sector": s["sector"], "share_pct": s["share_pct"],
                "demand_mt": round(d["demand_mt"] * s["share_pct"] / 100.0, 2),
            })
    sector_demand = pd.DataFrame(rows)
    # Sector totals must reproduce the country totals.
    check = sector_demand.groupby(["country", "year"])["demand_mt"].sum()
    for (c, y), total in check.items():
        orig = demand.query("country==@c and year==@y")["demand_mt"].iloc[0]
        assert abs(total - orig) < 0.11, (c, y, total, orig)
    sector_demand.to_csv(DATA / "sector_demand.csv", index=False)

    # --- 4. Macro drivers (pass through, with source per row) ---
    drivers = pd.read_csv(RAW / "macro_drivers_raw.csv")
    drivers.to_csv(DATA / "macro_drivers.csv", index=False)

    # --- 5. Logistics (pass through; transit days recomputed in code) ---
    routes = pd.read_csv(RAW / "logistics_raw.csv")
    sea = routes[routes["sea_distance_nm"].fillna(0) > 0].copy()
    recomputed = (sea["sea_distance_nm"] / (13 * 24)).round(1)
    assert (abs(recomputed - sea["typical_transit_days_at_13kn"]) < 0.11).all()
    routes.to_csv(DATA / "logistics_routes.csv", index=False)

    imports = pd.read_csv(RAW / "iron_ore_coal_imports_raw.csv")
    imports.to_csv(DATA / "iron_ore_coal_imports.csv", index=False)

    print(f"demand rows: {len(demand)}, sector rows: {len(sector_demand)}, "
          f"drivers: {len(drivers)}, routes: {len(routes)}, "
          f"import rows: {len(imports)}")
    print("China 2025 demand:", demand.query("country=='China' and year==2025")
          ["demand_mt"].iloc[0], "Mt")
    print("Indonesia 2024 demand:", demand.query("country=='Indonesia' and year==2024")
          ["demand_mt"].iloc[0], "Mt")


if __name__ == "__main__":
    main()
