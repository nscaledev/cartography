from __future__ import annotations

from dataclasses import dataclass
import asyncio
import time
from typing import Any

import httpx


@dataclass(frozen=True)
class NscaleClientConfig:
    base_url: str
    token: str
    timeout: tuple[int, int] = (3, 30)
    user_agent: str = "cartography-nscale"
    max_retries: int = 5
    backoff_factor: float = 0.5


DEFAULT_IDENTITY_HOST = "https://identity.nks.europe-west4.nscale.com"
DEFAULT_COMPUTE_HOST = "https://compute.nks.europe-west4.nscale.com"
DEFAULT_REGION_HOST = "https://region.nks.europe-west4.nscale.com"
DEFAULT_KUBERNETES_HOST = "https://api.nks.europe-west4.nscale.com"
DEFAULT_FINE_TUNING_BASE_URL = "https://fine-tuning.api.nscale.com/api/v1"
DEFAULT_INFERENCE_BASE_URL = "https://inference.api.nscale.com/v1"
DEFAULT_SLURM_HOST = "https://api.sos.europe-west4.nscale.com"
PAGINATION_ITEMS_KEY = "items"
PAGINATION_NEXT_KEY = "next"
PAGINATION_CURSOR_PARAM = "cursor"


class NscaleClient:
    def __init__(self, config: NscaleClientConfig) -> None:
        self._config = config
        self._timeout = httpx.Timeout(
            connect=config.timeout[0],
            read=config.timeout[1],
            write=config.timeout[1],
            pool=config.timeout[1],
        )
        self._client = httpx.Client(
            headers={
                "Authorization": f"Bearer {config.token}",
                "Accept": "application/json",
                "User-Agent": config.user_agent,
            },
            timeout=self._timeout,
        )

    @property
    def base_url(self) -> str:
        return self._config.base_url.rstrip("/")

    def _should_retry(self, exc: Exception) -> bool:
        if isinstance(exc, httpx.HTTPStatusError):
            return exc.response.status_code in {429, 500, 502, 503, 504}
        return isinstance(exc, httpx.RequestError)

    def request(
        self,
        method: str,
        path: str,
        params: dict[str, Any] | None = None,
        json_body: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        url = f"{self.base_url}{path}"
        attempts = self._config.max_retries + 1
        last_error: Exception | None = None

        for attempt in range(attempts):
            try:
                response = self._client.request(
                    method,
                    url,
                    params=params,
                    json=json_body,
                )
                response.raise_for_status()
                if not response.content:
                    return {}
                return response.json()
            except Exception as exc:  # pragma: no cover - network behavior
                last_error = exc
                if attempt >= self._config.max_retries or not self._should_retry(exc):
                    raise
                sleep_for = self._config.backoff_factor * (2 ** attempt)
                if sleep_for > 0:
                    time.sleep(sleep_for)

        if last_error is not None:  # pragma: no cover - defensive
            raise last_error
        return {}

    def get_json(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        return self.request("GET", path, params=params)

    def collect_paginated(
        self,
        path: str,
        params: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        results: list[dict[str, Any]] = []
        page_params = dict(params or {})

        while True:
            data = self.get_json(path, params=page_params)
            if isinstance(data, list):
                results.extend(data)
                break
            items = data.get(PAGINATION_ITEMS_KEY, [])
            if isinstance(items, list):
                results.extend(items)

            next_token = data.get(PAGINATION_NEXT_KEY)

            if not next_token:
                break
            page_params[PAGINATION_CURSOR_PARAM] = next_token

        return results


class AsyncNscaleClient:
    def __init__(self, config: NscaleClientConfig) -> None:
        self._config = config
        self._timeout = httpx.Timeout(
            connect=config.timeout[0],
            read=config.timeout[1],
            write=config.timeout[1],
            pool=config.timeout[1],
        )
        self._client = httpx.AsyncClient(
            headers={
                "Authorization": f"Bearer {config.token}",
                "Accept": "application/json",
                "User-Agent": config.user_agent,
            },
            timeout=self._timeout,
        )

    @property
    def base_url(self) -> str:
        return self._config.base_url.rstrip("/")

    def _should_retry(self, exc: Exception) -> bool:
        if isinstance(exc, httpx.HTTPStatusError):
            return exc.response.status_code in {429, 500, 502, 503, 504}
        return isinstance(exc, httpx.RequestError)

    async def request(
        self,
        method: str,
        path: str,
        params: dict[str, Any] | None = None,
        json_body: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        url = f"{self.base_url}{path}"
        attempts = self._config.max_retries + 1
        last_error: Exception | None = None

        for attempt in range(attempts):
            try:
                response = await self._client.request(
                    method,
                    url,
                    params=params,
                    json=json_body,
                )
                response.raise_for_status()
                if not response.content:
                    return {}
                return response.json()
            except Exception as exc:  # pragma: no cover - network behavior
                last_error = exc
                if attempt >= self._config.max_retries or not self._should_retry(exc):
                    raise
                sleep_for = self._config.backoff_factor * (2 ** attempt)
                if sleep_for > 0:
                    await asyncio.sleep(sleep_for)

        if last_error is not None:  # pragma: no cover - defensive
            raise last_error
        return {}

    async def get_json(
        self,
        path: str,
        params: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        return await self.request("GET", path, params=params)

    async def collect_paginated(
        self,
        path: str,
        params: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        results: list[dict[str, Any]] = []
        page_params = dict(params or {})

        while True:
            data = await self.get_json(path, params=page_params)
            if isinstance(data, list):
                results.extend(data)
                break
            items = data.get(PAGINATION_ITEMS_KEY, [])
            if isinstance(items, list):
                results.extend(items)

            next_token = data.get(PAGINATION_NEXT_KEY)

            if not next_token:
                break
            page_params[PAGINATION_CURSOR_PARAM] = next_token

        return results
