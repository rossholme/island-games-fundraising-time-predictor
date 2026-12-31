from django.http import HttpRequest, JsonResponse


def health(request: HttpRequest) -> JsonResponse:
    """Return a lightweight healthcheck response."""
    return JsonResponse({"status": "ok"})
