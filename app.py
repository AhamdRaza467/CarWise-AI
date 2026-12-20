"""CarWise AI — market analytics, price estimates and buyer tools."""

from base64 import b64encode
from datetime import date, datetime
from html import escape
from uuid import uuid4

import plotly.graph_objects as go
import streamlit as st

import history
from car_data import (
    CSV_PATH, DATA_DATE, DROPDOWNS, FEATURES, PROJECT_DIR, get_options, load_data, mileage_range,
)
from predict import load_model, predict_price
from rules import (
    FILTERS, PAGE_SIZE, compare_prices, evaluate_deal, find_cars, listing_page, positive_pkr, whole_number,
)

ASSETS = PROJECT_DIR / "assets"
MONTH = date.fromisoformat(DATA_DATE).strftime("%B %Y")
GREEN, PETROL = "#006951", "#102F36"
LABELS = {
    "brand": "Brand", "model": "Model", "year": "Manufacturing year",
    "engine_cc": "Engine capacity", "fuel_type": "Fuel type", "transmission": "Transmission",
}
state = st.session_state


@st.cache_data(show_spinner=False)
def cached_listings(file_signature):
    """Reuse the cleaned rows until the source file changes."""
    return load_data()


def icon(name):
    return f'<span class="symbol" aria-hidden="true">{name}</span>'


def sidebar(pages):
    logo = b64encode((ASSETS / "logo.svg").read_bytes()).decode()
    car = b64encode((ASSETS / "car.svg").read_bytes()).decode()
    with st.sidebar:
        st.html(f"""
            <div class="brand">
              <img alt="" width="38" src="data:image/svg+xml;base64,{logo}">
              <div>CarWise <span>AI</span></div>
            </div>
            <div class="eyebrow">Workspace</div>""")
        symbols = ["dashboard", "directions_car", "price_check", "manage_search", "compare_arrows", "history"]
        for page, symbol in zip(pages, symbols):
            key = "selected" if page.url_path == current.url_path else "nav_" + symbol
            with st.container(key=key):
                st.page_link(page, icon=f":material/{symbol}:", width="stretch")
        st.html(f"""
            <div class="side-foot">
              <img alt="" src="data:image/svg+xml;base64,{car}">
              <div class="location">{icon("location_on")} Pakistan</div>
              <span>{MONTH} listings</span>
            </div>""")


def heading(title, text):
    st.html(f'<div class="title"><h1>{title}</h1><p>{text}</p></div>')


def metric(label, value, note, symbol):
    return f"""<div class="stat">
        <div class="stat-label">{label}{icon(symbol)}</div>
        <strong>{value}</strong><span class="note">{note}</span></div>"""


def market_stats(cars):
    prices = cars.price_pkr
    low, median, high = prices.min(), prices.median(), prices.max()
    years = sorted(cars.year.unique())
    period = str(years[0]) if len(years) == 1 else f"{years[0]} – {years[-1]}"
    brands = cars.brand.nunique()
    stats = [
        metric("Eligible listings", f"{len(cars):,}", f"{brands} brand" + ("s" if brands > 1 else ""), "directions_car"),
        metric("Supported models", cars.model.nunique(), f"Model year{'s' if len(years) > 1 else ''} {period}", "category"),
        metric("Median asking price", f"{median/1e5:,.2f} <small>lakh</small>",
               f"PKR {median:,.0f}", "payments"),
        metric("Price range", f"{low/1e5:,.2f} – {high/1e5:,.2f} <small>lakh</small>",
               f"PKR {low:,} – {high:,}", "swap_vert"),
    ]
    st.html('<div class="stats">' + "".join(stats) + "</div>")


def chart(fig, title, subtitle, key, height=220):
    """Use a consistent interactive chart style and keep the units visible."""
    fig.update_layout(
        height=height, margin=dict(t=12, b=8, l=8, r=20),
        paper_bgcolor="white", plot_bgcolor="white",
        font=dict(family="Source Sans, Segoe UI, sans-serif", color="#506870", size=13),
        hoverlabel=dict(bgcolor=PETROL, font_color="white", bordercolor=PETROL),
        showlegend=key == "gear_chart", dragmode="zoom",
    )
    fig.update_xaxes(showgrid=False, automargin=True, zeroline=False)
    fig.update_yaxes(gridcolor="#E4ECEE", automargin=True, zeroline=False)
    with st.container(border=True, key=key):
        st.html(f"<h3>{title}</h3><p>{subtitle}</p>")
        st.plotly_chart(fig, theme=None, width="stretch", alt=title,
                        config={"displaylogo": False, "displayModeBar": False,
                                "doubleClick": "reset", "responsive": True})


