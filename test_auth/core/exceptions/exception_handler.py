from rest_framework.views import exception_handler
from rest_framework.exceptions import ValidationError as DRFValidationError
from django.core.exceptions import ValidationError as DjangoValidationError
from django.http import Http404
from rest_framework import status
from .responses import StandardResponse


def custom_exception_handler(exc, context):
    """Custom exception handler for standardized responses"""

    response = exception_handler(exc, context)

    if response is not None:
        custom_response_data = {
            "success": False,
            "message": str(exc.detail) if hasattr(exc, "detail") else str(exc),
            "code": exc.default_code if hasattr(exc, "default_code") else "error",
        }

        if isinstance(exc, DRFValidationError):
            custom_response_data["errors"] = response.data

        response.data = custom_response_data

    else:
        if isinstance(exc, Http404):
            return StandardResponse.error(
                message="Resource not found",
                code="not_found",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        if isinstance(exc, DjangoValidationError):
            return StandardResponse.error(
                message="Validation error",
                code="validation_error",
                errors=exc.message_dict if hasattr(exc, "message_dict") else [str(exc)],
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        return StandardResponse.error(
            message="Internal server error",
            code="server_error",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    return response
