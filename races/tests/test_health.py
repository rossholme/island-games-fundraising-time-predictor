from django.urls import reverse


def test_health_endpoint_returns_ok(client):
    """Verify the healthcheck endpoint returns HTTP 200 and JSON ok status."""
    response = client.get(reverse("races:health"))

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
