import asyncio
import json
from collections.abc import AsyncIterator
from dataclasses import dataclass, field
from typing import Any

import pytest
from aiohttp import web
from aiohttp.test_utils import TestServer

from ohdear import OhDear

API_TOKEN = "abcdefghijklmnopqrstuvwxyz123457890"


@dataclass
class Route:
    method: str
    path: str
    query: dict[str, str] | None
    status: int
    json: Any
    text: str | None
    reason: str | None
    headers: dict[str, str]
    delay: float


@dataclass
class Request:
    method: str
    path: str
    query: dict[str, str]
    headers: dict[str, str]
    body: bytes

    def json(self) -> Any:
        return json.loads(self.body)


@dataclass
class MockApi:
    """A local HTTP server that serves the responses a test registers."""

    base_uri: str = ""
    routes: list[Route] = field(default_factory=list)
    requests: list[Request] = field(default_factory=list)

    def add(
        self,
        method: str,
        path: str,
        *,
        json: Any = None,
        status: int = 200,
        text: str | None = None,
        reason: str | None = None,
        headers: dict[str, str] | None = None,
        query: dict[str, str] | None = None,
        delay: float = 0,
    ) -> None:
        """Serve a response for `method` and `path`, and the exact `query` if given."""
        self.routes.append(
            Route(
                method,
                path,
                query,
                status,
                json,
                text,
                reason,
                headers or {},
                delay,
            )
        )

    def get(self, path: str, **kwargs: Any) -> None:
        self.add("GET", path, **kwargs)

    def post(self, path: str, **kwargs: Any) -> None:
        self.add("POST", path, **kwargs)

    @property
    def call_count(self) -> int:
        return len(self.requests)

    @property
    def last_request(self) -> Request:
        return self.requests[-1]

    async def handle(self, request: web.Request) -> web.StreamResponse:
        path = request.path.removeprefix("/api")
        query = dict(request.query)
        self.requests.append(
            Request(
                request.method,
                path,
                query,
                dict(request.headers),
                await request.read(),
            )
        )

        for route in reversed(self.routes):
            if (
                route.method == request.method
                and route.path == path
                and (route.query is None or route.query == query)
            ):
                await asyncio.sleep(route.delay)
                if route.text is not None:
                    return web.Response(
                        text=route.text,
                        status=route.status,
                        reason=route.reason,
                        headers=route.headers,
                        content_type="text/html",
                    )
                if route.json is None:
                    return web.Response(
                        status=route.status, reason=route.reason, headers=route.headers
                    )
                return web.json_response(
                    route.json,
                    status=route.status,
                    reason=route.reason,
                    headers=route.headers,
                )

        return web.Response(status=599, text=f"No route for {request.path_qs}")


@pytest.fixture
async def api() -> AsyncIterator[MockApi]:
    mock = MockApi()
    app = web.Application()
    app.router.add_route("*", "/{tail:.*}", mock.handle)
    server = TestServer(app)
    await server.start_server()
    mock.base_uri = str(server.make_url("/api"))
    yield mock
    await server.close()


@pytest.fixture
async def ohdear(api: MockApi) -> AsyncIterator[OhDear]:
    async with OhDear(API_TOKEN, base_uri=api.base_uri) as client:
        yield client
