from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api import admin, auth, health
from app.domain.errors import DomainError, InvalidCredentials, InvalidPhone, PhoneTaken

app = FastAPI(title="CareQueue API")
app.include_router(health.router)
app.include_router(auth.router)
app.include_router(admin.router)

STATUS_BY_ERROR = {InvalidCredentials: 401, InvalidPhone: 422, PhoneTaken: 409}


@app.exception_handler(DomainError)
async def domain_error(_: Request, error: DomainError) -> JSONResponse:
    return JSONResponse({"detail": str(error)}, STATUS_BY_ERROR.get(type(error), 400))
