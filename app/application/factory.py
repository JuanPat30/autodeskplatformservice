from typing import TYPE_CHECKING
from app.domain.ports import AuthProvider
from app.infrastructure.aps_client import AutodeskAuthProvider
from app.infrastructure.data_connector_client import APSDataConnectorAdapter
from app.infrastructure.gcs_client import GoogleCloudStorageAdapter
from app.infrastructure.config import Settings

if TYPE_CHECKING:
    from app.application.use_cases import (
        TriggerExtractionUseCase,
        CheckExtractionStatusUseCase,
    )
    from app.application.use_cases_process import ProcessExtractionUseCase

class ServiceFactory:
    """
    Factory Method Pattern.
    Centraliza la creación de los proveedores y casos de uso.
    """
    
    @staticmethod
    def create_auth_provider(settings: Settings) -> AuthProvider:
        return AutodeskAuthProvider(settings)

    @staticmethod
    def create_trigger_use_case(settings: Settings) -> "TriggerExtractionUseCase":
        auth_adapter = AutodeskAuthProvider(settings)
        data_adapter = APSDataConnectorAdapter(settings)

        from app.application.use_cases import TriggerExtractionUseCase

        return TriggerExtractionUseCase(auth_adapter, data_adapter)

    @staticmethod
    def create_check_status_use_case(settings: Settings) -> "CheckExtractionStatusUseCase":
        auth_adapter = AutodeskAuthProvider(settings)
        data_adapter = APSDataConnectorAdapter(settings)

        from app.application.use_cases import CheckExtractionStatusUseCase

        return CheckExtractionStatusUseCase(auth_adapter, data_adapter)

    @staticmethod
    def create_process_use_case(settings: Settings) -> "ProcessExtractionUseCase":
        # Solo necesitamos Storage Adapter aquí, no necesitamos Auth de Autodesk
        # porque la URL que nos pasan ya viene firmada (Signed URL).
        storage_adapter = GoogleCloudStorageAdapter(settings)

        from app.application.use_cases_process import ProcessExtractionUseCase

        return ProcessExtractionUseCase(storage_adapter, settings)
