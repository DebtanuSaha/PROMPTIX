import httpx


def test_async_client_accepts_proxies_kwarg() -> None:
    try:
        httpx.AsyncClient(proxies=None)
    except TypeError as exc:
        raise AssertionError(f"AsyncClient should accept proxies kwarg, but got: {exc}") from exc
