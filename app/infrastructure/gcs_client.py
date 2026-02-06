from google.cloud import storage
from app.domain.ports import StorageProvider
from app.infrastructure.config import Settings
from typing import BinaryIO
import logging

logger = logging.getLogger("uvicorn")

class GoogleCloudStorageAdapter(StorageProvider):
    def __init__(self, settings: Settings):
        self.settings = settings
        # Si corres esto localmente, necesitas tener tus credenciales de GCP configuradas
        # Si corres en Cloud Run, toma la identidad del servicio automáticamente.
        self.client = storage.Client()
        self.bucket = self.client.bucket(self.settings.GCP_BUCKET_NAME)

    def upload_stream(self, file_stream: BinaryIO, destination_path: str, content_type: str = "application/zip") -> str:
        blob = self.bucket.blob(destination_path)
        
        logger.info(f"Iniciando carga streaming a gs://{self.settings.GCP_BUCKET_NAME}/{destination_path}")
        
        # upload_from_file lee el stream hasta que se agota. 
        # No carga todo en RAM si el objeto file_stream es un generador/socket.
        blob.upload_from_file(
            file_stream, 
            content_type=content_type,
            timeout=600 # Timeout generoso para archivos grandes
        )
        
        return f"gs://{self.settings.GCP_BUCKET_NAME}/{destination_path}"
