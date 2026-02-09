from rest_framework.response import Response
from rest_framework import status


class StandardResponse:
    """Standardized API responses"""

    @staticmethod
    def success(data=None, message="Success", status_code=status.HTTP_200_OK):
        """Successful response"""
        return Response(
            {"success": True, "message": message, "data": data}, status=status_code
        )

    @staticmethod
    def error(
        message="Error",
        code="error",
        errors=None,
        status_code=status.HTTP_400_BAD_REQUEST,
    ):
        """Error response"""
        response_data = {
            "success": False,
            "message": message,
            "code": code,
        }
        if errors:
            response_data["errors"] = errors

        return Response(response_data, status=status_code)

    @staticmethod
    def created(data=None, message="Created successfully"):
        """Response for resource creation"""
        return StandardResponse.success(
            data=data, message=message, status_code=status.HTTP_201_CREATED
        )

    @staticmethod
    def no_content(message="Deleted successfully"):
        return Response(
            {"success": True, "message": message}, status=status.HTTP_200_OK
        )
