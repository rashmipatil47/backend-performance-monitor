from fastapi import FastAPI, Request
from prometheus_fastapi_instrumentator import Instrumentator
from prometheus_client import Counter, Histogram, Gauge
import time
import random
import logging
import databases
import sqlalchemy
from fastapi import FastAPI, Request, Header
import httpx
import asyncio

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ── Database Setup ───────────────────────────────────────
DATABASE_URL = "postgresql://user:password@db:5432/appdb"
database = databases.Database(DATABASE_URL)
metadata = sqlalchemy.MetaData()

orders_table = sqlalchemy.Table(
    "orders", metadata,
    sqlalchemy.Column("id", sqlalchemy.Integer, primary_key=True),
    sqlalchemy.Column("product", sqlalchemy.String),
    sqlalchemy.Column("amount", sqlalchemy.Float),
    sqlalchemy.Column("created_at", sqlalchemy.DateTime, default=sqlalchemy.func.now())
)

users_table = sqlalchemy.Table(
    "users", metadata,
    sqlalchemy.Column("id", sqlalchemy.Integer, primary_key=True),
    sqlalchemy.Column("name", sqlalchemy.String),
    sqlalchemy.Column("plan", sqlalchemy.String),
    sqlalchemy.Column("created_at", sqlalchemy.DateTime, default=sqlalchemy.func.now())
)

engine = sqlalchemy.create_engine(DATABASE_URL.replace("postgresql://", "postgresql+psycopg2://"))

# ── Prometheus Metrics ───────────────────────────────────
app = FastAPI()
Instrumentator().instrument(app).expose(app)

orders_placed = Counter("business_orders_placed_total", "Total orders placed")
revenue_tracked = Counter("business_revenue_dollars_total", "Total revenue", ["product"])
active_users = Gauge("business_active_users", "Active users")
db_query_duration = Histogram("business_db_query_duration_seconds", "DB query duration", ["query_type"])
signups = Counter("business_user_signups_total", "Total signups", ["plan"])

# ── Startup/Shutdown ─────────────────────────────────────
@app.on_event("startup")
async def startup():
    # Retry connecting to DB up to 10 times
    retries = 10
    for i in range(retries):
        try:
            await database.connect()
            metadata.create_all(engine)
            logger.info("Database connected and tables created")
            break
        except Exception as e:
            logger.warning(f"DB connection attempt {i+1}/{retries} failed: {e}")
            if i < retries - 1:
                await asyncio.sleep(3)
            else:
                raise e

# ── Endpoints ────────────────────────────────────────────
@app.get("/")
def root():
    return {"status": "Backend Performance Monitor is running"}

@app.get("/api/orders")
async def get_orders():
    time.sleep(random.uniform(0.1, 0.5))
    amount = round(random.uniform(10, 200), 2)
    product = random.choice(["basic", "pro", "enterprise"])

    with db_query_duration.labels(query_type="insert").time():
        await database.execute(
            orders_table.insert().values(product=product, amount=amount)
        )

    with db_query_duration.labels(query_type="select").time():
        rows = await database.fetch_all(orders_table.select().limit(10))

    orders_placed.inc()
    revenue_tracked.labels(product=product).inc(amount)
    return {"orders": [dict(r) for r in rows], "new_order": {"product": product, "amount": amount}}

@app.get("/api/users")
async def get_users():
    time.sleep(random.uniform(0.05, 0.3))

    with db_query_duration.labels(query_type="join").time():
        rows = await database.fetch_all(users_table.select().limit(10))

    active_users.set(random.randint(50, 500))
    return {"users": [dict(r) for r in rows]}

@app.get("/api/signup")
async def signup():
    plan = random.choice(["free", "pro", "enterprise"])
    name = f"user_{random.randint(1000, 9999)}"

    with db_query_duration.labels(query_type="insert").time():
        await database.execute(
            users_table.insert().values(name=name, plan=plan)
        )

    signups.labels(plan=plan).inc()
    return {"status": "signup successful", "plan": plan, "name": name}

@app.get("/api/health")
async def health():
    try:
        await database.fetch_one("SELECT 1")
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        return {"status": "unhealthy", "database": str(e)}

@app.post("/api/alerts")
async def receive_alerts(request: Request):
    body = await request.json()
    for alert in body.get("alerts", []):
        status = alert.get("status")
        name = alert.get("labels", {}).get("alertname")
        severity = alert.get("labels", {}).get("severity")
        description = alert.get("annotations", {}).get("description")
        logger.info(f"🚨 ALERT [{status.upper()}] {name} | {severity} | {description}")
    return {"status": "received"}

@app.get("/api/protected")
async def protected(authorization: str = Header(None)):
    if not authorization:
        return {"error": "No token provided"}
    token = authorization.replace("Bearer ", "")
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"http://auth-service:8001/auth/verify?token={token}"
        )
    if response.status_code == 200:
        data = response.json()
        return {"message": f"Hello {data['username']}! This is a protected route."}
    return {"error": "Invalid token"}