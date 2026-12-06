from django.http import JsonResponse

def _envelope(status_code, message, code):
    return JsonResponse(
        {
            "status_code": status_code,
            "message": message,
            "data": None,
            "errors": {"code": code, "fields": {}, "details": {}},
        }
    )


def not_found_error(request, exception):
    return _envelope(404, "The requested resource was not found.", "not_found")


def server_error_view(request):
    return _envelope(500, "An unexpected error occurred.", "server_error")
