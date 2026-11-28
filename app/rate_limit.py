import time
from collections import defaultdict, deque
from threading import Lock

from fastapi import Request, HTTPException


class RateLimiter:
    def __init__(self, max_requests: int = 30, window_seconds: int = 60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests = defaultdict(deque)
        self.lock = Lock()

    def is_allowed(self, client_key: str) -> bool:
        now = time.monotonic()

        with self.lock:
            request_times = self.requests[client_key]

            while request_times and now - request_times[0] >= self.window_seconds:
                request_times.popleft()

            if len(request_times) >= self.max_requests:
                return False

            request_times.append(now)
            return True


rate_limiter = RateLimiter(max_requests=30, window_seconds=60)


async def rate_limit_middleware(request: Request, call_next):
    # Exempt health endpoint so monitoring can still work.
    if request.url.path.startswith("/api/health"):
        return await call_next(request)

    client_ip = request.client.host if request.client else "unknown"

    if not rate_limiter.is_allowed(client_ip):
        raise HTTPException(
            status_code=429,
            detail="Too many requests. Please try again shortly.",
        )

    return await call_next(request)