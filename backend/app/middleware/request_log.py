import logging
import time

from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger("careerpilot.http")


class RequestLogMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        start = time.perf_counter()
        response = await call_next(request)
        ms = (time.perf_counter() - start) * 1000
        logger.info("%s %s -> %s (%.0f ms)", request.method, request.url.path, response.status_code, ms)
        return response
