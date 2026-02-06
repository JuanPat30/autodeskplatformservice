import requests
from datetime import datetime
from fastapi import HTTPException
from app.domain.ports import StorageProvider
from app.domain.models import ProcessExtractionRequest, ProcessExtractionResult
from app.infrastructure.config import Settings

class ProcessExtractionUseCase:
    def __init__(self, storage_provider: StorageProvider, settings: Settings):
        self.storage_provider = storage_provider
        self.settings = settings

    def execute(self, request: ProcessExtractionRequest) -> ProcessExtractionResult:
        # 1. Definir la ruta de destino (Partitioning por fecha)
        # Estructura: prefix/YYYY/MM/DD/request_id.zip
        today = datetime.now()
        destination_path = (
            f"{self.settings.GCP_STORAGE_PATH_PREFIX}/"
            f"{today.year}/{today.strftime('%m')}/{today.strftime('%d')}/"
            f"{request.request_id}.zip"
        )

        # 2. Iniciar el Stream de descarga desde Autodesk (Sin bajar a disco)
        try:
            with requests.get(request.extraction_url, stream=True) as response:
                response.raise_for_status()
                
                # Obtener tamaño total para reporte (si el header existe)
                total_size = int(response.headers.get('content-length', 0))
                
                # 3. "Pipe" directo: Autodesk -> Memoria (Buffer) -> GCS
                # response.raw es un file-like object binario
                gcs_uri = self.storage_provider.upload_stream(
                    file_stream=response.raw,
                    destination_path=destination_path
                )

                return ProcessExtractionResult(
                    request_id=request.request_id,
                    gcs_path=gcs_uri,
                    size_processed_mb=round(total_size / (1024 * 1024), 2)
                )

        except requests.RequestException as e:
            raise HTTPException(status_code=502, detail=f"Error descargando desde APS: {str(e)}")
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error subiendo a GCS: {str(e)}")
