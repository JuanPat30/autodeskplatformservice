import pytest
from unittest.mock import MagicMock, patch
from app.application.use_cases import TriggerExtractionUseCase, CheckExtractionStatusUseCase
from app.application.use_cases_process import ProcessExtractionUseCase
from app.application.use_cases_etl import ProcessETLUseCase
from app.domain.models import (
    TriggerExtractionRequest, ExtractionJob, APSToken, 
    ExtractionStatusResponse, ProcessExtractionRequest, ProcessExtractionResult
)

def test_trigger_extraction_use_case(mock_auth_provider, mock_data_provider):
    # Arrange
    mock_auth_provider.get_server_to_server_token.return_value = APSToken(access_token="token", expires_in=3600)
    mock_data_provider.trigger_extraction.return_value = ExtractionJob(request_id="123", status="PROCESSING")
    
    use_case = TriggerExtractionUseCase(mock_auth_provider, mock_data_provider)
    request = TriggerExtractionRequest(description="test")
    
    # Act
    result = use_case.execute(request)
    
    # Assert
    assert result.request_id == "123"
    mock_auth_provider.get_server_to_server_token.assert_called_once()
    mock_data_provider.trigger_extraction.assert_called_once()

def test_check_extraction_status_use_case(mock_auth_provider, mock_data_provider):
    # Arrange
    mock_auth_provider.get_server_to_server_token.return_value = APSToken(access_token="token", expires_in=3600)
    mock_data_provider.get_extraction_status.return_value = ExtractionStatusResponse(
        request_id="123", status="SUCCESS", extraction_url="https://download.com"
    )
    
    use_case = CheckExtractionStatusUseCase(mock_auth_provider, mock_data_provider)
    
    # Act
    result = use_case.execute("123")
    
    # Assert
    assert result.status == "SUCCESS"
    assert result.extraction_url == "https://download.com"

def test_process_extraction_use_case(mock_storage_provider, mock_settings):
    # Arrange
    mock_storage_provider.upload_stream.return_value = "gs://fake_bucket/test.zip"
    use_case = ProcessExtractionUseCase(mock_storage_provider, mock_settings)
    request = ProcessExtractionRequest(request_id="123", extraction_url="https://fake.url")
    
    mock_response = MagicMock()
    mock_response.headers = {"content-length": "1048576"} # 1MB
    mock_response.raw = MagicMock()
    mock_response.__enter__.return_value = mock_response
    
    with patch("requests.get", return_value=mock_response):
        # Act
        result = use_case.execute(request)
        
        # Assert
        assert result.request_id == "123"
        assert result.size_processed_mb == 1.0
        mock_storage_provider.upload_stream.assert_called_once()

@patch("app.application.use_cases_etl.storage.Client")
@patch("zipfile.ZipFile")
def test_process_etl_use_case(mock_zipfile, mock_storage_client, mock_settings, mock_bq_adapter):
    # Arrange
    use_case = ProcessETLUseCase(mock_settings, mock_bq_adapter)
    
    mock_bucket = MagicMock()
    mock_blob = MagicMock()
    mock_storage_client.return_value.bucket.return_value = mock_bucket
    mock_bucket.blob.return_value = mock_blob
    mock_blob.download_as_bytes.return_value = b"fake_zip_content"
    
    mock_zip = mock_zipfile.return_value.__enter__.return_value
    mock_zip.namelist.return_value = ["test.csv", "other.txt"]
    mock_zip.open.return_value.__enter__.return_value = MagicMock()
    
    # Act
    result = use_case.execute("gs://bucket/file.zip")
    
    # Assert
    assert result["status"] == "ETL Completed"
    mock_bq_adapter.load_csv_from_stream.assert_called_once()
