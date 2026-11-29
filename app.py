"""Narrative dashboard for the five Victorian electorate clusters."""
import streamlit as st

from charts import CHART_HEIGHT, CLUSTER_COLORS, EVIDENCE_AXES, evidence_chart, scatter_chart, winner_label
from model import COALITION_PARTIES, DATA_DIR, HISTORY_YEARS, PARTY_COLORS, YEARS, detailed_export, load_snapshot, party_shares
from research_charts import (
    GAIN_COLORS, density_gain_chart, labor_one_nation_chart, preferences_chart,
    seat_change_chart, timeline_chart, winner_change_chart,
)

st.set_page_config(page_title="Five Stories from Victoria’s 2026 Election", layout="wide")
st.html("""
<style>
    [data-testid="stMainBlockContainer"] {
        max-width: 1510px;
        padding: 3.15rem clamp(1rem, 3vw, 3rem) 2.75rem;
    }
    .headline {
        max-width: 1100px;
        margin: 0 0 .65rem;
        font: 600 clamp(2.25rem, 4.2vw, 4.1rem)/1.06 Georgia, serif;
        letter-spacing: -.038em;
        color: #20252b;
    }
    .intro {
        max-width: 940px;
        font: 400 1.06rem/1.57 system-ui, sans-serif;
        color: #34424b;
        margin-bottom: .4rem;
    }
    .header-line { border-top: 3px solid #315970; width: 3.25rem; margin-bottom: 1rem; }
    .overview { display:flex; flex-wrap:wrap; gap: 1.2rem 3.3rem;
        padding: .75rem 0 1rem; border-bottom: 1px solid #dce4e9; }
    .overview strong { display:block; color:#243f53; font: 500 2.05rem/1.15 Georgia,serif; }
    .overview span { color:#43535e; font: 400 .86rem/1.45 system-ui,sans-serif; }
    .shared-legend { display:flex; flex-wrap:wrap; gap: .38rem 1.08rem;
        font: 400 .83rem/1.4 system-ui,sans-serif; color:#3e4d57; }
    .party-key { display:inline-flex; align-items:center; gap:.36rem; white-space:nowrap; }
    .party-key i { width:.64rem; border-top:2px solid var(--party); display:inline-block; }
    .story-title { font: 500 1.49rem/1.12 Georgia,serif; color:#20252b; margin:0 0 .45rem; }
    .story-title i { display:inline-block; width:.52rem; height:.52rem; border-radius:50%;
        margin-right:.43rem; vertical-align:.12rem; background:var(--cluster); }
    .story-meta { color:#4e5f6b; font: 550 .83rem/1.45 system-ui,sans-serif; margin-bottom:.18rem; }
    .chapter-title { font: 500 2.03rem/1.16 Georgia,serif; color:#20252b; margin: .6rem 0 .15rem; }
    [class*="st-key-prose-"] p { font-size:.96rem; line-height:1.52; color:#2d3840; }
    [class*="st-key-story-"] { border-top: 1px solid #dce4e9; padding-top: .85rem; }
    .st-key-data-notes p { color:#40515e; font-size:.83rem; line-height:1.55; }
    @media (max-width: 660px) {
        [data-testid="stMainBlockContainer"] { padding-top: 2.75rem; }
        .overview { gap: .75rem 1.3rem; }
        .overview strong { font-size: 1.7rem; }
    }
</style>
""")


@st.cache_data(show_spinner=False)
def snapshot(data_versions):
    return load_snapshot()


def show_chart(spec, key, alt):
    st.echarts_chart(spec, key=key, theme=None, renderer="svg", height=CHART_HEIGHT, alt=alt)


def story_grid(key):
    return st.grid(4, min_column_width=240, gap=(10, 12), key=f"story-{key}")


def story_text(key, headline, narrative, cluster=None, district_count=None):
    marker = f'<i style="--cluster:{CLUSTER_COLORS[cluster]}" aria-hidden="true"></i>' if cluster else ""
    st.html(f'<h2 class="story-title" id="story-{key}-title">{marker}{headline}</h2>')
    if cluster:
        st.html(f'<div class="story-meta">{cluster} · {district_count} districts</div>')
    with st.container(key=f"prose-{key}"):
        st.markdown(narrative)


