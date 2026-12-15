"""HTTP service for the backend: POST /match returns ranked premises with explanations.

Run: uvicorn main:app --port 8000   (docs: http://localhost:8000/docs)
"""
from typing import Annotated

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from matcher import BUSINESS, FEATURES_RU, Matcher, MatchRequest

app = FastAPI(title="SafeJ AI", version="0.1")
matcher = Matcher()


class MatchIn(BaseModel):
    business_type: str = Field(..., max_length=30, examples=["cafe"])
    budget_max: float = Field(..., gt=0, le=1_000_000_000, examples=[80000])
    area_min: float = Field(0, ge=0, le=100_000, examples=[40])
    area_max: float = Field(100000, gt=0, le=100_000, examples=[70])
    districts: list[Annotated[str, Field(max_length=100)]] = Field(
        default_factory=list, max_length=10, examples=[["Джал"]])
    required_features: list[str] = Field(
        default_factory=list, max_length=15, examples=[["separate_entrance"]])
    min_power_kw: float | None = Field(None, ge=0, le=10_000)
    limit: int = Field(10, ge=1, le=50)


@app.get("/health")
def health():
    return {"status": "ok", "listings": len(matcher.df)}


@app.get("/options")
def options():
    return {"business_types": list(BUSINESS), "features": FEATURES_RU}


@app.post("/match")
def match(body: MatchIn):
    if body.area_min > body.area_max:
        raise HTTPException(422, "area_min must be <= area_max")
    unknown = [f for f in body.required_features if f not in FEATURES_RU]
    if unknown:
        raise HTTPException(422, f"unknown features: {unknown}")
    try:
        results = matcher.match(MatchRequest(**body.model_dump()))
    except ValueError as e:
        raise HTTPException(422, str(e))
    return {"count": len(results), "results": results}