def market_charts(cars):
    left, right = st.columns([1.25, 1])
    with left:
        yearly = cars.groupby("year").price_pkr.median()
        trend = go.Figure(go.Scatter(
            x=yearly.index, y=yearly / 1e5, customdata=yearly,
            mode="lines+markers", line=dict(color=GREEN, width=3),
            marker=dict(size=7, color="white", line=dict(color=GREEN, width=2)),
            fill="tozeroy", cliponaxis=False,
            fillgradient=dict(type="vertical", colorscale=[
                [0, "rgba(52,188,142,0.02)"], [1, "rgba(52,188,142,0.28)"]]),
            hovertemplate="Year %{x}<br>Median PKR %{customdata:,.0f}<extra></extra>",
        ))
        trend.update_xaxes(tickmode="array", tickvals=yearly.index[::4],
                           tickformat="d", ticklabelstandoff=6)
        trend.update_yaxes(range=[max(0, yearly.min()/1e5 - 5), yearly.max()/1e5 + 5])
        if len(yearly) == 1:
            trend.update_traces(mode="markers+text", texttemplate="%{y:.2f} lakh",
                                textposition="top center", marker_size=11)
        chart(trend, "Median price by model year", "Asking price in lakh PKR", "trend")

    with right:
        brands = cars.groupby("brand").price_pkr.mean().sort_values()
        bars = go.Figure(go.Bar(
            x=brands / 1e5, y=brands.index, orientation="h", width=0.14*len(brands),
            marker=dict(color=[GREEN, "#159474", "#47B99B"][:len(brands)][::-1],
                        cornerradius=6), customdata=brands,
            texttemplate="%{x:.2f}", textposition="outside", textfont=dict(size=15, color=PETROL),
            hovertemplate="%{y}<br>Average PKR %{customdata:,.0f}<extra></extra>",
        ))
        bars.update_xaxes(range=[0, brands.max()/1e5*1.4], visible=False)
        bars.update_yaxes(showgrid=False, tickfont=dict(color=PETROL, size=14), ticksuffix="  ")
        chart(bars, "Average price by brand", "Asking price in lakh PKR", "brand_chart")

    left, right = st.columns([1.25, 1])
    with left:
        mileage = go.Figure(go.Scattergl(
            x=cars.mileage_km, y=cars.price_pkr / 1e5, mode="markers",
            text=cars.brand + " " + cars.model + " · " + cars.year.astype(str),
            customdata=cars.price_pkr, marker=dict(size=6, color=GREEN, opacity=0.48),
            hovertemplate="%{text}<br>%{x:,} km · PKR %{customdata:,}<extra></extra>",
        ))
        mileage.update_xaxes(title_text="Mileage (km)", tickformat="~s")
        chart(mileage, "Mileage vs. price", "Asking price in lakh PKR", "mileage_chart")
    with right:
        counts = cars.transmission.value_counts()
        donut = go.Figure(go.Pie(
            labels=counts.index, values=counts, hole=0.7, sort=False, textinfo="none",
            marker=dict(colors=[GREEN if name == "Automatic" else "#6ACDA8" for name in counts.index],
                        line=dict(color="white", width=3)),
            hovertemplate="%{label}<br>%{value:,} listings · %{percent}<extra></extra>",
        ))
        donut.add_annotation(text=f"<b>{len(cars):,}</b><br>listings", showarrow=False,
                             font=dict(size=16, color=PETROL))
        donut.update_layout(legend=dict(orientation="h", x=0.5, xanchor="center", y=-0.02))
        chart(donut, "Transmission mix", "Listings by transmission type", "gear_chart")


def performance(bundle):
    st.html('<div class="section"><h2>AI model performance</h2>'
            '<p>Results from the full test set stay fixed when you filter the market.</p></div>')
    if bundle is None:
        model_warning()
        return
    scores = bundle["metrics"]
    counts = bundle["metadata"]["counts"]
    points = bundle["test_results"]
    left, right = st.columns([1, 1.25])
    with left:
        stats = [
            metric("Average error", f"{scores['mae_pkr']/1e5:.2f} <small>lakh</small>",
                   f"MAE · PKR {scores['mae_pkr']:,.0f}", "straighten"),
            metric("R² score", f"{scores['r2']:.3f}", "Variation explained", "query_stats"),
            metric("Baseline error", f"{scores['median_baseline_mae_pkr']/1e5:.2f} <small>lakh</small>",
                   f"Median · PKR {scores['median_baseline_mae_pkr']:,.0f}", "balance"),
            metric("Dataset split", f"{counts['train']:,} / {counts['test']:,}", "Training / test rows", "splitscreen"),
        ]
        st.html('<div class="stats performance">' + "".join(stats) + "</div>")
    with right:
        fig = go.Figure(go.Scatter(
            x=points.actual_pkr / 1e5, y=points.predicted_pkr / 1e5, mode="markers",
            marker=dict(color=GREEN, opacity=0.48, size=6),
            hovertemplate="Listed %{x:.2f} lakh<br>Predicted %{y:.2f} lakh<extra></extra>",
        ))
        end = points.max().max() / 1e5
        fig.add_shape(type="line", x0=0, x1=end, y0=0, y1=end,
                      line=dict(dash="dot", color=PETROL))
        fig.update_xaxes(title_text="Listed (lakh PKR)")
        fig.update_yaxes(title_text="Predicted (lakh PKR)")
        chart(fig, "Actual vs. predicted prices", "The dotted line marks an exact match.", "test_chart", 210)


