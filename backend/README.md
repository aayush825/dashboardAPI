# PRISM-WEB Backend - AWS Anomaly Detection API

A FastAPI-based REST API for fetching and displaying AWS cost anomalies.

---

## 📁 Project Structure

```
backend/
├── src/
│   ├── __init__.py
│   ├── main.py                          # FastAPI application entry point
│   │
│   ├── auth/                            # Authentication module
│   │   ├── __init__.py
│   │   └── dependencies.py              # JWT token validation
│   │
│   ├── config/                          # Configuration module
│   │   ├── __init__.py
│   │   └── settings.py                  # Environment variables & settings
│   │
│   ├── database/                        # Database module
│   │   ├── __init__.py
│   │   └── connection.py                # PostgreSQL async connection
│   │
│   └── dashboard/
│       └── overview/                    # Overview feature module
│           ├── __init__.py
│           ├── api/                     # API layer (endpoints)
│           │   ├── __init__.py
│           │   └── recent_anomalies.py  # POST /recent-anomalies endpoint
│           │
│           ├── dao/                     # Data Access Object layer
│           │   ├── __init__.py
│           │   └── anomaly_dao.py       # Database queries
│           │
│           ├── model/                   # Models & Schemas
│           │   ├── __init__.py
│           │   ├── anomaly_model.py     # SQLAlchemy ORM model
│           │   └── anomaly_schema.py    # Pydantic request/response schemas
│           │
│           └── service/                 # Business logic layer
│               ├── __init__.py
│               └── anomaly_service.py   # Data transformation & calculations
│
├── .env                                 # Environment variables (create this)
├── requirements.txt                     # Python dependencies
└── README.md                            # This file
```

---

## 🔄 How Files Are Connected (Request Flow)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              REQUEST FLOW                                    │
└─────────────────────────────────────────────────────────────────────────────┘

   Client Request
        │
        ▼
┌───────────────────┐
│     main.py       │  ◄── FastAPI app initialization
│  (Entry Point)    │      - Registers routers
│                   │      - Configures CORS
│                   │      - Initializes database
└────────┬──────────┘
         │
         ▼
┌───────────────────┐
│ recent_anomalies  │  ◄── API Endpoint Layer
│      .py          │      - Receives HTTP requests
│   (API Layer)     │      - Validates authentication
│                   │      - Returns HTTP responses
└────────┬──────────┘
         │ calls
         ▼
┌───────────────────┐
│ anomaly_service   │  ◄── Business Logic Layer
│      .py          │      - Calculates percentages
│ (Service Layer)   │      - Determines spike type
│                   │      - Formats response data
└────────┬──────────┘
         │ calls
         ▼
┌───────────────────┐
│   anomaly_dao     │  ◄── Data Access Layer
│      .py          │      - Executes SQL queries
│   (DAO Layer)     │      - Returns raw database records
└────────┬──────────┘
         │ queries
         ▼
┌───────────────────┐
│   PostgreSQL      │  ◄── Database
│  aws_anomaly      │      - Stores anomaly data
│    (Table)        │
└───────────────────┘
```

---

## 📄 File Descriptions

### 1. `src/main.py` - Application Entry Point

```python
# What it does:
# - Creates the FastAPI application instance
# - Configures CORS middleware for cross-origin requests
# - Registers API routers (endpoints)
# - Initializes database connection on startup

# Key components:
app = FastAPI(...)                              # Create app
app.add_middleware(CORSMiddleware, ...)         # Enable CORS
app.include_router(recent_anomalies_router)     # Register endpoints
```

### 2. `src/config/settings.py` - Configuration

```python
# What it does:
# - Loads environment variables from .env file
# - Provides database connection URL
# - Stores application settings (secret key, debug mode, etc.)

# Key settings:
DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD  # Database config
SECRET_KEY, ALGORITHM                             # JWT config
DATABASE_URL                                      # Constructed connection string
```

### 3. `src/database/connection.py` - Database Connection

```python
# What it does:
# - Creates async SQLAlchemy engine for PostgreSQL
# - Provides async session factory
# - Defines Base class for ORM models
# - Provides get_db() dependency for injecting database sessions

# Key components:
engine = create_async_engine(...)    # Async PostgreSQL connection
AsyncSessionLocal = async_sessionmaker(...)  # Session factory
Base = declarative_base()            # ORM base class
get_db()                             # Dependency injection function
```

### 4. `src/auth/dependencies.py` - Authentication

```python
# What it does:
# - Validates JWT Bearer tokens from Authorization header
# - Extracts user information from token
# - Raises 401 Unauthorized if token is invalid

# Key function:
get_current_user(credentials)  # Validates token, returns user dict
```

### 5. `src/dashboard/overview/model/anomaly_model.py` - Database Model

```python
# What it does:
# - Defines SQLAlchemy ORM model for aws_anomaly table
# - Maps Python class to database table columns

