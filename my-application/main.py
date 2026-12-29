"""my-application: one operation that asks a model to do something.

The platform serves this API at /apps/my-application/api, and offers each
operation to language models as a tool. The function's name becomes the
tool's name, and its docstring is what a model reads when it chooses.
"""

import os

from contextlib import asynccontextmanager

import httpx

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

# Set by the platform. The default is for running this file by hand.
PLATFORM = os.environ.get("MARIGOLD_API_BASE", "http://localhost:8000")

# Named in models.yaml, which is what brings it to the host.
MODEL = "qwen/qwen3-0.6b"

# The platform gives an application 30 seconds to answer.
TIMEOUT = 25


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with httpx.AsyncClient(base_url=PLATFORM, timeout=TIMEOUT) as client:
        app.state.platform = client
        yield


app = FastAPI(title="my-application", lifespan=lifespan)


class Text(BaseModel):
    text: str = Field(description="The text to summarise.")


class Summary(BaseModel):
    summary: str


@app.post("/summarise")
async def summarise(body: Text, x_user_id: str | None = Header(None)) -> Summary:
    """Summarise a text in two or three sentences."""
    try:
        response = await app.state.platform.post(
            "/v1/chat/completions",
            headers={"X-User-Id": x_user_id} if x_user_id else {},
            json={
                "model": MODEL,
                "messages": [
                    {"role": "system", "content": "Summarise the text in two or three sentences."},
                    {"role": "user", "content": body.text},
                ],
                "chat_template_kwargs": {"enable_thinking": False},
            },
        )
    except httpx.TimeoutException:
        # The work goes on, and the platform keeps the result: the same
        # request a little later gets it.
        raise HTTPException(503, "the model is still loading or busy; try again shortly") from None

    if response.status_code != 200:
        raise HTTPException(502, f"the platform refused: {response.text}")

    return Summary(summary=response.json()["choices"][0]["message"]["content"])
