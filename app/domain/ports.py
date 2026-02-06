from abc import ABC, abstractmethod
from typing import BinaryIO
from app.domain.models import (
    APSToken,
    TriggerExtractionRequest,
    ExtractionJob,
    ExtractionStatusResponse,
)

class AuthProvider(ABC):
    """
    PORT (Interface).
    Define el contrato para obtener autenticación.
    Cumple con el Principio de Inversión de Dependencias (DIP).
    """
    
    @abstractmethod
    def get_server_to_server_token(self) -> APSToken:
        """Obtiene un token 2-legged para procesos server-side"""
        pass

class DataConnectorProvider(ABC):
    """
    PORT (Interface).
    Define el contrato para interactuar con ACC Data Connector.
    """
    
    @abstractmethod
    def trigger_extraction(self, token: APSToken, request: TriggerExtractionRequest) -> ExtractionJob:
        """Inicia un trabajo de extracción asíncrono en ACC"""
        pass

    @abstractmethod
    def get_extraction_status(self, token: APSToken, request_id: str) -> ExtractionStatusResponse:
        """Consulta el estado de una extracción específica en ACC"""
        pass


class StorageProvider(ABC):
    """
    PORT (Interface).
    Define el contrato para guardar archivos en la nube.
    """

    @abstractmethod
    def upload_stream(
        self,
        file_stream: BinaryIO,
        destination_path: str,
        content_type: str = "application/zip",
    ) -> str:
        """
        Sube un flujo de datos (file-like object) a la nube y retorna la ruta final.
        """
        pass
