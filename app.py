"""CarWise AI — local market dashboard and asking-price estimator."""

from base64 import b64encode
from datetime import date
from html import escape
import re

import plotly.graph_objects as go
import streamlit as st

from car_data import (
    CSV_PATH, DATA_DATE, DROPDOWNS, PROJECT_DIR, get_options, load_data, mileage_range,
)
from predict import load_model, predict_price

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
        for page, symbol in zip(pages, ["dashboard", "directions_car"]):
            key = "selected" if page.url_path == current.url_path else "other"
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
    low, high = prices.min(), prices.max()
    years = sorted(cars.year.unique())
    period = str(years[0]) if len(years) == 1 else f"{years[0]} – {years[-1]}"
    brands = cars.brand.nunique()
    stats = [
        metric("Eligible listings", f"{len(cars):,}", f"{brands} brand" + ("s" if brands > 1 else ""), "directions_car"),
        metric("Supported models", cars.model.nunique(), f"Model year{'s' if len(years) > 1 else ''} {period}", "category"),
        metric("Median asking price", f"{prices.median()/1e5:,.2f} <small>lakh</small>",
               f"PKR {prices.median():,.0f}", "payments"),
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


def reset_car():
    for field in DROPDOWNS:
        state[field] = None
    state.mileage = ""
    clear_result()


def clear_result():
    state.pop("prediction", None)
    state.pop("input_error", None)


def model_warning():
    clear_result()
    st.warning(model_error)
    st.button("Retry", icon=":material/refresh:")


def start_estimate():
    clear_result()
    state.estimating = True


def car_form():
    with st.container(border=True, key="car_form"):
        with st.container(horizontal=True, vertical_alignment="center"):
            with st.container(width="stretch"):
                st.html("<h2>Car details</h2>")
            st.button("Reset", icon=":material/restart_alt:", on_click=reset_car)
        selections = {}
        for index, field in enumerate(DROPDOWNS):
            if index % 2 == 0:
                columns = st.columns(2)
            choices = get_options(cars, field, selections)
            if state.get(field) not in choices:
                state[field] = None
            with columns[index % 2]:
                selections[field] = st.selectbox(
                    LABELS[field], choices, index=None, key=field, disabled=not choices,
                    placeholder="Select", on_change=clear_result,
                    format_func=format_engine if field == "engine_cc" else str,
                    persist_state="session",
                )

        mileage = st.text_input("Mileage (km)", key="mileage", placeholder="Enter kilometres driven",
                                icon=":material/speed:", live="0ms", on_change=clear_result,
                                persist_state="session")
        if selections["model"]:
            low, high = mileage_range(cars, selections["model"])
            st.caption(f"Recorded range for {selections['model']} · {low:,} to {high:,} km")
        else:
            st.caption("Choose a model to see its mileage range.")

        busy = state.pop("estimating", False)
        st.button("Estimate Price", type="primary", icon=":material/auto_awesome:",
                  on_click=start_estimate, width="stretch", disabled=busy or model is None)
        if busy and model is not None:
            with st.spinner("Estimating the asking price…"):
                try:
                    for field, choice in selections.items():
                        if choice is None:
                            raise ValueError(f"Choose the {LABELS[field].lower()} to continue.")
                    if not re.fullmatch(r"[0-9]{1,18}|[0-9]{1,3}(,[0-9]{3}){1,5}", mileage.strip()):
                        raise ValueError("Enter mileage as a whole number of kilometres.")
                    car = dict(selections, mileage_km=int(mileage.replace(",", "")))
                    state.prediction = (car, predict_price(car, cars))
                except (ValueError, OSError) as error:
                    state.input_error = str(error)
            st.rerun()
        if "input_error" in state:
            st.error(state.input_error)


def format_engine(cc):
    return f"{cc:,} cc"


def result_panel():
    if model is None:
        model_warning()
        return
    if "prediction" in state:
        car, result = state.prediction
        price = result["estimate_pkr"]
        title = escape(f"{car['year']} {car['brand']} {car['model']}")
        specs = escape(f"{car['engine_cc']:,} cc · {car['fuel_type']} · {car['transmission']}")
        content = f"""
            <div class="amount">PKR {price:,}</div>
            <div class="lakh">{price/1e5:,.2f} lakh</div>
            <hr><h2>{title}</h2>
            <p>{specs}</p><p>{car['mileage_km']:,} km driven</p>"""
    else:
        content = f"""<div class="awaiting">{icon("directions_car")}
            <h2>Your estimate will appear here</h2>
            <p>Enter your car details and select Estimate Price.</p></div>"""
    st.html(f"""<section class="estimate" aria-live="polite">
        <div class="eyebrow">{icon("auto_awesome")} Estimated asking price</div>
        {content}</section>""")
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


st.set_page_config(page_title="CarWise AI", layout="wide")
st.html(ASSETS / "style.css")
dashboard_page = st.Page(dashboard, title="Dashboard", default=True)
predict_page = st.Page(prediction, title="Predict Price", url_path="predict")
pages = [dashboard_page, predict_page]
current = st.navigation(pages, position="hidden")
sidebar(pages)

try:
    source = CSV_PATH.stat()
    with st.spinner("Reading car listings…"):
        cars = cached_listings((source.st_mtime_ns, source.st_size, source.st_ino))
except (OSError, ValueError) as error:
    clear_result()
    reason = "Cannot open cars.csv." if isinstance(error, OSError) else str(error)
    if "Restore" not in reason:
        reason = reason.rstrip(".") + ". Restore the original cars.csv and retry."
    st.error(reason)
    st.button("Retry", icon=":material/refresh:")
    st.stop()

# Phase 3 already caches the fitted model by file signature. Never train here.
try:
    model = load_model(cars)
    saved = state.get("prediction")
    if saved and saved[1]["model_version"] != model["metadata"]["model_version"]:
        clear_result()
except (OSError, ValueError) as error:
    model = None
    model_error = str(error)

current.run()