# Table: aws_anomaly
# Columns:
#   - anomaly_date (DATE, Primary Key)
#   - service_name (TEXT, Primary Key)
#   - region (TEXT)
#   - actual_cost (NUMERIC 18,6)
#   - lower_limit (NUMERIC 18,6)
#   - upper_limit (NUMERIC 18,6)
#   - anomaly_type (TEXT)
#   - reason (TEXT)
#   - created_at (TIMESTAMP)
#   - updated_at (TIMESTAMP)
```

### 6. `src/dashboard/overview/model/anomaly_schema.py` - Pydantic Schemas

```python
# What it does:
# - Defines request/response data structures
# - Provides data validation
# - Documents API contract

# Schemas:
class AnomalyData:           # Single anomaly item in response
    date: str                # "DD-MM-YYYY"
    platform_name: str       # "AWS"
    description: str         # Reason for anomaly
    value: str               # "$450 (40%)"
    valueLabel: str          # "Unexpected Spike" or "Decline Spike"

class RecentAnomalySuccessResponse:  # Full API response
    status_code: int         # 200
    message: str             # "Data Received Successfully"
    status: bool             # true
    data: List[AnomalyData]  # Array of anomalies
```

### 7. `src/dashboard/overview/dao/anomaly_dao.py` - Data Access Object

```python
# What it does:
# - Contains database query logic
# - Fetches anomalies from aws_anomaly table
# - Orders by date descending, limits results

# Key method:
async def get_aws_anomalies(limit=10):
    # SELECT * FROM aws_anomaly
    # ORDER BY anomaly_date DESC
    # LIMIT 10
```

### 8. `src/dashboard/overview/service/anomaly_service.py` - Business Logic

```python
# What it does:
# - Transforms raw database records to API response format
# - Calculates percentage deviation
# - Determines spike type (Unexpected Spike vs Decline Spike)
# - Formats date and currency values

# Key calculations:
# If actual_cost > upper_limit:
#     percentage = ((actual_cost - upper_limit) / upper_limit) * 100
#     label = "Unexpected Spike"
#
# If actual_cost < lower_limit:
#     percentage = ((lower_limit - actual_cost) / lower_limit) * 100
#     label = "Decline Spike"
```

### 9. `src/dashboard/overview/api/recent_anomalies.py` - API Endpoint

```python
# What it does:
# - Defines the REST API endpoint
# - Handles HTTP POST requests
# - Injects dependencies (database session, current user)
# - Returns formatted JSON response

# Endpoint:
# POST /api/v1/overview/top-updates/recent-anomalies
#
# Authentication: Bearer token required
# Response: RecentAnomalySuccessResponse
```

---

## 🗄️ Database Schema

### Table: `aws_anomaly`

| Column       | Type          | Description                    |
| ------------ | ------------- | ------------------------------ |
| anomaly_date | DATE (PK)     | Date of the anomaly            |
| service_name | TEXT (PK)     | AWS service name               |
| region       | TEXT          | AWS region (e.g., us-west-2)   |
| actual_cost  | NUMERIC(18,6) | Actual cost incurred           |
| lower_limit  | NUMERIC(18,6) | Expected lower cost limit      |
| upper_limit  | NUMERIC(18,6) | Expected upper cost limit      |
| anomaly_type | TEXT          | Type of anomaly                |
| reason       | TEXT          | Description/reason for anomaly |
| created_at   | TIMESTAMP     | Record creation timestamp      |
| updated_at   | TIMESTAMP     | Record update timestamp        |

### Create Table SQL:

```sql
CREATE TABLE aws_anomaly (
    anomaly_date DATE NOT NULL,
    service_name TEXT NOT NULL,
    region TEXT,
    actual_cost NUMERIC(18, 6),
    lower_limit NUMERIC(18, 6),
    upper_limit NUMERIC(18, 6),
    anomaly_type TEXT,
    reason TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    PRIMARY KEY (anomaly_date, service_name)
);
```

### Sample Data:

```sql
INSERT INTO aws_anomaly (anomaly_date, service_name, region, actual_cost, lower_limit, upper_limit, reason)
VALUES
    ('2025-12-05', 'EC2', 'us-west-2', 450.00, 200.00, 320.00, 'Unexpected instance launch in us-west 2'),
    ('2025-12-04', 'S3', 'us-east-1', 85.00, 100.00, 150.00, 'Reduced storage usage'),
    ('2025-12-03', 'Lambda', 'eu-west-1', 220.00, 80.00, 120.00, 'Spike in function invocations');
```

---

## 🚀 How to Run the Server

### Prerequisites

1. **Python 3.10+** installed
2. **PostgreSQL** installed and running
3. **Virtual environment** (recommended)

### Step 1: Create and Activate Virtual Environment

```powershell
# Navigate to project root
cd C:\Users\user\Desktop\ranbir-test

# Create virtual environment
python -m venv .venv

# Activate (Windows PowerShell)
.\.venv\Scripts\Activate
```

### Step 2: Install Dependencies

```powershell
cd backend
pip install -r requirements.txt
```

### Step 3: Configure Environment Variables

Create a `.env` file in the `backend` folder:

```env
# Database Configuration
DB_HOST=localhost
DB_PORT=5432
DB_NAME=prism_db
DB_USER=postgres
DB_PASSWORD=your_password_here

