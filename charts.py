"""Shared Apache ECharts options and the three plots in each cluster row."""

INK = "#27333B"
MUTED = "#51616D"
GRID = "#E4E9EC"
BACKGROUND_DOT = "#B9C2C8"
CHART_HEIGHT = 320
CLUSTER_COLORS = {
    "Sparse regional seats": "#A05A1C",
    "Conservative gains": "#315FAB",
    "Conservative holds": "#7D5897",
    "Progressive holds": "#237B68",
    "Close races": "#566D7A",
}
EVIDENCE_AXES = {
    "density": ("People per km² (log scale)", 1, 10000, None, "", "Population density", ",.0f", " people/km²"),
    "relative_income": ("Household income (% of Vic. median)", 60, 140, 20, "%", "Household income", ".0f", "% of Vic. median"),
    "renters": ("Renting households", 0, 80, 20, "%", "Renting households", ".1f", "%"),
    "rent_to_income": ("Rent-to-income proxy", 15, 30, 5, "%", "Median rent relative to median income", ".1f", "%"),
    "one_nation_swing_pp": ("One Nation gain (pp)", 0, 50, 10, "", "One Nation swing", "+.1f", " pp"),
    "coalition_swing_pp": ("Coalition swing (pp)", -30, 20, 10, "", "Coalition swing", "+.1f", " pp"),
    "predicted_labor_loss_pp": ("Baseline Labor loss (pp)", 0, 35, 5, "", "Predicted Labor loss", ".1f", " pp"),
    "labor_loss_pp": ("Observed Labor loss (pp)", 0, 35, 5, "", "Observed Labor loss", ".1f", " pp"),
    "predicted_left_swing_pp": ("Baseline Greens–Socialist swing (pp)", -5, 15, 5, "", "Predicted Greens–Socialist swing", "+.1f", " pp"),
    "greens_socialists_swing_pp": ("Observed Greens–Socialist swing (pp)", -5, 15, 5, "", "Observed Greens–Socialist swing", "+.1f", " pp"),
}


def chart_frame(title, grid):
    return {
        "animation": False,
        "backgroundColor": "#FFFFFF",
        "textStyle": {"fontFamily": "system-ui, sans-serif", "color": INK},
        "title": {
            "text": title, "left": "center", "top": 5, "padding": 0,
            "textStyle": {"fontFamily": "Georgia, serif", "fontSize": 19,
                          "fontWeight": "normal", "color": INK},
        },
        "grid": grid,
        "tooltip": {
            "trigger": "item", "confine": True, "borderColor": GRID,
            "backgroundColor": "#FFFFFF", "padding": [8, 10],
            "textStyle": {"color": INK, "fontSize": 11},
        },
    }


def axis(name, low, high, step, position, unit, *, primary, inverse=False):
    horizontal = position in ("top", "bottom")
    return {
        "type": "value", "position": position, "min": low, "max": high,
        "interval": step, "inverse": inverse,
        "name": name, "nameLocation": "middle", "nameGap": 25 if horizontal else 32,
        "nameTextStyle": {"color": MUTED, "fontSize": 10.5},
        "axisLabel": {"formatter": "{value}" + unit, "fontSize": 9,
                      "color": MUTED, "margin": 4, "hideOverlap": True},
        "axisLine": {"show": True, "onZero": False, "lineStyle": {"color": "#ACB7BE"}},
        "axisTick": {"show": True, "length": 3, "lineStyle": {"color": "#ACB7BE"}},
        "splitLine": {"show": primary, "lineStyle": {"color": GRID}},
    }


def winner_label(row):
    party = row.winner_party_2026
    return party if party == "In doubt" else f"{party} ({row.winner_status_2026.lower()})"


def district_point(row, x, y, swing):
    xval, yval = getattr(row, x), getattr(row, y)
    if swing:
        labels = [f"{xval:+.1f} pp", f"{-xval:+.1f} pp",
                  f"{yval:+.1f} pp", f"{-yval:+.1f} pp"]
    else:
        labels = [f"{xval:.1f}%", f"{100 - xval:.1f}%",
                  f"{yval:.1f}%", f"{100 - yval:.1f}%"]
    return [xval, yval, row.district, row.cluster, *labels,
            row.winner_party_2022, winner_label(row)]


def point_series(name, points, color, *, muted=False):
    return {
        "type": "scatter", "encode": {"x": 0, "y": 1}, "name": name, "data": points,
        "symbolSize": 7 if muted else 9,
        "itemStyle": {"color": color, "opacity": .56 if muted else 1,
                      "borderColor": "#FFFFFF", "borderWidth": 0 if muted else .75},
        "emphasis": {"scale": 1.25}, "z": 2 if muted else 4,
    }


