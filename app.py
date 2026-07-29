import streamlit as st
import pandas as pd
import joblib
from pathlib import Path
from datetime import datetime

# --------------------------------------------------------------------------
# Page config must be the first Streamlit call.
# --------------------------------------------------------------------------
st.set_page_config(
    page_title="Delivery Dispatch Console",
    page_icon="🛵",
    layout="wide",
)

MODEL_PATH = Path("models/delivery_time_model.pkl")

@st.cache_resource
def load_model(path: Path):
    if not path.exists():
        return None
    return joblib.load(path)

model = load_model(MODEL_PATH)

# --------------------------------------------------------------------------
# Design system
# --------------------------------------------------------------------------
# Concept: a night-shift dispatch console. Orders come in as manifests,
# get logged, and go out as printed waybill tickets — the kind a courier
# tears off and clips to the bag. Amber = sodium streetlamp / rider
# headlamp at night; monospace = the printer font on a real waybill.
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=IBM+Plex+Mono:wght@400;500;600&family=Inter:wght@400;500&display=swap');

:root{
    --bg:#14171F; --surface:#1B202B; --surface-2:#222836;
    --border:#2C3342; --ink:#ECEEF3; --ink-dim:#8D97AC;
    --accent:#F2A93B; --accent-ink:#14171F;
    --good:#3FB27F; --warn:#F2A93B; --bad:#E5595E;
}

.stApp{ background:var(--bg); color:var(--ink); font-family:'Inter',sans-serif; }
section[data-testid="stSidebar"]{ background:var(--surface); border-right:1px solid var(--border); }
#MainMenu, footer, header[data-testid="stHeader"]{ background:transparent; }

/* ---- Console header ---- */
.console-eyebrow{
    font-family:'IBM Plex Mono',monospace; font-size:0.72rem; letter-spacing:0.22em;
    color:var(--accent); text-transform:uppercase; margin-bottom:0.35rem;
}
.console-title{
    font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:2.3rem;
    color:var(--ink); margin:0 0 0.4rem 0; line-height:1.1;
}
.console-sub{ color:var(--ink-dim); font-size:0.95rem; max-width:640px; }
.console-divider{ border:none; border-top:1px dashed var(--border); margin:1.4rem 0; }

/* ---- Spec strip (model stats) ---- */
.spec-strip{ display:flex; gap:0; border:1px solid var(--border); border-radius:8px; overflow:hidden; }
.spec-cell{ flex:1; padding:0.7rem 1rem; border-right:1px solid var(--border); }
.spec-cell:last-child{ border-right:none; }
.spec-label{ font-family:'IBM Plex Mono',monospace; font-size:0.65rem; letter-spacing:0.12em;
    color:var(--ink-dim); text-transform:uppercase; }
.spec-value{ font-family:'Space Grotesk',sans-serif; font-size:1.25rem; font-weight:700; color:var(--accent); }

/* ---- Section labels ---- */
.section-eyebrow{
    font-family:'IBM Plex Mono',monospace; font-size:0.72rem; letter-spacing:0.18em;
    color:var(--ink-dim); text-transform:uppercase; margin:1.8rem 0 0.6rem 0;
    border-bottom:1px solid var(--border); padding-bottom:0.5rem;
}

/* ---- Streamlit widget restyle ---- */
label[data-testid="stWidgetLabel"] p{
    font-family:'IBM Plex Mono',monospace !important; font-size:0.78rem !important;
    color:var(--ink-dim) !important; letter-spacing:0.03em;
}
div[data-testid="stNumberInput"] input, div[data-baseweb="select"] > div, div[data-testid="stTextInput"] input{
    background:var(--surface-2) !important; border:1px solid var(--border) !important;
    color:var(--ink) !important; border-radius:6px !important;
}
div[data-testid="stSlider"] div[role="slider"]{ background:var(--accent) !important; }
.stButton>button, .stButton>button:focus{
    background:var(--accent) !important; color:var(--accent-ink) !important;
    font-family:'IBM Plex Mono',monospace !important; font-weight:600 !important;
    letter-spacing:0.08em; text-transform:uppercase; border:none !important;
    border-radius:6px !important; padding:0.7rem 0 !important;
}
.stButton>button:hover{ filter:brightness(1.08); }

