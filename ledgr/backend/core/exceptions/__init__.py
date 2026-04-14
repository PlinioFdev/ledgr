from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
import structlog

logger = structlog.get_logger()


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is not None:
        error_data = {
            "error": {
                "status_code": response.status_code,
                "detail": response.data,
            }
        }
        logger.warning(
            "api_error",
            status_code=response.status_code,
            path=context["request"].path,
            detail=str(response.data),
        )
        return Response(error_data, status=response.status_code)

    logger.error("unhandled_exception", exc=str(exc))
    return Response(
        {"error": {"status_code": 500, "detail": "Internal server error."}},
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
