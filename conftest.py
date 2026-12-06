import pytest
import mock_api


@pytest.fixture(scope="session")
def base_url():
    server, _ = mock_api.start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()


@pytest.fixture
def auth():
    return {"Authorization": f"Bearer {mock_api.TOKEN}"}
