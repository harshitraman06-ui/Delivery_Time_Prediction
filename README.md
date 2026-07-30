# 🛵 Delivery ETA Estimator (Dispatch Console)

Predict food delivery times from rider, route, and condition details, using a Random Forest model trained on 42,658 real delivery orders. The app is styled as a night-shift dispatch console — submit an order manifest and it prints back an estimated arrival "waybill."

**Developer:** Harshit Raman — BIT Mesra, Mathematics & Computing

---

## Model Performance

| Metric | Value |
|---|---|
| MAE | 3.03 minutes |
| RMSE | 3.77 minutes |
| R² Score | 0.83 |

## Features

- Predicts delivery time from rider age/rating, weather, traffic, vehicle condition, order stacking, festival period, order hour, and distance
- Custom dispatch-console UI with a ticket-style result card (ID, timestamp, status stamp, route breakdown)
- Session-based dispatch log of recent predictions
- Cached model loading and input-validation error handling

## Project Structure

```
.
├── app.py                 # Streamlit application
├── requirements.txt       # Python dependencies
├── models/                # Trained model artifact (delivery_time_model.pkl)
├── data/                  # Dataset used for training
├── notebook/              # Model training / EDA notebook(s)
├── .gitignore
└── LICENSE
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/<repo-name>.git
cd <repo-name>
```

### 2. Create a virtual environment and install dependencies

```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Make sure the trained model is in place

The app expects a trained model at:

```
models/delivery_time_model.pkl
```

If you don't have one yet, run the training notebook in `notebook/` to generate it.

### 4. Run the app

```bash
streamlit run app.py
```

Then open the local URL Streamlit prints (typically `http://localhost:8501`).

## Input Fields

| Field | Description |
|---|---|
| Delivery Person Age | Rider's age (18–50) |
| Delivery Person Rating | Rider's average rating (1.0–5.0) |
| Weather | Sunny, Cloudy, Fog, Stormy, Sandstorms, Windy |
| Road Traffic | Low, Medium, High, Jam |
| Vehicle Condition | 0 (poor) – 3 (excellent) |
| Multiple Deliveries | Number of orders stacked with this one (0–3) |
| Festival Period | Whether the order falls during a festival |
| Order Hour | Hour of day the order was placed (0–23) |
| Distance (km) | Distance between pickup and drop-off |

## Tech Stack

- **Python**
- **Streamlit** — UI
- **scikit-learn** — Random Forest Regressor
- **pandas / numpy** — data handling
- **joblib** — model serialization
- **matplotlib** — used in training/EDA

## Disclaimer

Predictions are model estimates based on historical data and are not a guarantee of actual delivery time.

## License

Distributed under the MIT License. See [LICENSE](LICENSE) for details.
