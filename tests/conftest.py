import pytest
from unittest.mock import MagicMock
from app.infrastructure.config import Settings
from app.domain.ports import AuthProvider, DataConnectorProvider, StorageProvider
from app.infrastructure.bigquery_client import BigQueryAdapter

@pytest.fixture
def mock_settings():
    return Settings(
        APS_CLIENT_ID="fake_id",
        APS_CLIENT_SECRET="fake_secret",
        APS_AUTH_URL="https://auth.com/token",
        ACC_ACCOUNT_ID="fake_acc_id",
        APS_DATA_CONNECTOR_URL="https://data.com/v1",
        GCP_BUCKET_NAME="fake_bucket",
        BQ_DATASET_NAME="fake_dataset"
    )

@pytest.fixture
def mock_auth_provider():
    return MagicMock(spec=AuthProvider)

@pytest.fixture
def mock_data_provider():
    return MagicMock(spec=DataConnectorProvider)

@pytest.fixture
def mock_storage_provider():
    return MagicMock(spec=StorageProvider)

@pytest.fixture
def mock_bq_adapter():
    return MagicMock(spec=BigQueryAdapter)
