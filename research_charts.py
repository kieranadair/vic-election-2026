"""Charts for the historical, demographic and preference comparisons."""
from math import ceil

import pandas as pd

from charts import CLUSTER_COLORS, GRID, INK, MUTED, axis, chart_frame, point_series, selection_ring
from model import GAIN_FIELDS, PARTY_COLORS

GAIN_COLORS = {
    "One Nation": PARTY_COLORS["One Nation"],
    "Coalition": PARTY_COLORS["Liberal"],
    "Greens + Socialists": PARTY_COLORS["Greens"],
}
CASE_DISTRICTS = ("Lara", "Murray Plains", "Northcote", "Brighton")


def legend(top=34):
    return {"left": "center", "top": top, "padding": 0, "itemWidth": 11, "itemHeight": 7,
            "itemGap": 10, "textStyle": {"fontSize": 10, "color": MUTED}}


def category_axis(labels, *, inverse=False):
    return {"type": "category", "data": list(labels), "inverse": inverse,
            "axisTick": {"show": False}, "axisLabel": {"color": MUTED, "fontSize": 10, "interval": 0},
            "axisLine": {"onZero": False, "lineStyle": {"color": "#ACB7BE"}}}


def timeline_chart(values, title, *, colors, maximum=None, unit="%", step=10, majority=False, x_name=""):
    if maximum is None:
        maximum = max(50, ceil(values.max().max() / step) * step)
    option = chart_frame(title, {"left": 46, "right": 28, "top": 76, "bottom": 54 if x_name else 32})
    option["legend"] = legend()
    labels = [str(year) + ("*" if year == 2026 else "") for year in values.index]
    option["xAxis"] = category_axis(labels)
    option["xAxis"].update(boundaryGap=False, name=x_name, nameLocation="middle", nameGap=29,
                           nameTextStyle={"color": MUTED, "fontSize": 10.5})
    option["yAxis"] = axis("", 0, maximum, step, "left", unit, primary=True)
    option["tooltip"]["formatter"] = "<b>{a}</b><br/>{@[0]} · {@[2]}"
    option["series"] = []
    for label, column in values.items():
        color = colors.get(label, PARTY_COLORS["Other parties"])
        points = []
        for year, x_label, value in zip(values.index, labels, column):
            if pd.isna(value):
                points.append([x_label, None, ""])
            else:
                display = f"{value:.1f}%" if unit == "%" else f"{value:.0f} seats"
                point = {"value": [x_label, float(value), display]}
                if year == 2026:
                    point.update(symbol="emptyCircle", symbolSize=9)
                points.append(point)
        option["series"].append({
            "name": label, "type": "line", "data": points, "encode": {"x": 0, "y": 1},
            "connectNulls": False, "symbol": "circle", "symbolSize": 6, "itemStyle": {"color": color},
            "lineStyle": {"color": color, "width": 2}, "emphasis": {"focus": "series"},
        })
    if majority:
        option["series"][0]["markLine"] = {
            "silent": True, "symbol": "none", "lineStyle": {"color": "#8FA0AB", "type": "dashed"},
            "label": {"show": True, "formatter": "45 seats for a majority", "position": "insideStartTop",
                      "fontSize": 9, "color": MUTED}, "data": [{"yAxis": 45}],
        }
    return option


def labor_one_nation_chart(seats, statewide, selected, colour_by_cluster):
    option = chart_frame("Labor loss and One Nation gain", {"left": 56, "right": 26, "top": 77, "bottom": 49})
    option["legend"] = {**legend(), "data": list(CLUSTER_COLORS if colour_by_cluster else GAIN_COLORS)}
    if colour_by_cluster:
        option["legend"].update(itemGap=6, textStyle={"fontSize": 9, "color": MUTED})
    option["xAxis"] = axis("Labor primary loss (pp)", 0, 40, 10, "bottom", "", primary=True)
    option["yAxis"] = axis("One Nation primary gain (pp)", 0, 50, 10, "left", "", primary=True)
    option["tooltip"]["formatter"] = (
        "<b>{@[2]}</b><br/>{@[3]}<br/>Labor loss · {@[4]}<br/>One Nation gain · {@[5]}<br/>Largest gain · {@[6]}"
    )
    colors = CLUSTER_COLORS if colour_by_cluster else GAIN_COLORS
    field = "cluster" if colour_by_cluster else "largest_gain"
    point_labels = {"Mildura": "right", "Murray Plains": "right", "Lara": "top", "Northcote": "right"}
    points_by_group = {name: [] for name in colors}
    selected_point = None
    for seat in seats.itertuples(index=False):
        x, y = seat.labor_loss_pp, seat.one_nation_swing_pp
        point = [x, y, seat.district, seat.cluster, f"{x:.1f} pp", f"{y:.1f} pp", seat.largest_gain]
        if seat.district == selected:
            selected_point = point
        entry = {"value": point}
        if seat.district in point_labels:
            entry["label"] = {"show": True, "formatter": seat.district, "position": point_labels[seat.district],
                              "color": INK, "fontSize": 9, "textBorderColor": "#FFFFFF", "textBorderWidth": 2}
        points_by_group[getattr(seat, field)].append(entry)
    option["series"] = [point_series(name, points_by_group[name], color) for name, color in colors.items()]
    for series in option["series"]:
        series["labelLayout"] = {"hideOverlap": True}
    option["series"][0]["markLine"] = {
        "silent": True, "symbol": "none", "label": {"show": False},
        "lineStyle": {"width": 1, "color": "#8FA0AB", "type": "dashed"},
        "data": [[{"coord": [0, 0]}, {"coord": [40, 40]}]],
    }
    diff = statewide.loc[2026] - statewide.loc[2022]
    x, y = -diff.labor_pct, diff.one_nation_pct
    state = {**point_series("Victoria statewide", [[x, y, "Victoria", f"{x:.1f} pp", f"{y:.1f} pp"]], INK),
             "symbol": "diamond", "symbolSize": 14, "z": 6,
             "label": {"show": True, "formatter": "Victoria", "position": "top", "fontSize": 9, "color": INK,
                       "textBorderColor": "#FFFFFF", "textBorderWidth": 2},
             "tooltip": {"formatter": "<b>Victoria statewide</b><br/>Labor loss · {@[3]}<br/>One Nation gain · {@[4]}"}}
    option["series"].append(state)
    if selected_point is not None:
        option["series"].append(selection_ring(selected_point))
    return option