def reset_filters():
    state.market_brand = "All brands"
    state.market_year = "All years"


def dashboard():
    with st.container(key="topline", horizontal=True, vertical_alignment="center"):
        with st.container(width="stretch"):
            heading("Market overview", f"Used car asking prices in Pakistan · {MONTH}")
        st.page_link(predict_page, label="Estimate Price", icon=":material/arrow_forward:",
                     icon_position="right")

    with st.container(horizontal=True, vertical_alignment="center", key="filters"):
        brand = st.selectbox("Brand filter", ["All brands"] + get_options(cars, "brand"),
                             key="market_brand", icon=":material/directions_car:",
                             label_visibility="collapsed", persist_state="session", width=180)
        year = st.selectbox("Year filter", ["All years"] + sorted(cars.year.unique(), reverse=True),
                            key="market_year", icon=":material/calendar_today:",
                            label_visibility="collapsed", persist_state="session", width=180)
        st.button("Reset filters", icon=":material/restart_alt:", on_click=reset_filters)

    filtered = cars
    if brand != "All brands":
        filtered = filtered[filtered.brand == brand]
    if year != "All years":
        filtered = filtered[filtered.year == year]
    if filtered.empty:
        st.info("No listings match these filters. Try another brand or year, or reset the filters.")
    else:
        market_stats(filtered)
        market_charts(filtered)
    performance(model)
    st.caption("Source · PakWheels listings collected by Danish Javaid Meo. Asking prices may differ from sale prices.")


def clear_deal():
    state.pop("deal_save", None)
    state.pop("deal", None)
    state.pop("deal_error", None)


def clear_result(prefix=""):
    state.pop(prefix + "prediction", None)
    state.pop(prefix + "input_error", None)
    if not prefix:
        state.pop("estimate_save", None)
        state.pop("reused", None)
        clear_deal()


def change_car(prefix):
    # A seller's price belongs only to the vehicle it came with.
    clear_result(prefix)
    state[prefix + "demand"] = ""


def reset_car(prefix=""):
    for field in DROPDOWNS:
        state[prefix + field] = None
    state[prefix + "mileage"] = ""
    change_car(prefix)


def model_warning():
    st.warning(model_error)
    st.button("Retry", icon=":material/refresh:")


def start_estimate(prefix):
    clear_result(prefix)
    state[prefix + "estimating"] = True


def car_inputs(prefix="", slot=""):
    """Predict Price and slots A and B share the same dependent vehicle fields."""
    selections = {}
    for index, field in enumerate(DROPDOWNS):
        if index % 2 == 0:
            columns = st.columns(2)
        choices = get_options(cars, field, selections)
        key = prefix + field
        if state.get(key) not in choices:
            state[key] = None
        with columns[index % 2]:
            selections[field] = st.selectbox(
                LABELS[field], choices, index=None, key=key, disabled=not choices,
                placeholder="Select", on_change=change_car, args=(prefix,),
                format_func=format_engine if field == "engine_cc" else str,
                persist_state="session",
            )

    mileage = st.text_input("Mileage (km)", key=prefix + "mileage", placeholder="Enter kilometres driven",
                            icon=":material/speed:", live="0ms", on_change=change_car, args=(prefix,),
                            persist_state="session")
    if selections["model"]:
        low, high = mileage_range(cars, selections["model"])
        st.caption(f"Recorded range for {selections['model']} · {low:,} to {high:,} km")
    else:
        st.caption("Choose a model to see its mileage range.")

    submit = st.empty()
    if state.pop(prefix + "estimating", False) and model is not None:
        submit.button("Estimating...", key=prefix + "busy", type="primary", width="stretch", disabled=True)
        with st.spinner("Estimating the asking price…"):
            try:
                for field, choice in selections.items():
                    if choice is None:
                        raise ValueError(f"Choose the {LABELS[field].lower()} to continue.")
                km = whole_number(mileage, "Enter mileage as a whole number of kilometres.")
                car = dict(selections, mileage_km=km)
                state[prefix + "prediction"] = (car, predict_price(car, cars))
            except (ValueError, OSError) as error:
                state[prefix + "input_error"] = str(error)
        # Only a completed comparison needs to redraw a panel above this form.
        if slot and prefix + "prediction" in state:
            st.rerun()
    submit.button(f"Estimate {slot}" if slot else "Estimate Price", key=prefix + "submit",
                  type="primary", icon=":material/auto_awesome:", width="stretch",
                  on_click=start_estimate, args=(prefix,), disabled=model is None)
    if prefix + "input_error" in state:
        st.error(state[prefix + "input_error"])


