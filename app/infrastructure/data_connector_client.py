import requests
from fastapi import HTTPException
from app.domain.ports import DataConnectorProvider
from app.domain.models import (
    APSToken,
    TriggerExtractionRequest,
    ExtractionJob,
    ExtractionStatusResponse,
)
from app.infrastructure.config import Settings

class APSDataConnectorAdapter(DataConnectorProvider):
    def __init__(self, settings: Settings):
        self.settings = settings

    def trigger_extraction(self, token: APSToken, request: TriggerExtractionRequest) -> ExtractionJob:
        # Construcción de URL: /accounts/{accountId}/requests
        # Convertimos HttpUrl a str para compatibilidad con requests
        base_url = str(self.settings.APS_DATA_CONNECTOR_URL).rstrip('/')
        url = f"{base_url}/{self.settings.ACC_ACCOUNT_ID}/requests"
        
        headers = {
            "Authorization": f"Bearer {token.access_token}",
            "Content-Type": "application/json"
        }

        # Payload específico de Autodesk Data Connector API
        payload = {
            "description": request.description,
            "serviceGroups": [sg.value for sg in request.service_groups]
        }
        
        # Si service_groups contiene 'all', algunas versiones de la API prefieren tratarlo especial
        # pero según la especificación del usuario, si "all" está presente, lo mantenemos o ajustamos.
        # Aquí seguimos la lógica sugerida por el usuario:
        if "all" in [sg.value for sg in request.service_groups]:
             # Opcional: ajustar según comportamiento observado de la API
             pass

        try:
            response = requests.post(url, headers=headers, json=payload, timeout=10)
            
            if response.status_code in [200, 201, 202]:
                data = response.json()
                # Mapeamos la respuesta cruda de Autodesk a nuestra Entidad de Dominio
                return ExtractionJob(
                    request_id=data.get("id"),
                    status=data.get("status", "PROCESSING"),
                    created_at=data.get("createdAt")
                )
            
            raise HTTPException(
                status_code=response.status_code,
                detail=f"Error iniciando extracción en ACC: {response.text}"
            )

        except requests.RequestException as e:
            raise HTTPException(
                status_code=503,
                detail=f"Fallo de conexión con Data Connector API: {str(e)}"
            )

    def get_extraction_status(self, token: APSToken, request_id: str) -> ExtractionStatusResponse:
        # URL: /accounts/{accountId}/requests/{requestId}
        base_url = str(self.settings.APS_DATA_CONNECTOR_URL).rstrip("/")
        url = f"{base_url}/{self.settings.ACC_ACCOUNT_ID}/requests/{request_id}"

        headers = {
            "Authorization": f"Bearer {token.access_token}",
            "Content-Type": "application/json",
        }

        try:
            response = requests.get(url, headers=headers, timeout=10)

            if response.status_code == 200:
                data = response.json()

                status_code = data.get("status")
                download_url = None

                # Lógica para extraer la URL si está listo
                if status_code == "SUCCESS":
                    # Ajustamos para buscar la URL firmada de AWS S3 que devuelve Autodesk
                    download_url = data.get("url") or data.get("signedUrl")

                return ExtractionStatusResponse(
                    request_id=data.get("id"),
                    status=status_code,
                    message=data.get("description"),
                    extraction_url=download_url,
                    expires_at=data.get("expiresAt"),
                )

            elif response.status_code == 404:
                raise HTTPException(
                    status_code=404, detail="El ID de extracción no existe en ACC."
                )

            raise HTTPException(
                status_code=response.status_code,
                detail=f"Error consultando estado: {response.text}",
            )

        except requests.RequestException as e:
            raise HTTPException(
                status_code=503, detail=f"Error de conexión con ACC: {str(e)}"
            )
