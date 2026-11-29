"""Build comparable district views from the saved election and Census data."""
from pathlib import Path
from typing import NamedTuple

import pandas as pd

YEARS = (2022, 2026)
HISTORY_YEARS = (2010, 2014, 2018, 2022, 2026)
DATA_DIR = Path(__file__).parent / "data"
PARTY_ALIASES = {
    "Australian Labor Party - Victorian Branch": "Labor",
    "Australian Labor Party": "Labor",
    "Australian Greens": "Greens",
    "The Greens": "Greens",
    "The Nationals": "Nationals",
    "Pauline Hanson's One Nation": "One Nation",
    "One Nation Victoria": "One Nation",
    "Family First Victoria": "Family First",
    "Liberal Democrats": "Libertarian",
    "Libertarian (formerly Liberal Democrats)": "Libertarian",
    "Shooters, Fishers & Farmers Vic": "Shooters, Fishers and Farmers",
    "Shooters, Fishers and Farmers Party Victoria": "Shooters, Fishers and Farmers",
    "Freedom Party of Victoria": "Freedom Party / Safety Victoria",
    "Safety Victoria – Violent Crime Prevention": "Freedom Party / Safety Victoria",
    "Independent": "Independents",
}
PARTY_COLORS = {
    "Labor": "#bd4053",
    "Liberal": "#3479b6",
    "Nationals": "#737134",
    "Greens": "#258264",
    "One Nation": "#b86521",
    "Victorian Socialists": "#8c518a",
    "Independents": "#3d535d",
    "Other parties": "#7a838b",
}
KEY_PARTIES = tuple(k for k in PARTY_COLORS if k != "Other parties")
COALITION_PARTIES = ("Liberal", "Nationals")
GAIN_FIELDS = {
    "One Nation": "one_nation_swing_pp",
    "Coalition": "coalition_swing_pp",
    "Greens + Socialists": "greens_socialists_swing_pp",
}
VOTE_FIELDS = ("labor", "coalition", "one_nation", "greens_socialists", "conservative", "major")


class Snapshot(NamedTuple):
    seats: pd.DataFrame
    votes: pd.DataFrame
    statewide: pd.DataFrame
    census: pd.DataFrame
    preferences: pd.DataFrame
    stable_losses: pd.DataFrame


def add_shares(results):
    return results.assign(**{
        f"{name}_pct": 100 * results[f"{name}_votes"] / results.formal_votes
        for name in VOTE_FIELDS
    })


def statewide_poll(rows):
    """The statewide first preferences use the November 2022 poll."""
    return rows.loc[~(rows.year.eq(2022) & rows.district.eq("Narracan"))]


def load_snapshot():
    membership = pd.read_csv(DATA_DIR / "districts.csv")
    history = add_shares(pd.read_csv(DATA_DIR / "district_results.csv"))
    votes = pd.read_csv(DATA_DIR / "candidate_votes.csv")
    votes["party"] = votes.party.replace(PARTY_ALIASES)
    census = pd.read_csv(DATA_DIR / "census.csv")
    preferences = pd.read_csv(DATA_DIR / "preference_cases.csv")

    first = history.loc[history.year.eq(2022)].drop(columns="year").set_index("district")
    latest = history.loc[history.year.eq(2026)].drop(columns="year").set_index("district")
    seats = membership.join(first.add_suffix("_2022"), on="district", validate="one_to_one")
    seats = seats.join(latest.add_suffix("_2026"), on="district", validate="one_to_one")
    seats["winner_party_2026"] = seats.winner_party_2026.fillna("In doubt")
    for name in VOTE_FIELDS:
        seats[f"{name}_swing_pp"] = seats[f"{name}_pct_2026"] - seats[f"{name}_pct_2022"]
    seats["labor_loss_pp"] = -seats.labor_swing_pp
    seats["other_minor_swing_pp"] = -seats.major_swing_pp - seats.one_nation_swing_pp
    validation = pd.read_csv(DATA_DIR / "validation_predictions.csv").set_index("district")
    seats = seats.join(validation, on="district", validate="one_to_one")
    sectors = {field: name for name, field in GAIN_FIELDS.items()}
    seats["largest_gain"] = seats[list(sectors)].idxmax(axis=1).map(sectors)

    primary_leaders = votes.loc[votes.year.eq(2026)].sort_values("votes", ascending=False)
    primary_leaders = primary_leaders.drop_duplicates("district").set_index("district").party
    seats = seats.join(primary_leaders.rename("primary_leader"), on="district", validate="one_to_one")
    baseline = census.loc[census.census_year.eq(2011)].set_index("district").population_est
    levels = census.loc[census.census_year.eq(2021)].set_index("district").drop(columns="census_year")
    levels["population_growth"] = 100 * (levels.population_est / baseline - 1)
    seats = seats.join(levels.drop(columns="population_est"), on="district", validate="one_to_one")

    vote_totals = statewide_poll(history).groupby("year")[["formal_votes", *(f"{s}_votes" for s in VOTE_FIELDS)]].sum()
    statewide = add_shares(vote_totals)
    calls = history.winner_party.fillna("In doubt").replace(dict.fromkeys(COALITION_PARTIES, "Coalition"))
    statewide = statewide.join(pd.crosstab(history.year, calls).add_suffix(" seats"))

    stable = pd.read_csv(DATA_DIR / "stable_districts.csv").district
    stable_history = history.loc[history.district.isin(stable)].pivot(index="district", columns="year", values="labor_pct")
    stable_losses = pd.DataFrame({"2018–22": stable_history[2018] - stable_history[2022],
                                  "2022–26": stable_history[2022] - stable_history[2026]})
    return Snapshot(seats, votes, statewide, census, preferences, stable_losses)


def party_shares(votes, districts=None, *, detailed=False, years=YEARS):
    """Return first-preference shares after pooling votes within each year."""
    selected = statewide_poll(votes) if districts is None else votes.loc[votes.district.isin(districts)]
    counts = selected.groupby(["party", "year"]).votes.sum().unstack(fill_value=0)
    counts = counts.reindex(columns=list(years))
    denominators = counts.sum(axis=0).replace(0, float("nan"))
    if not detailed:
        core = counts.reindex(KEY_PARTIES, fill_value=0)
        core.loc["Other parties"] = counts.drop(index=list(KEY_PARTIES), errors="ignore").sum()
        counts = core
    shares = counts.div(denominators).mul(100)
    return shares.loc[shares.fillna(0).ne(0).any(axis=1)]


def detailed_export(seats, votes):
    sheets = [
        party_shares(votes, group.district, detailed=True).assign(Cluster=cluster)
        for cluster, group in seats.groupby("cluster", sort=False)
    ]
    result = pd.concat(sheets).rename_axis("Party").reset_index()
    result = result[["Cluster", "Party", *YEARS]]
    result["Change (pp)"] = result[2026] - result[2022]
    return result.to_csv(index=False, float_format="%.6f").encode()