def save_control():
    """An estimate and its checked offer can each be saved once, from either screen."""
    car, result = state.prediction
    deal = state.get("deal")
    key = "deal_save" if deal else "estimate_save"
    if key not in state:
        state[key] = {"id": uuid4().hex, "saved": False}
    attempt = state[key]
    unchecked = current == deal_page and state.get("demand", "").strip() and not deal
    if unchecked:
        st.caption("Check the demand first, or clear it to save just the estimate.")
        return
    if deal and current == predict_page:
        st.caption(f"Includes the checked demand of PKR {deal['demand_pkr']:,}.")

    label = "Retry" if attempt.get("error") else "Save Prediction"
    if st.button(label, key="save_" + attempt["id"], disabled=attempt["saved"],
                 icon=":material/bookmark:", width="stretch"):
        try:
            history.save_prediction(attempt["id"], car, result, deal, cars=cars)
            attempt["saved"] = True
            attempt.pop("error", None)
        except (history.HistoryError, OSError, ValueError) as error:
            attempt["error"] = str(error)
        st.rerun()
    if attempt["saved"]:
        st.success("Prediction saved to History.")
    elif attempt.get("error"):
        st.error("Could not save. " + attempt["error"])


def car_form():
    with st.container(border=True, key="car_form"):
        with st.container(horizontal=True, vertical_alignment="center"):
            with st.container(width="stretch"):
                st.html("<h2>Car details</h2>")
            st.button("Reset", icon=":material/restart_alt:", on_click=reset_car)
        car_inputs()
        if "prediction" in state:
            save_control()
        elif state.get("reused"):
            st.caption("Loaded from History. Select Estimate Price to calculate a new result.")


def transfer(car, demand, slot="", *, estimate=True):
    """Copy vehicle fields into one independent draft. Price is never a model feature."""
    prefix = slot + "_" if slot else ""
    reset_car(prefix)
    inputs = {field: car[field] for field in FEATURES}
    for field in DROPDOWNS:
        state[prefix + field] = inputs[field]
    state[prefix + "mileage"] = f"{inputs['mileage_km']:,}"
    state[prefix + "demand"] = f"{demand:,}" if demand is not None else ""
    if not estimate:
        state.reused = True
    elif model is not None:
        try:
            state[prefix + "prediction"] = (inputs, predict_price(inputs, cars))
        except (ValueError, OSError) as error:
            state[prefix + "input_error"] = str(error)
    st.switch_page(compare_page if slot else predict_page)


def compare_buttons(car, demand, key):
    for slot in ("A", "B"):
        if st.button(f"Compare {slot}", icon=":material/add:", key=f"{key}_{slot}"):
            transfer(car, demand, slot)


def car_name(car):
    return escape(f"{car['year']} {car['brand']} {car['model']}")


def specs(car):
    return escape(f"{car['engine_cc']:,} cc · {car['fuel_type']} · {car['transmission']}")


def format_engine(cc):
    return f"{cc:,} cc"


def result_panel():
    if model is None:
        model_warning()
        return
    if "prediction" in state:
        car, result = state.prediction
        price = result["estimate_pkr"]
        content = f"""
            <div class="amount">PKR {price:,}</div>
            <div class="lakh">{price/1e5:,.2f} lakh</div>
            <hr><h2>{car_name(car)}</h2>
            <p>{specs(car)}</p><p>{car['mileage_km']:,} km driven</p>"""
    else:
        content = f"""<div class="awaiting">{icon("directions_car")}
            <h2>Your estimate will appear here</h2>
            <p>Enter your car details and select Estimate Price.</p></div>"""
    st.html(f"""<section class="estimate" aria-live="polite">
        <div class="eyebrow">{icon("auto_awesome")} Estimated asking price</div>
        {content}</section>""")
    if "prediction" in state:
        with st.container(horizontal=True, vertical_alignment="center", key="car_actions"):
            st.page_link(deal_page, label="Check Deal", icon=":material/price_check:")
            demand = optional_price(state.get("demand", ""))
            compare_buttons(car, demand, "prediction")
    error = model["metrics"]["mae_pkr"]
    tested = model["metadata"]["counts"]["test"]
    day = date.fromisoformat(model["metadata"]["dataset_date"])
    st.html(f"""<div class="explanation">
        <h3>{icon("info")} How close is the estimate?</h3>
        <p>Across {tested:,} test cars, the average error was <b>PKR {error:,.0f}</b>
        ({error / 1e5:.2f} lakh). Your estimate may be further off because of condition,
        trim, repairs or location.</p>
        <div class="source">{icon("calendar_today")} Listings from {day:%d %B %Y}</div>
        </div>""")