data_versions = tuple((p.name, p.stat().st_mtime_ns) for p in sorted(DATA_DIR.glob("*.csv")))
seats, votes, statewide, census, preferences, stable_losses = snapshot(data_versions)
latest = statewide.loc[2026]
change = latest - statewide.loc[2022]
st.html(f"""
<div class="header-line" aria-hidden="true"></div>
<h1 class="headline">Five Stories from Victoria’s 2026 Election</h1>
<p class="intro">
Labor’s primary vote had already fallen by 2022, even as it won an extra seat. The provisional 2026 count shows a much larger retreat, a surge for One Nation and gains for the Greens and Victorian Socialists. Five groups of electorates show where those changes overlapped and how they translated into seats.
</p>
<div class="overview">
 <div><strong>{latest.labor_pct:.1f}%</strong><span>Labor first preferences · {change.labor_pct:+.1f} pp</span></div>
 <div><strong>{latest.one_nation_pct:.1f}%</strong><span>One Nation first preferences · {change.one_nation_pct:+.1f} pp</span></div>
 <div><strong>{int(latest['Coalition seats'])} seats</strong><span>Coalition safe or likely</span></div>
 <div><strong>{100 - latest.major_pct:.1f}%</strong><span>Minor-party and independent share</span></div>
</div>
""")
st.caption("Victorian Legislative Assembly · Provisional count at 3:25 pm AEDT on 29 November 2026")
st.html('<div class="shared-legend" aria-label="Party colours">' + "".join(
    f'<span class="party-key"><i style="--party:{color}" aria-hidden="true"></i>{party}</span>'
    for party, color in PARTY_COLORS.items()
) + "</div>")

with st.expander("Reading the charts"):
    st.markdown(
        "**2026 vote shares.** Read right for a higher conservative share and left for a higher "
        "progressive share. Read down for a higher major-party share and up for a higher minor-party "
        "and independent share. Both pairs add to 100%. The crosshair marks 50% on each axis.\n\n"
        "**Swing since 2022.** The same directions apply to the change in percentage points. "
        "The crosshair marks zero. A district up and to the right shifted toward both conservative "
        "candidates and minor parties or independents.\n\n"
        "**Evidence plots.** All three scatterplots in a story include the same 87 districts, with that "
        "cluster in colour and the rest in grey. Density and income appear where they improved held-out forecasts. "
        "In the baseline plots, the dashed line marks an exact match between prediction and the observed swing. "
        "The close-races housing plot is descriptive. Hover for exact values and use the explorer to ring an electorate.\n\n"
        "**Labor loss and One Nation gain.** The diamond marks the statewide changes. The diagonal "
        "marks equal-sized changes. In the historical plots, an asterisk marks the provisional 2026 snapshot."
    )
    st.download_button(
        "Download 2022 and 2026 cluster party shares (CSV)", detailed_export(seats, votes),
        file_name="victoria-cluster-party-shares.csv", mime="text/csv",
    )

with st.expander("How the chart measures were tested"):
    st.markdown(
        "Models started with 2022 primary shares and candidate coverage in 2022 and 2026. "
        "I held out each of Victoria’s eight Legislative Council regions in turn. Census measures were "
        "selected using the training regions alone, and the original axis hypotheses were also checked directly. "
        "I repeated the comparisons with seven different geographic blocks and with the 70 seats that had "
        "counted ballots for at least 60% of enrolment.\n\n"
        "To earn an axis, a measure had to cut mean absolute error by at least **0.25 percentage points** "
        "in all three checks and help in at least **five of the eight** primary regions. A second axis "
        "had to improve on one. The model search also required agreement on the measure in at least five "
        "primary training splits. Cluster colours were applied after validation. These are tests of predictive "
        "value for the provisional 2026 snapshot."
    )

