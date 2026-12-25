from http import HTTPStatus

from fastapi import FastAPI, HTTPException
from httpx import AsyncClient, HTTPError
from pydantic import BaseModel, Field, ValidationError


class CartItem(BaseModel):
    sku: str = Field(pattern=r"^[A-Z0-9-]+$")
    quantity: int = Field(gt=0, strict=True)


class Price(BaseModel):
    unit_cents: int = Field(ge=0, strict=True)


def create_app(pricing: AsyncClient) -> FastAPI:
    app = FastAPI()

    @app.post("/quotes")
    async def quote(item: CartItem) -> dict[str, int | str]:
        try:
            response = await pricing.get(f"/prices/{item.sku}")
            if response.status_code == HTTPStatus.NOT_FOUND:
                raise HTTPException(HTTPStatus.NOT_FOUND, "Unknown SKU")
            response.raise_for_status()
            price = Price.model_validate_json(response.content)
        except (HTTPError, ValidationError) as error:
            raise HTTPException(HTTPStatus.BAD_GATEWAY, "Pricing unavailable") from error

        return {"sku": item.sku, "total_cents": price.unit_cents * item.quantity}

    return app
