from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, StrictInt


class Patch(BaseModel):
    expiry: StrictInt | None = None


def create_app():
    app = FastAPI()
    store = {"A": {"id": "A", "expiry": 7}, "B": {"id": "B", "expiry": 9}}

    @app.get("/cards/{key}")
    def read(key: str):
        return store[key]

    @app.patch("/cards/{key}")
    def update(key: str, change: Patch, response: Response):
        if change.expiry is not None and change.expiry < 0:
            raise HTTPException(409, "past")
        if "expiry" in change.model_fields_set:
            store[key]["expiry"] = change.expiry
        response.headers["X-Card"] = key
        return store[key]

    return app