stories = [
    (
        "Sparse regional seats", "One Nation Breaks Through in Regional Seats",
        "One Nation reached **33.2%** of pooled first preferences, ahead of the Nationals on "
        "**25.8%**. Seven seats were projected for the Nationals. These districts had a median "
        "of **6 people per km²** and household income around **73% of the Victorian median**. "
        "Adding density cut held-out One Nation error from **5.31 to 4.06 points**. Adding income "
        "barely changed it.",
        "Density and One Nation gain", "density", "one_nation_swing_pp",
    ),
    (
        "Conservative gains", "A New Set of Conservative Seats",
        "Labor’s pooled vote fell from **43.4% to 21.4%**. The Coalition was projected to take **36 of "
        "these 37 seats**, with One Nation ahead in Melton. Census measures added little to forecasts "
        "of Labor’s loss. The best two-measure procedure cut held-out error by **0.09 points**. "
        "The chart compares the electoral baseline with the actual swing.",
        "Labor loss vs electoral baseline", "predicted_labor_loss_pp", "labor_loss_pp",
    ),
    (
        "Conservative holds", "Conservative Seats Hold as Votes Move",
        "The Coalition gained a median **6.7 points** in these seats. The typical district had household "
        "income at **120% of the Victorian median**. Testing the original income hypothesis cut "
        "held-out Coalition error from **4.78 to 4.22 points**. Renting helped on the main split "
        "but worsened the forecast on the alternate geography.",
        "Income and Coalition swing", "relative_income", "coalition_swing_pp",
    ),
    (
        "Progressive holds", "The Progressive Vote Reorganises",
        "These districts had the youngest median age (**36**) and highest median share of renters "
        "(**39%**) of the five groups. The Greens and Victorian Socialists reached **38.4%** of pooled "
        "first preferences. Age and renting together left held-out error at **2.57 points**, compared "
        "with **2.54** for the electoral baseline.",
        "Greens–Socialist swing vs baseline", "predicted_left_swing_pp", "greens_socialists_swing_pp",
    ),
    (
        "Close races", "Big Swings, Unsettled Races",
        "The ABC still had all 12 seats in doubt. The median Labor loss was **20.6 points**. "
        "Renting ranged from **22%** in Greenvale to **59%** in Prahran, while both had median rent around "
        "**one-fifth** of median household income. The housing comparison is descriptive while "
        "final two-candidate margins are pending.",
        "Housing profile · descriptive", "renters", "rent_to_income",
    ),
]

state_scope = "Victoria statewide"
options = [state_scope, *[f"Cluster · {story[0]}" for story in stories], *sorted(seats.district)]
scope = st.session_state.get("district_scope", state_scope)
if scope not in options:
    scope = st.session_state["district_scope"] = state_scope
selected = scope if scope in set(seats.district) else None

for index, (cluster, headline, narrative, chart_title, x, y) in enumerate(stories):
    n = int(seats.cluster.eq(cluster).sum())
    grid = story_grid(index)
    with grid.cell():
        story_text(index, headline, narrative, cluster, n)
    with grid.cell():
        show_chart(
            scatter_chart(seats, cluster, selected), f"shares-{index}",
            f"Provisional 2026 first-preference shares for 87 districts. {n} districts in {cluster.lower()} highlighted.",
        )
    with grid.cell():
        show_chart(
            scatter_chart(seats, cluster, selected, swing=True), f"swings-{index}",
            f"First-preference swings since 2022 for 87 districts. {n} districts in {cluster.lower()} highlighted.",
        )
    with grid.cell():
        axes = f"{EVIDENCE_AXES[x][0]} and {EVIDENCE_AXES[y][0]}"
        show_chart(
            evidence_chart(seats, cluster, selected, chart_title, x, y), f"demographics-{index}",
            f"{axes} for all 87 districts. {n} districts in {cluster.lower()} highlighted.",
        )

st.html('<h2 class="chapter-title">From the Statewide Count to Local Contests</h2>')

grid = story_grid("history")
with grid.cell():
    declined_twice = (stable_losses > 0).all(axis=1).sum()
    story_text(
        "history", "Two Waves of Labor Loss",
        "The **2018 Danslide** lifted Labor to **42.9%**. In 2022 it lost **5.8 points** and gained a seat. "
        f"Among **{len(stable_losses)}** districts with high boundary overlap, **{declined_twice}** lost Labor share "
        "in both 2018–22 and 2022–26. The provisional 2026 count takes Labor to **18.2%** and **four safe or "
        "likely seats**, against **27 seats** in its 1992 defeat. The major-party primary share fell from "
        "**81% in 2010** to **54% in 2026**.",
    )
with grid.cell():
    fields = {"labor_pct": "Labor", "coalition_pct": "Coalition", "one_nation_pct": "One Nation",
              "greens_socialists_pct": "Greens + Socialists"}
    show_chart(timeline_chart(statewide[list(fields)].rename(columns=fields), "Statewide first preferences",
                              colors={**PARTY_COLORS, **GAIN_COLORS}), "state-history",
               "First preferences from 2010 to 2026. Labor peaks in 2018. One Nation rises sharply in 2026.")
with grid.cell():
    parties = statewide[["Labor seats", "Coalition seats"]].rename(columns={"Labor seats": "Labor", "Coalition seats": "Coalition"})
    show_chart(timeline_chart(parties, "Labor and Coalition seats", colors={**PARTY_COLORS, **GAIN_COLORS},
                              maximum=70, unit="", majority=True), "state-seats",
               "Labor and Coalition seats from 2010 to projected 2026 outcomes. A majority needs 45 seats.")