def prediction():
    heading("Predict price", f"Estimate an asking price from {MONTH} data.")
    left, right = st.columns([1.2, 1])
    with left:
        car_form()
    with right:
        result_panel()


def money_input(label, key, on_change=None):
    text = st.text_input(label, key=key, placeholder="Enter whole rupees",
                         icon=":material/payments:", live="0ms", on_change=on_change,
                         persist_state="session")
    return optional_price(text)


def optional_price(text):
    if text.strip():
        try:
            return positive_pkr(text)
        except ValueError:
            pass
    return None


def badge(deal):
    status = escape(deal["status"])
    style = status.partition(" ")[0].lower()
    return f'<span class="badge {style}">{status}</span>'


def gap_text(deal):
    gap = deal["gap_pkr"]
    return f"{'+' if gap >= 0 else '−'}PKR {abs(gap):,}"


def price_bars(estimate, demand):
    maximum = max(estimate, demand)
    bars = ""
    for label, price in [("AI estimate", estimate), ("Seller demand", demand)]:
        bars += f"""<div class="price-bar">
            <div>{label}<b>PKR {price:,} · {price/1e5:.2f} lakh</b></div>
            <div class="track"><div style="width:{100 * price / maximum:.4f}%"></div></div>
            </div>"""
    return bars


def caution():
    error = model["metrics"]["mae_pkr"]
    return (f"Average test error was PKR {error:,.0f} ({error/1e5:.2f} lakh). "
            f"Historical asking prices from {MONTH} cannot tell you a car’s condition. "
            "Check the trim, repairs and location separately.")


def check_deal():
    heading("Check deal", "Compare a seller’s asking price with your AI estimate.")
    if model is None:
        model_warning()
        return
    if "prediction" not in state:
        st.info("Estimate a car first. Its details and price will appear here.")
        st.page_link(predict_page, label="Predict Price", icon=":material/arrow_forward:")
        return
    car, result = state.prediction
    estimate = result["estimate_pkr"]
    left, right = st.columns([1, 1.15])
    with left, st.container(border=True, key="offer"):
        st.html(f"""<div class="kicker">{icon("directions_car")} Selected car</div>
            <h2>{car_name(car)}</h2><p>{specs(car)} · {car['mileage_km']:,} km</p>""")
        st.page_link(predict_page, label="Edit car", icon=":material/edit:")
        st.html(f"""<div class="inline-price"><span>AI estimate</span>
            <b>PKR {estimate:,}</b><span>{estimate/1e5:.2f} lakh</span></div>""")
        demand = money_input("Seller demand (PKR)", "demand", clear_deal)
        st.caption(f"{demand/1e5:,.2f} lakh" if demand else "Use the seller’s full asking price.")
        if st.button("Check Deal", icon=":material/price_check:", type="primary", width="stretch"):
            try:
                state.deal = evaluate_deal(estimate, state.demand)
            except ValueError as error:
                state.deal_error = str(error)
        if "deal_error" in state:
            st.error(state.deal_error)
        save_control()
    with right:
        deal = state.get("deal")
        if deal:
            st.html(f"""<section class="estimate deal-result" aria-live="polite">
                <div class="spread"><div class="eyebrow">Price gap</div>{badge(deal)}</div>
                <div class="amount">{gap_text(deal)}</div>
                <div class="lakh">{deal['gap_pkr']/1e5:+.2f} lakh · {deal['gap_percent']:+.2f}%</div>
                {price_bars(estimate, deal['demand_pkr'])}</section>""")
        else:
            st.html(f"""<section class="estimate"><div class="awaiting">{icon("price_check")}
                <h2>How does the offer compare?</h2>
                <p>Enter the demand and select Check Deal to see the price gap.</p>
                </div></section>""")
        st.html(f"""<div class="explanation"><h3>{icon("info")} Reading the gap</h3>
            <p>A gap within ±5% counts as near, including both limits. The rule uses the exact gap before rounding. {caution()}</p></div>""")
        with st.container(horizontal=True):
            compare_buttons(car, demand, "deal")


def restart_search():
    state.search_page = 1
    state.search_active = False


def reset_search():
    restart_search()
    state.budget = ""
    for field in FILTERS:
        state["filter_" + field] = None


def move_page(step):
    state.search_page += step


def listing_card(index, car):
    price = car["price_pkr"]
    with st.container(key=f"listing_{index}", border=True):
        info, amount, actions = st.columns([1.5, .75, 1.7], vertical_alignment="center")
        with info:
            st.html(f"""<h3>{car_name(car)}</h3><p>{car['mileage_km']:,} km · {specs(car)}</p>""")
        with amount:
            st.html(f"""<div class="listed"><b>PKR {price:,}</b><p>{price/1e5:.2f} lakh</p></div>""")
        with actions, st.container(horizontal=True, vertical_alignment="center"):
            if st.button("Predict Price", key=f"open_{index}", icon=":material/arrow_outward:"):
                transfer(car, price)
            compare_buttons(car, price, f"send_{index}")


