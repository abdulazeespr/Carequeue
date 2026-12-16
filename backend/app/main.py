from fastapi import FastAPI

from app.api import health

app = FastAPI(title="CareQueue API")
app.include_router(health.router)