/* ---- Waybill ticket (signature element) ---- */
@keyframes ticketIn{ from{opacity:0; transform:translateY(8px);} to{opacity:1; transform:translateY(0);} }
.ticket{
    animation:ticketIn 0.35s ease-out; position:relative; background:var(--surface);
    border:1px solid var(--border); border-radius:10px; padding:1.6rem 1.8rem;
    margin-top:1rem; overflow:hidden;
}
.ticket::before{
    content:""; position:absolute; top:0; bottom:0; left:0; width:6px; background:var(--band-color,var(--accent));
}
.ticket-row{ display:flex; justify-content:space-between; align-items:flex-start; }
.ticket-id{ font-family:'IBM Plex Mono',monospace; font-size:0.75rem; color:var(--ink-dim); letter-spacing:0.1em; }
.ticket-stamp{
    font-family:'IBM Plex Mono',monospace; font-size:0.72rem; font-weight:600; letter-spacing:0.1em;
    color:var(--band-color,var(--accent)); border:2px solid var(--band-color,var(--accent));
    border-radius:5px; padding:0.15rem 0.6rem; transform:rotate(3deg); text-transform:uppercase;
}
.ticket-eta{
    font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:3rem; color:var(--ink);
    margin:0.6rem 0 0.1rem 0; line-height:1;
}
.ticket-eta span{ font-size:1.1rem; color:var(--ink-dim); font-weight:500; margin-left:0.4rem; }
.ticket-note{ color:var(--ink-dim); font-size:0.88rem; margin-bottom:1rem; }
.ticket-perf{
    border-top:1px dashed var(--border); margin:1rem 0; position:relative;
}
.ticket-grid{ display:grid; grid-template-columns:repeat(3,1fr); gap:0.9rem 1.2rem; }
.ticket-field-label{ font-family:'IBM Plex Mono',monospace; font-size:0.62rem; color:var(--ink-dim);
    letter-spacing:0.1em; text-transform:uppercase; }
.ticket-field-value{ font-family:'IBM Plex Mono',monospace; font-size:0.92rem; color:var(--ink); margin-top:0.1rem; }

/* ---- Log table ---- */
.log-empty{ font-family:'IBM Plex Mono',monospace; color:var(--ink-dim); font-size:0.85rem;
    border:1px dashed var(--border); border-radius:8px; padding:1rem; text-align:center; }

.footer-note{ color:var(--ink-dim); font-size:0.78rem; font-family:'IBM Plex Mono',monospace; }
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------------------------------
# Sidebar — read as a spec sheet, not a bio blurb
# --------------------------------------------------------------------------
with st.sidebar:
    st.markdown('<div class="console-eyebrow">System Spec</div>', unsafe_allow_html=True)
    st.markdown('<div class="console-title" style="font-size:1.4rem;">Delivery ETA Model</div>', unsafe_allow_html=True)
    st.markdown("""
<div style="font-family:'IBM Plex Mono',monospace; font-size:0.82rem; line-height:2.1; color:#ECEEF3;">
<span style="color:#8D97AC;">ALGORITHM</span>&nbsp;&nbsp;Random Forest Regressor<br>
<span style="color:#8D97AC;">TRAINED ON</span>&nbsp;&nbsp;42,658 orders<br>
<span style="color:#8D97AC;">TARGET</span>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Delivery time (min)<br>
</div>
""", unsafe_allow_html=True)
    st.markdown('<hr class="console-divider">', unsafe_allow_html=True)
    st.markdown('<div class="console-eyebrow">Built by</div>', unsafe_allow_html=True)
    st.markdown("""
<div style="font-size:0.95rem; color:#ECEEF3;">Harshit Raman</div>
<div style="font-size:0.82rem; color:#8D97AC;">BIT Mesra — Mathematics &amp; Computing</div>
""", unsafe_allow_html=True)

# --------------------------------------------------------------------------
# Header
# --------------------------------------------------------------------------
st.markdown('<div class="console-eyebrow">Dispatch Console</div>', unsafe_allow_html=True)
st.markdown('<div class="console-title">Delivery ETA Estimator</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="console-sub">Log an order\'s rider, route, and condition details below. '
    'The model reads it like a dispatcher would and prints an estimated arrival ticket.</div>',
    unsafe_allow_html=True
)
st.write("")
st.markdown("""
<div class="spec-strip">
    <div class="spec-cell"><div class="spec-label">MAE</div><div class="spec-value">3.03 min</div></div>
    <div class="spec-cell"><div class="spec-label">RMSE</div><div class="spec-value">3.77 min</div></div>
    <div class="spec-cell"><div class="spec-label">R² Score</div><div class="spec-value">0.83</div></div>
</div>
""", unsafe_allow_html=True)

# --------------------------------------------------------------------------
# Order manifest (input form)
# --------------------------------------------------------------------------
st.markdown('<div class="section-eyebrow">01 · Order Manifest</div>', unsafe_allow_html=True)

col1, col2 = st.columns(2)
with col1:
    age = st.number_input("Delivery Person Age", min_value=18, max_value=50, value=30)
    rating = st.number_input("Delivery Person Rating", min_value=1.0, max_value=5.0, value=4.5, step=0.1)
    weather = st.selectbox("Weather", ["Sunny", "Cloudy", "Fog", "Stormy", "Sandstorms", "Windy"])
    traffic_label = st.selectbox("Road Traffic", ["Low", "Medium", "High", "Jam"])
    vehicle_condition = st.select_slider("Vehicle Condition", options=[0, 1, 2, 3], value=1,
                                          help="0 = poor, 3 = excellent")
