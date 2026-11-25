import logging

import mysql.connector
from flask import jsonify
from werkzeug.exceptions import HTTPException

logger = logging.getLogger(__name__)


class ApiError(Exception):
    status_code = 500
    code = "INTERNAL_ERROR"

    def __init__(self, message, code=None, status_code=None):
        super().__init__(message)
        self.message = message
        if code is not None:
            self.code = code
        if status_code is not None:
            self.status_code = status_code


class ValidationError(ApiError):
    status_code = 400
    code = "VALIDATION_ERROR"


class InvalidCredentialsError(ApiError):
    status_code = 401
    code = "INVALID_CREDENTIALS"

    def __init__(self, message="Wrong email or password"):
        super().__init__(message)


class NotFoundError(ApiError):
    status_code = 404
    code = "NOT_FOUND"


class ConflictError(ApiError):
    "  can be SLOT_NOT_AVAILABLE, EMAIL_EXISTS, INVALID_STATUS."
    status_code = 409
    code = "CONFLICT"


class ServiceUnavailableError(ApiError):
    status_code = 503
    code = "SERVICE_UNAVAILABLE"


_HTTP_ERROR_CODES = {
    400: "VALIDATION_ERROR",
    404: "NOT_FOUND",
    405: "METHOD_NOT_ALLOWED",
}


def error_response(code, message, status):
    return jsonify({"error": {"code": code, "message": message}}), status


def register_error_handlers(app):
    @app.errorhandler(ApiError)
    def handle_api_error(exc):
        return error_response(exc.code, exc.message, exc.status_code)

    @app.errorhandler(HTTPException)
    def handle_http_exception(exc):
        code = _HTTP_ERROR_CODES.get(exc.code, "HTTP_ERROR")
        return error_response(code, exc.description, exc.code)

    @app.errorhandler(mysql.connector.Error)
    def handle_db_error(exc):
        logger.exception("Database error")
        return error_response("DATABASE_ERROR", "A database error occurred", 500)

    @app.errorhandler(Exception)
    def handle_unexpected(exc):
        logger.exception("Unhandled exception")
        return error_response("INTERNAL_ERROR", "Internal server error", 500)