def district_bars(title, districts, left, limits, *, x_name, unit=""):
    option = chart_frame(title, {"left": left, "right": 27, "top": 76, "bottom": 47})
    option["legend"] = legend()
    option["yAxis"] = category_axis(districts, inverse=True)
    option["xAxis"] = axis(x_name, *limits, "bottom", unit, primary=True)
    option["tooltip"]["formatter"] = "<b>{@[0]}</b><br/>{a} · {@[2]}"
    option["series"] = []
    return option


def grouped_bar(name, data, color):
    return {"name": name, "type": "bar", "data": data, "encode": {"x": 1, "y": 0},
            "itemStyle": {"color": color}, "barMaxWidth": 12}


def seat_change_chart(seats, selected):
    examples = list(CASE_DISTRICTS)
    if selected is not None and selected not in examples:
        examples.append(selected)
    cases = seats.set_index("district").loc[examples]
    option = district_bars("Different local paths", cases.index, 103, (-40, 50, 10),
                           x_name="Change in first preferences (pp)")
    fields = {"Labor": "labor_swing_pp", **GAIN_FIELDS}
    colors = {"Labor": PARTY_COLORS["Labor"], **GAIN_COLORS}
    for party in fields:
        data = [[seat, float(value), f"{value:+.1f} pp"] for seat, value in cases[fields[party]].items()]
        option["series"].append(grouped_bar(party, data, colors[party]))
    return option


def density_gain_chart(seats):
    labels = ["Under 100", "100–999", "1,000–2,999", "3,000+"]
    density = pd.cut(seats.density, bins=(0, 100, 1000, 3000, float("inf")), labels=labels, right=False)
    option = chart_frame("One Nation gains by density", {"left": 53, "right": 24, "top": 76, "bottom": 54})
    option["xAxis"] = category_axis(labels)
    option["xAxis"].update(name="People per km² in 2021", nameLocation="middle", nameGap=29,
                           nameTextStyle={"color": MUTED, "fontSize": 10.5})
    option["yAxis"] = axis("One Nation gain (pp)", 0, 50, 10, "left", "", primary=True)
    option["tooltip"]["formatter"] = (
        "<b>{b}</b><br/>Low · {@[0]} pp<br/>First quartile · {@[1]} pp<br/>Median · {@[2]} pp"
        "<br/>Third quartile · {@[3]} pp<br/>High · {@[4]} pp"
    )
    boxes = []
    for label, group in seats.groupby(density, observed=True):
        five = group.one_nation_swing_pp.quantile([0, .25, .5, .75, 1]).round(1).tolist()
        boxes.append({"name": f"{label} people per km² · {len(group)} districts", "value": five})
    option["series"] = [{"type": "boxplot", "data": boxes, "boxWidth": [16, 50],
                         "itemStyle": {"color": "#F5E7DB", "borderColor": GAIN_COLORS["One Nation"], "borderWidth": 1.5}}]
    return option


def winner_change_chart(seats):
    old = ["Labor", "Liberal", "Nationals", "Greens"]
    new = ["Coalition", "Labor", "Greens", "One Nation", "In doubt"]
    proposals = seats.winner_party_2026.replace({"Liberal": "Coalition", "Nationals": "Coalition"})
    shifts = pd.crosstab(seats.winner_party_2022, proposals).reindex(index=old, columns=new, fill_value=0)
    option = district_bars("2022 winners and 2026 projections", old, 75, (0, 60, 10),
                           x_name="Districts grouped by their 2022 winner")
    colors = {**PARTY_COLORS, "Coalition": GAIN_COLORS["Coalition"], "In doubt": "#64727C"}
    for party in new:
        counts = [[district, int(n), str(n) if n else ""] for district, n in shifts[party].items()]
        series = grouped_bar(party, counts, colors[party])
        series.update(stack="seats", barMaxWidth=20, label={"show": True, "position": "inside",
                      "color": "#FFFFFF", "fontSize": 10, "formatter": "{@[2]}"})
        option["series"].append(series)
    return option


def preferences_chart(preferences):
    option = district_bars("Matched preference batches", preferences.district, 96, (0, 1200, 300),
                           x_name="Ballots in the matched subset")
    option["tooltip"]["formatter"] += "<br/>{@[3]} matched formal ballots<br/>{@[4]} of counted primaries"
    for name, field, color in [
        ("Minimum One Nation transfers", "minimum_on_votes_to_leader", GAIN_COLORS["One Nation"]),
        ("Coalition lead above half", "coalition_votes_above_half", GAIN_COLORS["Coalition"]),
    ]:
        items = [[seat.district, getattr(seat, field), f"{getattr(seat, field):,.0f}",
                  f"{seat.counted_matched_formal:,}", f"{seat.share_of_1525_primary_pct:.0f}%"]
                 for seat in preferences.itertuples(index=False)]
        option["series"].append(grouped_bar(name, items, color))
    return option
