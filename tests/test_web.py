import io
from unittest.mock import patch

from webapp import app as web


def test_unavailable_and_invalid_images():
    with patch.object(web, "CLASSIFIER", None):
        client = web.app.test_client()
        assert client.get("/healthz").status_code == 503
        for payload in [{"image": None}, {"image": "bad!"}, ["invalid"], {}]:
            assert client.post("/predict_frame", json=payload).status_code == 400
        response = client.post("/predict", data={"image": (io.BytesIO(), "empty.png")})
        assert response.status_code == 400