with grid.cell():
    fields = {"major_pct": "Major parties", "conservative_pct": "Conservative"}
    show_chart(timeline_chart(statewide[list(fields)].rename(columns=fields), "Major and conservative shares",
                              colors={"Major parties": "#526A8C", "Conservative": "#8B5B35"}, maximum=100, step=20),
               "state-bloc-shares", "Statewide major-party and conservative primary-vote shares across the five elections.")

grid = story_grid("local-paths")
with grid.cell():
    counts = seats.largest_gain.value_counts()
    rho = seats[["labor_loss_pp", "one_nation_swing_pp"]].rank().corr().iloc[0, 1]
    story_text(
        "local-paths", "The Statewide Pattern Breaks Down",
        f"Statewide, Labor lost **{-change.labor_pct:.1f} points** and One Nation gained **{change.one_nation_pct:.1f}**. "
        f"Across seats the link was weak (**Spearman ρ = {rho:.2f}, p = 0.45**). Of the three groups compared, "
        f"One Nation gained most in **{counts['One Nation']}** seats, the Coalition in **{counts['Coalition']}** "
        f"and the Greens–Socialists in **{counts['Greens + Socialists']}**. One Nation’s ballot presence expanded "
        "from **four of 87 districts** in 2022 to **all 87**. In Murray Plains its surge coincided with a "
        "**22.8-point Coalition loss**.",
    )
    colour = st.radio("Colour seats by", ["Largest gain", "Five clusters"], key="gain-colour", horizontal=True)
with grid.cell(column_span=3):
    left, right = st.columns(2, gap="small")
    with left:
        show_chart(labor_one_nation_chart(seats, statewide, selected, colour == "Five clusters"), "labor-one-nation",
                   "Across 87 districts the size of the Labor loss has little relationship with the One Nation gain. The diamond marks Victoria statewide.")
    with right:
        show_chart(seat_change_chart(seats, selected), "local-examples",
                   "First-preference changes for Labor, One Nation, the Coalition and Greens plus Socialists in example districts.")

grid = story_grid("census-change")
with grid.cell():
    story_text(
        "census-change", "One Nation’s Regional and Suburban Vote",
        "One Nation gains were strongly associated with **lower density** (ρ = −0.86) and **lower income** "
        "(ρ = −0.65). The Coalition gained more in higher-income and denser districts, and the Greens–Socialists "
        "gained more in younger districts. Kalkallo and Werribee became much more diverse and still recorded large "
        "One Nation gains. Associations with demographic change weakened after accounting for density, income and Labor’s starting vote.",
    )
with grid.cell(column_span=3):
    left, right = st.columns(2, gap="small")
    with left:
        show_chart(density_gain_chart(seats), "density-and-gains",
                   "Box plots of the distribution of One Nation gains across four Census population density bands.")
    with right:
        examples = census.loc[census.district.isin(["Kalkallo", "Werribee", "Richmond", "Murray Plains"])]
        series = examples.pivot(index="census_year", columns="district", values="overseas_born")
        colors = {"Kalkallo": "#A05A1C", "Werribee": "#856112", "Richmond": "#258264", "Murray Plains": "#566D7A"}
        show_chart(timeline_chart(series, "Overseas-born residents", colors=colors, maximum=50, x_name="Census year"), "census-birthplace",
                   "Overseas-born shares in Kalkallo, Werribee, Richmond and Murray Plains across three censuses on fixed boundaries.")

grid = story_grid("preferences")
with grid.cell():
    coalition = seats.loc[seats.winner_party_2026.isin(COALITION_PARTIES)]
    primary_leads = coalition.primary_leader.isin(COALITION_PARTIES).sum()
    gains = coalition.winner_party_2022.eq("Labor").sum()
    story_text(
        "preferences", "How Votes Turned Into Seats",
        f"A Coalition candidate led on first preferences in **{primary_leads} of {len(coalition)}** projected Coalition seats "
        f"in the comparison. The Coalition was projected to take **{gains}** of Labor’s 2022 seats and the Greens **four**. "
        "In matched Bendigo West batches, at least **991** One Nation preferences reached the Nationals, who led by **941 votes above half**. "
        "In Morwell the Nationals overtook One Nation in the indicative final pair. The matched batches cover part of each count.",
    )
