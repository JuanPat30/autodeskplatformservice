import requests
from fastapi import HTTPException, status
from app.domain.ports import AuthProvider
from app.domain.models import APSToken
from app.infrastructure.config import Settings

class AutodeskAuthProvider(AuthProvider):
    def __init__(self, settings: Settings):
        self.settings = settings

    def get_server_to_server_token(self) -> APSToken:
        """
        Solicita un token 2-legged a Autodesk Platform Services.
        Sigue la recomendación de enviar credenciales en el body.
        """
        headers = {
            "Content-Type": "application/x-www-form-urlencoded",
            "Accept": "application/json"
        }
        
        data = {
            "client_id": self.settings.APS_CLIENT_ID,
            "client_secret": self.settings.APS_CLIENT_SECRET,
            "grant_type": "client_credentials",
            "scope": self.settings.APS_SCOPES
        }

        try:
            # Convertimos HttpUrl a str para compatibilidad con requests
            response = requests.post(
                str(self.settings.APS_AUTH_URL),
                headers=headers,
                data=data,
                timeout=10
            )
            
            # Si hay error en la respuesta (4xx, 5xx), lanzamos excepción
            if response.status_code != 200:
                raise HTTPException(
                    status_code=response.status_code,
                    detail=f"APS Identity Error: {response.text}"
                )
                
            return APSToken(**response.json())

        except requests.RequestException as e:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=f"Error de conexión con Autodesk: {str(e)}"
            )