# Application Settings
DEBUG=True
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

### Step 4: Create Database and Table

```sql
-- Connect to PostgreSQL and run:
CREATE DATABASE prism_db;

-- Connect to prism_db and create table:
CREATE TABLE aws_anomaly (
    anomaly_date DATE NOT NULL,
    service_name TEXT NOT NULL,
    region TEXT,
    actual_cost NUMERIC(18, 6),
    lower_limit NUMERIC(18, 6),
    upper_limit NUMERIC(18, 6),
    anomaly_type TEXT,
    reason TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    PRIMARY KEY (anomaly_date, service_name)
);
```

### Step 5: Run the Server

```powershell
# Set PYTHONPATH and run
cd C:\Users\user\Desktop\ranbir-test\backend
$env:PYTHONPATH = "C:\Users\user\Desktop\ranbir-test\backend"
python -m uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

### Step 6: Access the API

- **API Docs (Swagger):** http://localhost:8000/docs
- **Health Check:** http://localhost:8000/health
- **Endpoint:** POST http://localhost:8000/api/v1/overview/top-updates/recent-anomalies

---

## 📡 API Reference

### Endpoint: Get Recent Anomalies

```
POST /api/v1/overview/top-updates/recent-anomalies
```

**Headers:**

```
Authorization: Bearer <your_jwt_token>
Content-Type: application/json
```

**Response (200 OK):**

```json
{
  "status_code": 200,
  "message": "Data Received Successfully",
  "status": true,
  "data": [
    {
      "date": "05-12-2025",
      "platform_name": "AWS",
      "description": "Unexpected instance launch in us-west 2",
      "value": "$450 (40%)",
      "valueLabel": "Unexpected Spike"
    }
  ]
}
```

**Error Responses:**

| Status Code | Error                 | Message                      |
| ----------- | --------------------- | ---------------------------- |
| 401         | UNAUTHORIZED          | Authentication failed        |
| 500         | INTERNAL_SERVER_ERROR | An unexpected error occurred |

---

## 🧮 Business Logic: Spike Calculation

The API calculates whether an anomaly is a **spike** or **decline** based on cost limits:

```
┌─────────────────────────────────────────────────────────────┐
│                    COST RANGE DIAGRAM                        │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│   ◄──── Decline Zone ────►│◄─ Normal ─►│◄── Spike Zone ──►  │
│                           │            │                     │
│   $0 ─────────────────────┼────────────┼─────────────────►   │
│                      lower_limit   upper_limit               │
│                                                              │
│   If actual_cost < lower_limit → "Decline Spike"             │
│   If actual_cost > upper_limit → "Unexpected Spike"          │
│   If within range → "Normal" (not shown in UI)               │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

**Percentage Calculation:**

- **Unexpected Spike:** `((actual_cost - upper_limit) / upper_limit) × 100`
- **Decline Spike:** `((lower_limit - actual_cost) / lower_limit) × 100`

**Example:**

```
actual_cost = $450
upper_limit = $320
lower_limit = $200

Since $450 > $320 (upper_limit):
  percentage = ((450 - 320) / 320) × 100 = 40.6% ≈ 40%
  label = "Unexpected Spike"
  value = "$450 (40%)"
```

---

## 🔐 Authentication

The API uses JWT Bearer token authentication:

1. Client obtains JWT token from login endpoint (not implemented in this module)
2. Client includes token in Authorization header
3. `get_current_user` dependency validates token
4. If invalid, returns 401 Unauthorized

**Token Format:**

```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

---

## 📦 Dependencies

| Package           | Purpose                         |
| ----------------- | ------------------------------- |
| fastapi           | Web framework                   |
| uvicorn           | ASGI server                     |
| sqlalchemy        | ORM for database operations     |
| asyncpg           | Async PostgreSQL driver         |
| pydantic          | Data validation                 |
| pydantic-settings | Environment variable management |
| python-jose       | JWT token handling              |
| alembic           | Database migrations             |

---

## 🧪 Testing the API

### Using cURL:

```bash
curl -X POST "http://localhost:8000/api/v1/overview/top-updates/recent-anomalies" \
  -H "Authorization: Bearer your_jwt_token" \
  -H "Content-Type: application/json"
```

### Using Python requests:

```python
import requests

url = "http://localhost:8000/api/v1/overview/top-updates/recent-anomalies"
headers = {
    "Authorization": "Bearer your_jwt_token",
    "Content-Type": "application/json"
}

response = requests.post(url, headers=headers)
print(response.json())
```

---

## 🛠️ Troubleshooting

### Error: `ModuleNotFoundError: No module named 'src'`

**Solution:** Set PYTHONPATH before running:

```powershell
$env:PYTHONPATH = "C:\Users\user\Desktop\ranbir-test\backend"
```

### Error: `Connection refused (port 5432)`

**Solution:** Ensure PostgreSQL is running and accessible on port 5432.

### Error: `uvicorn not recognized`

**Solution:** Activate virtual environment or run with full path:

```powershell
python -m uvicorn src.main:app --reload
```

---

## 📝 License

Internal use only - PRISM-WEB Project
