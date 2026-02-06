import pytest
from unittest.mock import MagicMock, patch
from app.infrastructure.aps_client import AutodeskAuthProvider
from app.infrastructure.data_connector_client import APSDataConnectorAdapter
from app.infrastructure.gcs_client import GoogleCloudStorageAdapter
from app.domain.models import APSToken, TriggerExtractionRequest, ExtractionServiceGroup

def test_autodesk_auth_provider(mock_settings):
    # Arrange
    provider = AutodeskAuthProvider(mock_settings)
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "access_token": "fake_token",
        "expires_in": 3600,
        "token_type": "Bearer"
    }
    
    with patch("requests.post", return_value=mock_response):
        # Act
        token = provider.get_server_to_server_token()
        
        # Assert
        assert token.access_token == "fake_token"
        assert isinstance(token, APSToken)

def test_aps_data_connector_adapter_trigger(mock_settings):
    # Arrange
    adapter = APSDataConnectorAdapter(mock_settings)
    token = APSToken(access_token="token", expires_in=3600)
    request = TriggerExtractionRequest(description="test", service_groups=[ExtractionServiceGroup.ALL])
    
    mock_response = MagicMock()
    mock_response.status_code = 201
    mock_response.json.return_value = {
        "id": "123",
        "status": "PROCESSING",
        "createdAt": "2026-01-01"
    }
    
    with patch("requests.post", return_value=mock_response):
        # Act
        job = adapter.trigger_extraction(token, request)
        
        # Assert
        assert job.request_id == "123"

@patch("app.infrastructure.gcs_client.storage.Client")
def test_google_cloud_storage_adapter(mock_storage_client, mock_settings):
    # Arrange
    mock_bucket = MagicMock()
    mock_storage_client.return_value.bucket.return_value = mock_bucket
    
    adapter = GoogleCloudStorageAdapter(mock_settings)
    file_stream = MagicMock()
    
    # Act
    path = adapter.upload_stream(file_stream, "test.zip")
    
    # Assert
    assert "gs://" in path
    mock_bucket.blob.assert_called_with("test.zip")