def find_screen():
    with st.container(horizontal=True, vertical_alignment="center", key="topline"):
        with st.container(width="stretch"):
            heading("Find cars", f"Historical listings · {MONTH} asking prices")
        amount = optional_price(state.get("budget", ""))
        if amount:
            st.html(f'<div class="budget-value">{icon("payments")} Budget · {amount/1e5:,.2f} lakh</div>',
                    width="content")
    state.setdefault("search_page", 1)
    filters = {}
    with st.container(border=True, key="search_panel"):
        first = st.columns([1.25, 1, 1, .7], vertical_alignment="bottom")
        with first[0]:
            budget = money_input("Maximum budget (PKR)", "budget", restart_search)
        second = st.columns([1.25, 1, 1, .7], vertical_alignment="bottom")
        with first[3]:
            st.button("Reset", icon=":material/restart_alt:", on_click=reset_search, width="stretch")
        positions = [first[1], first[2], second[0], second[1], second[2]]
        for field, column in zip(FILTERS, positions):
            choices = cars
            if field == "model" and filters["brand"]:
                choices = cars[cars.brand == filters["brand"]]
            options = sorted(choices[field].unique().tolist())
            key = "filter_" + field
            if state.get(key) not in options:
                state[key] = None
            with column:
                filters[field] = st.selectbox(
                    LABELS[field], options, key=key, index=None, placeholder="Any",
                    format_func=format_engine if field == "engine_cc" else str,
                    on_change=restart_search, persist_state="session")
        with second[3]:
            if st.button("Search", type="primary", icon=":material/search:", width="stretch"):
                state.search_active = True
                state.search_page = 1

    if not state.get("search_active"):
        st.info("Enter a budget and select Search. All vehicle filters are optional.")
        return
    if budget is None:
        st.error("Enter a positive whole amount in PKR.")
        return
    matches = find_cars(cars, budget, **filters)
    if matches.empty:
        st.info("0 matches. Raise the budget or remove a filter and search again.")
        return
    # A restored CSV can have fewer pages than the previous search.
    if state.search_page > 1 and (state.search_page - 1) * PAGE_SIZE >= len(matches):
        state.search_page = 1
    listings, pages = listing_page(matches, state.search_page)
    with st.container(horizontal=True, vertical_alignment="center", key="pager"):
        with st.container(width="stretch"):
            label = "match" if len(matches) == 1 else "matches"
            st.html(f"<h2>{len(matches):,} {label}</h2>"
                    "<p>Highest listed price first, then lowest mileage, newest year, brand, model and file order.</p>")
        if pages > 1:
            st.button("Previous", icon=":material/chevron_left:", disabled=state.search_page == 1,
                      on_click=move_page, args=(-1,))
            st.selectbox("Results page", range(1, pages + 1), key="search_page",
                         format_func=lambda n: f"{n} of {pages}", width=116,
                         persist_state="session", label_visibility="collapsed")
            st.button("Next", icon=":material/chevron_right:", icon_position="right",
                      disabled=state.search_page == pages, on_click=move_page, args=(1,))
    for index, car in listings.iterrows():
        listing_card(index, car)


def reset_both():
    reset_car("A_")
    reset_car("B_")


def spec_rows(car, other):
    rows = ""
    labels = {**LABELS, "mileage_km": "Mileage"}
    for field, label in labels.items():
        value = car[field]
        if field == "engine_cc":
            value = format_engine(value)
        elif field == "mileage_km":
            value = f"{value:,} km"
        highlight = "different" if other and car[field] != other[field] else ""
        rows += f'<div class="{highlight}"><span>{label}</span><b>{escape(str(value))}</b></div>'
    return f'<div class="specs">{rows}</div>'


def compare_panel(slot, other):
    prefix = slot + "_"
    saved = state.get(prefix + "prediction")
    with st.container(border=True, key="slot_" + slot):
        with st.container(horizontal=True, vertical_alignment="center"):
            with st.container(width="stretch"):
                st.html(f'<h2 class="slot-title"><span>{icon("directions_car")}</span> Car {slot}</h2>')
            if saved:
                st.button(f"Replace {slot}", on_click=clear_result, args=(prefix,), icon=":material/edit:")
            st.button(f"Reset {slot}", icon=":material/restart_alt:", on_click=reset_car, args=(prefix,))
        if not saved:
            car_inputs(prefix, slot)
        else:
            car, result = saved
            price = result["estimate_pkr"]
            st.html(f"""<div class="slot-price"><div>{car_name(car)}</div>
                <div><b>PKR {price:,}</b><span>{price/1e5:.2f} lakh estimate</span></div></div>
                {spec_rows(car, other[0] if other else None)}""")
        key = prefix + "demand"
        demand = money_input(f"Seller demand {slot} (PKR, optional)", key)
        if state[key].strip() and demand is None:
            st.error("Enter a positive whole amount in PKR or leave it blank.")
        elif saved and demand:
            deal = evaluate_deal(price, demand)
            st.html(f"""<div class="spread slot-gap"><div><b>{gap_text(deal)} · {deal['gap_percent']:+.2f}%</b>
                <p>Demand {demand/1e5:.2f} lakh</p></div>{badge(deal)}</div>""")
        return demand


