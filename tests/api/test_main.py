import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock
from app.main import app, get_auth_provider
from app.domain.models import APSToken, ExtractionJob, ExtractionStatusResponse, ProcessExtractionResult

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_get_aps_token_endpoint(mock_auth_provider):
    # Arrange
    mock_auth_provider.get_server_to_server_token.return_value = APSToken(access_token="abc", expires_in=100)
    app.dependency_overrides[get_auth_provider] = lambda: mock_auth_provider
    
    # Act
    response = client.post("/auth/token")
    
    # Assert
    assert response.status_code == 200
    assert response.json()["access_token"] == "abc"
    app.dependency_overrides.clear()

def test_trigger_extraction_endpoint(mock_settings):
    # Usamos mock de factory o directamente del caso de uso
    with MagicMock() as mock_use_case:
        mock_use_case.execute.return_value = ExtractionJob(request_id="req123", status="PROCESSING")
        with MagicMock() as mock_factory:
            mock_factory.create_trigger_use_case.return_value = mock_use_case
            with pytest.MonkeyPatch.context() as mp:
                mp.setattr("app.main.ServiceFactory", mock_factory)
                
                response = client.post("/extraction/trigger", json={"description": "test"})
                
                assert response.status_code == 202
                assert response.json()["request_id"] == "req123"

def test_check_status_endpoint():
    with MagicMock() as mock_use_case:
        mock_use_case.execute.return_value = ExtractionStatusResponse(
            request_id="123", status="PROCESSING"
        )
        with MagicMock() as mock_factory:
            mock_factory.create_check_status_use_case.return_value = mock_use_case
            with pytest.MonkeyPatch.context() as mp:
                mp.setattr("app.main.ServiceFactory", mock_factory)
                
                response = client.get("/extraction/status/123")
                
                assert response.status_code == 200
                assert response.json()["status"] == "PROCESSING"

def test_process_extraction_endpoint():
    with MagicMock() as mock_use_case:
        mock_use_case.execute.return_value = ProcessExtractionResult(
            request_id="123", gcs_path="gs://bucket/file.zip", size_processed_mb=5.5
        )
        # Importamos ServiceFactory localmente en el endpoint, así que mockeamos la ruta completa
        with patch("app.application.factory.ServiceFactory.create_process_use_case", return_value=mock_use_case):
            response = client.post("/extraction/process", json={
                "request_id": "123",
                "extraction_url": "https://download.com"
            })
            
            assert response.status_code == 200
            assert response.json()["size_processed_mb"] == 5.5

from unittest.mock import patch
