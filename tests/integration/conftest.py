import pytest
from run_app import servers,test_config as isolated
from frontend.services.api_client import APIClient


@pytest.fixture(scope="module")
def live_api():
    config = isolated()
    with servers(config,frontend=False,offline=True):
        yield APIClient(config.api_url)