def compare_screen():
    with st.container(horizontal=True, vertical_alignment="center", key="topline"):
        with st.container(width="stretch"):
            heading("Compare cars", "Enter each car below or send a listing to A or B. Seller prices are optional.")
        st.page_link(find_page, label="Find Cars", icon=":material/search:")
        st.button("Reset both", icon=":material/restart_alt:", on_click=reset_both)
    if model is None:
        model_warning()
        return
    a, b = state.get("A_prediction"), state.get("B_prediction")
    summary = st.empty()
    left, right = st.columns(2)
    with left:
        demand_a = compare_panel("A", b)
    with right:
        demand_b = compare_panel("B", a)
    if a and b:
        comparison = compare_prices(a[1]["estimate_pkr"], b[1]["estimate_pkr"], demand_a, demand_b)
        difference = comparison["difference_pkr"]
        lower = comparison["lower_gap"]
        if lower == "Tie":
            message = "Tie · Both percentage gaps match to two decimals."
        elif lower:
            gap = comparison[lower]["gap_percent"]
            message = f"Car {lower} has the lower percentage gap ({gap:+.2f}%)."
        else:
            message = "Enter both demands to compare percentage gaps."
        summary.html(f"""<section class="compare-total" aria-live="polite">
            <div>Estimated price difference<b>PKR {difference:,} · {difference/1e5:.2f} lakh</b></div>
            <div><b>{message}</b><span>Shaded rows show different specifications.</span></div>
            </section>""")
    st.caption(caution() + " A smaller gap alone cannot establish which car is better.")


def saved_time(record):
    saved = datetime.fromisoformat(record["saved_at"]).astimezone()
    return saved.strftime("%d %b %Y · %H:%M:%S %Z")


def select_history(detail_id=None, delete_id=None):
    state.detail_id = detail_id
    state.delete_id = delete_id
    state.pop("delete_error", None)


def history_actions(record, details=False):
    record_id = record["id"]
    detail_id = record_id if details else None
    if state.get("delete_id") == record_id:
        st.html(f"""<div class="delete-notice"><b>Delete {car_name(record)}?</b>
            <p>Saved {saved_time(record)}. This cannot be undone.</p></div>""")
        if state.get("delete_error"):
            st.error(state.delete_error)
        with st.container(horizontal=True):
            st.button("Cancel", on_click=select_history, args=(detail_id,))
            label = "Retry" if state.get("delete_error") else "Confirm Delete"
            if st.button(label, key="confirm_" + record_id, icon=":material/delete:"):
                try:
                    deleted = history.delete_prediction(record_id, confirmed=True)
                    for key in ("estimate_save", "deal_save"):
                        if state.get(key, {}).get("id") == record_id:
                            state.pop(key)
                    select_history()
                    state.history_notice = "Prediction deleted." if deleted else "Record already removed."
                except history.HistoryError as error:
                    state.delete_error = "Delete failed. " + str(error)
                st.rerun()
        return

    with st.container(horizontal=True, vertical_alignment="center", key="actions_" + record_id):
        if not details:
            st.button("View Details", key="view_" + record_id, icon=":material/visibility:",
                      on_click=select_history, args=(record_id,))
        reuse = st.button("Use Again", key="reuse_" + record_id, icon=":material/replay:")
        st.button("Delete", key="delete_" + record_id, icon=":material/delete_outline:",
                  on_click=select_history, args=(detail_id, record_id))
    if reuse:
        try:
            car, demand = history.reuse_prediction(record, load_data())
            select_history()
            transfer(car, demand, estimate=False)
        except (OSError, ValueError) as error:
            st.error(f"Cannot reuse these details. {error} The saved record is unchanged.")


def history_card(record):
    price, demand = record["estimate_pkr"], record["demand_pkr"]
    offer = (f"<b>PKR {demand:,}</b>" + badge({"status": record["deal_label"]})
             if demand is not None else '<span class="no-deal">Estimate only</span>')
    with st.container(border=True, key="record_" + record["id"]):
        st.html(f"""<div class="history-row">
            <div><h3>{car_name(record)}</h3>
            <p>{record['mileage_km']:,} km · {specs(record)}</p></div>
            <div><span>AI estimate</span><b>PKR {price:,}</b><span>{price/1e5:.2f} lakh</span></div>
            <div><span>Seller demand</span>{offer}</div>
            </div><div class="saved-time">{icon("schedule")} Saved {saved_time(record)}</div>""")
        history_actions(record)