def selection_ring(point):
    return {
        "type": "scatter", "encode": {"x": 0, "y": 1}, "name": "Selected electorate", "data": [point],
        "symbolSize": 16, "silent": True, "tooltip": {"show": False}, "z": 5,
        "itemStyle": {"color": "transparent", "borderColor": INK, "borderWidth": 1.5},
    }


def cluster_points(points, cluster, selected, reference=None):
    highlight = [p for p in points if p[3] == cluster]
    other = [p for p in points if p[3] != cluster]
    background = point_series("Other districts", other, BACKGROUND_DOT, muted=True)
    if reference is not None:
        background["markLine"] = {
            "silent": True, "symbol": "none", "label": {"show": False},
            "lineStyle": {"color": "#99A8B3", "width": 1, "type": "solid"},
            "data": [{"xAxis": reference}, {"yAxis": reference}],
        }
    series = [background, point_series(cluster, highlight, CLUSTER_COLORS[cluster])]
    selected_point = next((p for p in highlight if p[2] == selected), None)
    if selected_point is not None:
        series.append(selection_ring(selected_point))
    return series


def scatter_chart(seats, cluster, selected, *, swing=False):
    if swing:
        title = "Swing since 2022"
        x, y = "conservative_swing_pp", "major_swing_pp"
        x_bounds, y_bounds, step, unit, reference = (-10, 40), (-40, 10), 10, "", 0
        short = " swing"
    else:
        title = "2026 vote shares"
        x, y = "conservative_pct_2026", "major_pct_2026"
        x_bounds = y_bounds = (0, 100)
        step, unit, reference, short = 25, "%", 50, ""

    option = chart_frame(title, {"left": 50, "right": 50, "top": 76, "bottom": 49})
    option["xAxis"] = [
        axis("Conservative" + short + " →", *x_bounds, step, "bottom", unit, primary=True),
        axis("← Progressive" + short, -x_bounds[1] if swing else 0,
             -x_bounds[0] if swing else 100, step, "top", unit, primary=False, inverse=True),
    ]
    option["yAxis"] = [
        axis("Major" + short + " ↓", *y_bounds, step, "left", unit, primary=True, inverse=True),
        axis("Minor + independent" + short + " ↑", -y_bounds[1] if swing else 0,
             -y_bounds[0] if swing else 100, step, "right", unit, primary=False),
    ]
    option["tooltip"]["formatter"] = (
        "<b>{@[2]}</b><br/>{@[3]}<br/>"
        "Conservative {@[4]} · Progressive {@[5]}<br/>"
        "Major {@[6]} · Minor + independent {@[7]}<br/>"
        "2022 winner: {@[8]}<br/>2026 ABC: {@[9]}"
    )
    points = [district_point(row, x, y, swing) for row in seats.itertuples(index=False)]
    option["series"] = cluster_points(points, cluster, selected, reference)
    return option


def evidence_chart(seats, cluster, selected, title, x, y):
    option = chart_frame(title, {"left": 50, "right": 50, "top": 76, "bottom": 49})
    points = [[getattr(row, x), getattr(row, y), row.district, row.cluster, row.largest_gain]
              for row in seats.itertuples(index=False)]
    for field, position, axis_key in [(x, "bottom", "xAxis"), (y, "left", "yAxis")]:
        name, low, high, step, unit, tooltip_name, precision, suffix = EVIDENCE_AXES[field]
        config = axis(name, low, high, step, position, unit, primary=True)
        if step is None:
            config.update(type="log", logBase=10)
            del config["interval"]
        option[axis_key] = config
        coordinate = 0 if position == "bottom" else 1
        for point in points:
            point.append(f"{tooltip_name} · {point[coordinate]:{precision}}{suffix}")
    option["tooltip"]["formatter"] = (
        "<b>{@[2]}</b><br/>{@[3]}<br/>{@[5]}<br/>{@[6]}<br/>Largest gain · {@[4]}"
    )
    option["series"] = cluster_points(points, cluster, selected)
    if x.startswith("predicted_"):
        _, low, high, *_ = EVIDENCE_AXES[x]
        option["series"][0]["markLine"] = {
            "silent": True, "symbol": "none", "label": {"show": False},
            "lineStyle": {"color": "#8FA0AB", "type": "dashed"},
            "data": [[{"coord": [low, low]}, {"coord": [high, high]}]],
        }
    return option
