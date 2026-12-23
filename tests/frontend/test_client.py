import pytest
import requests
from unittest.mock import Mock
from frontend.services.api_client import APIClient,APIError


def test_no_mutation_retry():
    api = APIClient("http://127.0.0.1")
    api.http.request = Mock(side_effect=requests.ConnectionError)
    with pytest.raises(APIError,match="retry"):
        api.submit_feedback("a"*32,1,"like")
    assert api.http.request.call_count==1


def test_invalid_reply():
    api = APIClient("http://127.0.0.1")
    api.http.request = Mock(return_value=Mock(ok=True,json=lambda:{}))
    with pytest.raises(APIError):
        api.health_check()
