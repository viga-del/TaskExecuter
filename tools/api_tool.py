import httpx
from typing import Any


def call_api(
    url: str,
    method: str = "GET",
    headers: dict | None = None,
    params: dict | None = None,
    body: dict | None = None,
    timeout: int = 15,
) -> dict[str, Any]:
    """Call any REST API endpoint. Returns {status, data}."""
    with httpx.Client(timeout=timeout) as client:
        response = client.request(
            method=method.upper(),
            url=url,
            headers=headers or {},
            params=params,
            json=body,
        )
    try:
        data = response.json()
    except Exception:
        data = response.text
    return {"status": response.status_code, "data": data}