with col2:
    multiple_deliveries = st.select_slider("Multiple Deliveries", options=[0, 1, 2, 3], value=0)
    festival_label = st.radio("Festival Period?", ["No", "Yes"], horizontal=True)
    order_hour = st.slider("Order Hour", 0, 23, 12, format="%d:00")
    distance = st.number_input("Distance (km)", min_value=0.1, value=5.0, step=0.1)

traffic = {"Low": 0, "Medium": 1, "High": 2, "Jam": 3}[traffic_label]
festival = {"No": 0, "Yes": 1}[festival_label]

st.write("")
predict = st.button("Send to Dispatch →", use_container_width=True)

# --------------------------------------------------------------------------
# State
# --------------------------------------------------------------------------
if "log" not in st.session_state:
    st.session_state.log = []
if "ticket_no" not in st.session_state:
    st.session_state.ticket_no = 0

st.markdown('<div class="section-eyebrow">02 · Waybill</div>', unsafe_allow_html=True)

if predict:
    if model is None:
        st.error(f"No model found at `{MODEL_PATH}`. Place delivery_time_model.pkl in models/ and reload.")
    else:
        input_data = pd.DataFrame({
            "Delivery_person_Age": [age],
            "Delivery_person_Ratings": [rating],
            "Weatherconditions": [weather],
            "Road_traffic_density": [traffic],
            "Vehicle_condition": [vehicle_condition],
            "multiple_deliveries": [multiple_deliveries],
            "Festival": [festival],
            "Order_hour": [order_hour],
            "Distance_km": [distance],
        })
        try:
            prediction = float(model.predict(input_data)[0])
        except Exception as e:
            st.error(f"Prediction failed — check the model's expected input columns. Details: {e}")
            prediction = None

        if prediction is not None:
            st.session_state.ticket_no += 1
            ticket_id = f"TCK-{st.session_state.ticket_no:04d}"
            now = datetime.now().strftime("%H:%M:%S")

            if prediction <= 20:
                band_color, stamp = "#3FB27F", "On Time"
            elif prediction <= 40:
                band_color, stamp = "#F2A93B", "Standard"
            else:
                band_color, stamp = "#E5595E", "Delayed"

            st.session_state.log.insert(0, {
                "Ticket": ticket_id, "Logged": now, "ETA (min)": round(prediction, 2),
                "Distance": f"{distance} km", "Traffic": traffic_label, "Weather": weather,
            })

            st.markdown(f"""
<div class="ticket" style="--band-color:{band_color};">
    <div class="ticket-row">
        <div class="ticket-id">{ticket_id} &nbsp;·&nbsp; LOGGED {now}</div>
        <div class="ticket-stamp">{stamp}</div>
    </div>
    <div class="ticket-eta">{prediction:.2f}<span>minutes to arrival</span></div>
    <div class="ticket-note">Estimated from current traffic, weather, and route load.</div>
    <div class="ticket-perf"></div>
    <div class="ticket-grid">
        <div><div class="ticket-field-label">Distance</div><div class="ticket-field-value">{distance} km</div></div>
        <div><div class="ticket-field-label">Traffic</div><div class="ticket-field-value">{traffic_label}</div></div>
        <div><div class="ticket-field-label">Weather</div><div class="ticket-field-value">{weather}</div></div>
        <div><div class="ticket-field-label">Order hour</div><div class="ticket-field-value">{order_hour}:00</div></div>
        <div><div class="ticket-field-label">Festival</div><div class="ticket-field-value">{festival_label}</div></div>
        <div><div class="ticket-field-label">Stacked orders</div><div class="ticket-field-value">{multiple_deliveries}</div></div>
    </div>
</div>
""", unsafe_allow_html=True)
else:
    st.markdown('<div class="log-empty">No ticket printed yet — fill in the manifest above and send it to dispatch.</div>', unsafe_allow_html=True)

# --------------------------------------------------------------------------
# Session log
# --------------------------------------------------------------------------
if st.session_state.log:
    st.markdown('<div class="section-eyebrow">03 · Dispatch Log (this session)</div>', unsafe_allow_html=True)
    st.dataframe(pd.DataFrame(st.session_state.log[:6]), use_container_width=True, hide_index=True)

st.markdown('<hr class="console-divider">', unsafe_allow_html=True)
st.markdown('<div class="footer-note">PYTHON · SCIKIT-LEARN · STREAMLIT — ESTIMATES ONLY, NOT A DELIVERY GUARANTEE</div>', unsafe_allow_html=True)