def history_details(record):
    st.button("Back to History", icon=":material/arrow_back:", on_click=select_history)
    if record is None:
        st.info("This record is no longer in History.")
        return
    price, demand = record["estimate_pkr"], record["demand_pkr"]
    with st.container(border=True, key="saved_details"):
        st.html(f"""<div class="saved-title"><h2>{car_name(record)}</h2>
            <p>Saved {saved_time(record)}</p></div>""")
        left, right = st.columns(2)
        with left:
            st.html(f"<h3>Vehicle details</h3>{spec_rows(record, None)}")
        with right:
            if demand is None:
                offer = "<p>Estimate only · No seller demand saved</p>"
            else:
                offer = f"""<hr><div class="spread"><b>Seller demand</b>
                    {badge({"status": record["deal_label"]})}</div>
                    <p>PKR {demand:,} · {demand/1e5:.2f} lakh</p>
                    <p>Gap {gap_text(record)} · {record['gap_percent']:+.2f}%</p>"""
            st.html(f"""<section class="estimate saved-price">
                <div class="eyebrow">{icon("bookmark")} Saved estimate</div>
                <div class="amount">PKR {price:,}</div>
                <div class="lakh">{price/1e5:.2f} lakh</div>{offer}</section>""")
        st.html(f"""<div class="saved-meta">
            <div>Average error (MAE)<b>PKR {record['test_mae_pkr']:,.2f}</b></div>
            <div>Dataset date<b>{date.fromisoformat(record['data_date']):%d %B %Y}</b></div>
            <div>Comparison threshold<b>±{record['threshold_percent']:g}%</b></div>
            <div>Original model version<b>{escape(record['model_version'])}</b></div>
            </div><p class="record-id">Prediction ID · {escape(record['id'])}</p>""")
        history_actions(record, details=True)


def history_screen():
    heading("History", "Estimates and checked deals saved on the computer running CarWise AI.")
    if notice := state.pop("history_notice", None):
        st.success(notice)
    try:
        if state.get("detail_id"):
            history_details(history.get_prediction(state.detail_id))
            return
        records = history.list_predictions()
        if not records:
            with st.container(border=True, key="empty_history"):
                st.html(f"""<div class="empty-history">{icon("bookmark_border")}
                    <h2>No saved predictions yet</h2>
                    <p>Estimate a car, then select Save Prediction to keep it here.</p></div>""")
                st.page_link(predict_page, label="Predict Price", icon=":material/arrow_forward:",
                             icon_position="right")
            return
        label = "prediction" if len(records) == 1 else "predictions"
        st.html(f'<div class="saved-count">{len(records):,} saved {label} · Newest first</div>')
        for record in records:
            history_card(record)
    except history.HistoryError as error:
        st.error(str(error))
        st.button("Retry", icon=":material/refresh:")
    except (TypeError, ValueError, OverflowError):
        st.error("A saved record is unreadable. Keep the original database for recovery.")
        st.button("Retry", icon=":material/refresh:")


st.set_page_config(page_title="CarWise AI", layout="wide")
st.html(ASSETS / "style.css")
dashboard_page = st.Page(dashboard, title="Dashboard", default=True)
predict_page = st.Page(prediction, title="Predict Price", url_path="predict")
deal_page = st.Page(check_deal, title="Check Deal", url_path="deal")
find_page = st.Page(find_screen, title="Find Cars", url_path="find")
compare_page = st.Page(compare_screen, title="Compare Cars", url_path="compare")
history_page = st.Page(history_screen, title="History", url_path="history")
pages = [dashboard_page, predict_page, deal_page, find_page, compare_page, history_page]
current = st.navigation(pages, position="hidden")
sidebar(pages)

# Saved snapshots remain readable even if the dataset or the trained model is missing.
if current == history_page:
    current.run()
    st.stop()
select_history()

try:
    source = CSV_PATH.stat()
    with st.spinner("Reading car listings…"):
        cars = cached_listings((source.st_mtime_ns, source.st_size, source.st_ino))
except (OSError, ValueError) as error:
    for prefix in ("", "A_", "B_"):
        clear_result(prefix)
    reason = "Cannot open cars.csv." if isinstance(error, OSError) else str(error)
    if "Restore" not in reason:
        reason = reason.rstrip(".") + ". Restore the original cars.csv and retry."
    st.error(reason)
    st.button("Retry", icon=":material/refresh:")
    st.stop()

# Phase 3 already caches the fitted model by file signature. Never train here.
try:
    model = load_model(cars)
except (OSError, ValueError) as error:
    model = None
    model_error = str(error)

for prefix in ("", "A_", "B_"):
    saved = state.get(prefix + "prediction")
    if saved and (model is None or saved[1]["model_version"] != model["metadata"]["model_version"]):
        clear_result(prefix)

current.run()