with grid.cell(column_span=3):
    left, right = st.columns(2, gap="small")
    with left:
        show_chart(winner_change_chart(seats), "winner-transitions",
                   "2022 elected parties and 2026 projected parties across 87 districts. Thirty-six former Labor seats are projected Coalition gains.")
    with right:
        show_chart(preferences_chart(preferences), "preference-batches",
                   "Matched ballot subsets in which the minimum One Nation transfers exceed the Coalition votes above half. The whole-seat distributions are provisional.")

explorer = story_grid("explorer")
with explorer.cell():
    st.html('<h2 class="story-title">Explore the Vote</h2>')
    scope = st.selectbox("Electorate or cluster", options, key="district_scope")
    st.markdown(
        "Choose an electorate to ring its dot across the charts and see its primary-vote history. "
        "Choose a cluster to follow the pooled results of its districts."
    )
    if scope.startswith("Cluster · "):
        districts = seats.loc[seats.cluster.eq(scope.removeprefix("Cluster · ")), "district"]
        st.caption(f"{len(districts)} districts in 2026. Earlier counts use available same-name districts.")
    elif scope == state_scope:
        districts = None
    else:
        districts = [scope]
        seat = seats.loc[seats.district.eq(scope)].iloc[0]
        st.caption(f"{seat.cluster} · 2022 winner {seat.winner_party_2022} · 2026 ABC {winner_label(seat)}")
with explorer.cell(column_span=3):
    shares = party_shares(votes, districts, years=HISTORY_YEARS)
    name = scope.removeprefix("Cluster · ")
    show_chart(
        timeline_chart(shares.T, f"{name} · party vote shares", colors=PARTY_COLORS),
        "explorer-chart", f"First-preference vote history from 2010 to 2026 for {scope}.",
    )
    with st.expander("Full party breakdown"):
        table = party_shares(votes, districts, detailed=True).rename_axis("Party")
        table["Swing (pp)"] = table[2026] - table[2022]
        table = table.sort_values(2026, ascending=False).rename(columns={year: str(year) for year in YEARS})
        st.dataframe(
            table, width="stretch",
            column_config={
                "2022": st.column_config.NumberColumn(format="%.1f%%"),
                "2026": st.column_config.NumberColumn(format="%.1f%%"),
                "Swing (pp)": st.column_config.NumberColumn(format="%+.1f"),
            },
        )

st.divider()
with st.container(key="data-notes"):
    st.caption(
        "**Election results.** District comparisons cover 87 seats and exclude Narracan. Statewide "
        "primary shares use the November poll in 2022 and include all available districts in 2026. "
        "The statewide seat series includes Narracan’s 2023 supplementary result. ABC projections "
        "combine safe and likely calls from the 29 November snapshot, with 13 seats in doubt. Major "
        "means Labor, Liberal and Nationals. Minor includes independents. Ideology uses the previous "
        "binary coding, including a conservative fallback for independents whose position was unclear."
    )
    st.caption(
        "**Clusters and Census estimates.** Membership comes from the earlier five-cluster K-means fit, which used swings, "
        "demographics and projected winners and had a silhouette score of 0.28. The charts use 2011, 2016 and 2021 Census data aligned to the "
        "2022 boundaries. Unless dated otherwise, the cluster plots show 2021 estimates. Overseas-born and renting "
        "shares use known birthplace and known tenure respectively. The rent-to-income "
        "proxy divides district median rent by district median household income. The box plots show medians, "
        "quartiles and the full range in each density band. All demographic associations compare districts."
    )
    st.caption(
        "**Historical and preference comparisons.** Historical returns use the boundaries of each election. "
        "The stability check keeps districts with at least 90% of their 2021 residents in common in both directions "
        "across the 2022 redraw. The explorer pools candidate counts over available same-name districts and leaves "
        "missing elections blank. Preference bounds use matching voting-centre or vote-type batches with the same formal "
        "and total ballot counts. A bound can show where One Nation ballots mattered within a subset. Complete distributions "
        "are needed to assess whole-seat outcomes."
    )
    st.caption(
        "[VEC 2022](https://vec.vic.gov.au/results/state-election-results/2022-state-election-results)"
        " · [VEC 2026](https://vec.vic.gov.au/results/2026-results/district-election-page)"
        " · [ABC seat projections](https://www.abc.net.au/news/elections/vic/2026/results)"
        " · [ABS Census DataPacks](https://www.abs.gov.au/census/find-census-data/datapacks)"
        " · [Victorian Parliamentary Library](https://www.parliament.vic.gov.au/49950e/globalassets/sections-shared/about/publications/research-papers/the2022victorianstateelection_rp_2023_2.pdf)"
    )
