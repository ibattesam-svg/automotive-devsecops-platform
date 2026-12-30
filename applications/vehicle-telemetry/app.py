import os
import logging
import secrets
from datetime import datetime, timezone
from typing import Optional

from fastapi import FastAPI, HTTPException, Depends, Header
from pydantic import BaseModel, Field, ConfigDict
from dotenv import load_dotenv

load_dotenv()

# Application logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)
logger = logging.getLogger("vehicle-telemetry")

app = FastAPI(
    title="Automotive Connected Vehicle Platform",
    version="1.0.0",
    description="Secure vehicle telemetry API"
)

# Read API key from environment, never hardcode it
API_KEY = os.getenv("VEHICLE_API_KEY")

if not API_KEY:
    raise RuntimeError("VEHICLE_API_KEY environment variable is missing")

# Temporary in-memory storage for our learning project
vehicles = {}


# Authentication
def verify_api_key(x_api_key: Optional[str] = Header(default=None)):
    if not x_api_key or not secrets.compare_digest(x_api_key, API_KEY):
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing API credentials"
        )
    return True


# Vehicle telemetry model
class VehicleTelemetry(BaseModel):
    model_config = ConfigDict(extra="forbid")

    vehicle_id: str = Field(
        min_length=3,
        max_length=30,
        pattern=r"^[A-Za-z0-9-]+$"
    )
    speed: float = Field(ge=0, le=300)
    battery_percentage: float = Field(ge=0, le=100)
    engine_temperature: float = Field(ge=-40, le=250)
    software_version: str = Field(min_length=1, max_length=30)


# Diagnostics model
class VehicleDiagnostics(BaseModel):
    model_config = ConfigDict(extra="forbid")

    vehicle_id: str = Field(min_length=3, max_length=30)
    diagnostic_code: str = Field(min_length=3, max_length=20)
    description: str = Field(min_length=3, max_length=200)


# Health endpoint
@app.get("/vehicle/health")
def health_check():
    return {
        "status": "healthy",
        "service": "vehicle-telemetry",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


# Submit telemetry
@app.post("/vehicle/telemetry", dependencies=[Depends(verify_api_key)])
def submit_telemetry(data: VehicleTelemetry):

    vehicle_data = data.model_dump()

    vehicle_data["last_updated"] = datetime.now(
        timezone.utc
    ).isoformat()

    vehicles[data.vehicle_id] = vehicle_data

    logger.info(
        "Telemetry received for vehicle_id=%s",
        data.vehicle_id
    )

    return {
        "message": "Telemetry received successfully",
        "vehicle_id": data.vehicle_id
    }


# Retrieve vehicle details
@app.get("/vehicle/{vehicle_id}", dependencies=[Depends(verify_api_key)])
def get_vehicle(vehicle_id: str):

    vehicle = vehicles.get(vehicle_id)

    if not vehicle:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not found"
        )

    return vehicle


# Submit vehicle diagnostics
@app.post("/vehicle/diagnostics", dependencies=[Depends(verify_api_key)])
def submit_diagnostics(data: VehicleDiagnostics):

    logger.warning(
        "Diagnostic event received: vehicle_id=%s code=%s",
        data.vehicle_id,
        data.diagnostic_code
    )

    return {
        "message": "Diagnostic information received",
        "vehicle_id": data.vehicle_id,
        "diagnostic_code": data.diagnostic_code
    }


# Get software version
@app.get(
    "/vehicle/software-version",
    dependencies=[Depends(verify_api_key)]
)
def software_version():

    return {
        "application": "vehicle-telemetry",
        "software_version": app.version
    }
