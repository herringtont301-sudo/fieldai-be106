from werkzeug.exceptions import HTTPException


def error_response(code, message, status_code, details=None):
    response = {
        "code": code,
        "message": message
    }

    if details is not None:
        response["details"] = details

    return response, status_code


def register_error_handlers(app):
    error_messages = {
        400: ("BAD_REQUEST", "Invalid request"),
        401: ("UNAUTHORIZED", "Authentication required"),
        403: ("FORBIDDEN", "Access denied"),
        404: ("NOT_FOUND", "Resource not found"),
        405: ("METHOD_NOT_ALLOWED", "Method not allowed"),
        500: ("INTERNAL_SERVER_ERROR", "An unexpected error occurred")
    }

    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        status_code = error.code

        code, message = error_messages.get(
            status_code,
            ("HTTP_ERROR", error.name)
        )

        body, status_code = error_response(
            code,
            message,
            status_code
        )

        response = error.get_response()
        response.set_data(app.json.dumps(body))
        response.content_type = "application/json"

        if status_code == 401:
            response.headers.setdefault("WWW-Authenticate", "Bearer")

        return response