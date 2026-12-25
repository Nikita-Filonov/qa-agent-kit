from pydantic import BaseModel, ConfigDict


class QuoteRequest(BaseModel):
    sku: str
    quantity: int


class QuoteResponse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    sku: str
    total_cents: int
