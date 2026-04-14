import threading
import time
import structlog

logger = structlog.get_logger()
_thread_local = threading.local()


def get_current_org():
    return getattr(_thread_local, "current_org", None)


class TenantMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.org = None
        _thread_local.current_org = None
        response = self.get_response(request)
        _thread_local.current_org = None
        return response


class RequestLogMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start = time.time()
        response = self.get_response(request)
        duration_ms = round((time.time() - start) * 1000, 2)
        logger.info(
            "request",
            method=request.method,
            path=request.path,
            status=response.status_code,
            duration_ms=duration_ms,
            user_id=getattr(request.user, "id", None),
        )
        return response
