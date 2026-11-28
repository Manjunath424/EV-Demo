# ⚡ ChargeWise
### EV Battery & Charging Intelligence Platform

ChargeWise is an intelligent EV companion platform that helps electric vehicle drivers make smarter charging decisions through battery insights, charging cost estimation, charging time prediction, and charging station discovery.

---

## 🚀 Features

- **Battery Intelligence** – Battery condition insights based on State of Charge (SOC), temperature, and battery health.
- **Smart Charging Planner** – Estimates energy required, charging cost, and charging duration.
- **Charging Taper Awareness** – Accounts for slower charging beyond 80% SOC.
- **Temperature Awareness** – Adjusts charging estimates based on temperature.
- **Charging Station Explorer** – Search stations by location and connector type.
- **Dashboard** – Displays battery information, charging insights, and station data.
- **REST API** – FastAPI-powered backend.
- **Security** – Input validation, security headers, and configuration-based controls.

> Station information and availability are demo data, not live charging network data.

---

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Backend | Python |
| API Framework | FastAPI |
| Frontend | HTML, CSS, JavaScript |
| Database | SQLite |
| ORM | SQLAlchemy |
| Validation | Pydantic |
| Testing | Pytest |
| Server | Uvicorn |

---

## 📂 Project Structure

├── app/
│   ├── main.py
│   ├── config.py
│   ├── db.py
│   ├── models.py
│   ├── schemas.py
│   ├── rate_limit.py
│   ├── security_headers.py
│   ├── routers/
│   ├── services/
│   └── security/
├── static/
│   ├── css/
│   └── js/
├── templates/
├── tests/
├── requirements.txt
├── .env.example
└── README.md


## ⚙️ Installation

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd ChargeWise
```

### 2. Create a virtual environment

**Windows:**

```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment

Copy `.env.example` to `.env` and update the settings if necessary.

### 5. Run the application

```bash
python -m uvicorn app.main:app --reload
```

Open:

- Dashboard: http://127.0.0.1:8000/
- API documentation: http://127.0.0.1:8000/docs
- Health endpoint: http://127.0.0.1:8000/api/health/

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | ChargeWise dashboard |
| GET | `/api/health/` | Health check |
| GET | `/api/dashboard/` | Dashboard data |
| GET | `/api/stations/` | Charging station search |
| GET | `/api/stations/types` | Connector types |
| POST | `/api/planner/estimate` | Charging estimate |
| POST | `/api/insights/` | Battery insights |

---

## 🧮 Charging Calculation

ChargeWise estimates:

- Battery energy required
- Charging losses
- Charging cost
- Estimated charging duration
- Charging speed adjustment based on temperature
- Charging taper above 80% SOC

Estimates are approximations. Actual charging behavior depends on the vehicle, battery management system, charger, battery temperature, and environmental conditions.

---

## 🔒 Security Considerations

- Environment-based configuration
- Input validation
- HTTP security headers
- Rate limiting module
- Validation of charging parameters

Security components should be integrated and tested before production deployment. The current hackathon version is a prototype and is not intended to handle sensitive user data.

---

## 🧪 Testing

Run the automated test suite:

```bash
pytest -v
```

---

## 🗺️ Roadmap

- Live charging station integration
- Real-time charger availability
- Vehicle-specific battery profiles
- Charging route optimization
- User accounts and saved vehicles
- Battery degradation tracking
- AI-powered charging recommendations

---

## ⚠️ Disclaimer

ChargeWise is a prototype designed for demonstration and educational purposes. Battery insights and charging estimates are not professional diagnostics. Charging station data may be simulated.

---

## 👥 Project

Built as a hackathon project focused on EV charging intelligence, sustainability, and user experience.
