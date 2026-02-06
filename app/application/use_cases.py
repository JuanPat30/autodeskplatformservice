from app.domain.ports import AuthProvider, DataConnectorProvider
from app.domain.models import (
    TriggerExtractionRequest,
    ExtractionJob,
    ExtractionStatusResponse,
)

class TriggerExtractionUseCase:
    """
    Application Service.
    Orquesta la obtención de credenciales y la ejecución de la solicitud de extracción.
    """
    def __init__(self, auth_provider: AuthProvider, data_provider: DataConnectorProvider):
        self.auth_provider = auth_provider
        self.data_provider = data_provider

    def execute(self, request: TriggerExtractionRequest) -> ExtractionJob:
        # 1. Obtener Token válido (El AuthProvider se encarga de la lógica OAuth2)
        token = self.auth_provider.get_server_to_server_token()
        
        # 2. Llamar al Data Connector usando ese token
        job = self.data_provider.trigger_extraction(token, request)

        return job


class CheckExtractionStatusUseCase:
    """
    Application Service.
    Verifica si el trabajo en ACC ha finalizado y recupera la URL.
    """

    def __init__(self, auth_provider: AuthProvider, data_provider: DataConnectorProvider):
        self.auth_provider = auth_provider
        self.data_provider = data_provider

    def execute(self, request_id: str) -> ExtractionStatusResponse:
        # 1. Autenticación (Server-to-Server)
        token = self.auth_provider.get_server_to_server_token()

        # 2. Consulta al proveedor de datos
        status_response = self.data_provider.get_extraction_status(token, request_id)

        return status_response
