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
    area_min: float | None = Field(None, ge=0, le=100_000, examples=[40])
    area_max: float | None = Field(None, gt=0, le=100_000, examples=[70])
    districts: list[Annotated[str, Field(max_length=100)]] | None = Field(
        None, max_length=10, examples=[["Джал"]])
    required_features: list[str] | None = Field(None, max_length=15, examples=[["separate_entrance"]])
    min_power_kw: float | None = Field(None, ge=0, le=10_000)
    limit: int | None = Field(None, ge=1, le=50)

    def to_request(self) -> MatchRequest:
        # Clients (e.g. Java/Jackson) may send null for optional fields
        return MatchRequest(
            business_type=self.business_type,
            budget_max=self.budget_max,
            area_min=self.area_min if self.area_min is not None else 0,
            area_max=self.area_max if self.area_max is not None else 100000,
            districts=self.districts or [],
            required_features=self.required_features or [],
            min_power_kw=self.min_power_kw,
            limit=self.limit or 10,
        )


@app.get("/health")
def health():
    return {"status": "ok", "listings": len(matcher.df)}


@app.get("/options")
def options():
    return {"business_types": list(BUSINESS), "features": FEATURES_RU}


@app.post("/match")
def match(body: MatchIn):
    req = body.to_request()
    if req.area_min > req.area_max:
        raise HTTPException(422, "area_min must be <= area_max")
    unknown = [f for f in req.required_features if f not in FEATURES_RU]
    if unknown:
        raise HTTPException(422, f"unknown features: {unknown}")
    try:
        results = matcher.match(req)
    except ValueError as e:
        raise HTTPException(422, str(e))
    return {"count": len(results), "results": results}
