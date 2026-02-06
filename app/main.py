from fastapi import FastAPI, Depends, status
from app.infrastructure.config import get_settings, Settings
from app.application.factory import ServiceFactory
from app.domain.ports import AuthProvider
from app.domain.models import (
    APSToken,
    ErrorResponse,
    TriggerExtractionRequest,
    ExtractionJob,
    ExtractionStatusResponse,
    ProcessExtractionRequest,
    ProcessExtractionResult,
)

# Inicialización de la App
settings = get_settings()

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Microservicio Hexagonal para Autenticación y Extracción de Datos de Autodesk (APS)."
)

# Dependency Injection del Provider
def get_auth_provider(settings: Settings = Depends(get_settings)) -> AuthProvider:
    return ServiceFactory.create_auth_provider(settings)

@app.get("/health", tags=["System"])
def health_check():
    return {"status": "ok", "environment": settings.ENVIRONMENT}

@app.post(
    "/auth/token", 
    response_model=APSToken, 
    tags=["Authentication"],
    responses={401: {"model": ErrorResponse}, 503: {"model": ErrorResponse}},
    summary="Obtener Token 2-Legged"
)
def get_aps_token(provider: AuthProvider = Depends(get_auth_provider)):
    """
    Obtiene un Access Token Server-to-Server (2-Legged) desde Autodesk.
    
    - **Grant Type**: Client Credentials
    - **Uso**: Backend processes, ETLs, Scripts de sistema.
    """
    return provider.get_server_to_server_token()

@app.post(
    "/extraction/trigger",
    response_model=ExtractionJob,
    status_code=status.HTTP_202_ACCEPTED,
    tags=["Data Connector"],
    summary="Paso 1: Solicitar Extracción Masiva"
)
def trigger_extraction_job(
    request: TriggerExtractionRequest,
    settings: Settings = Depends(get_settings)
):
    """
    Inicia el proceso asíncrono de extracción de datos en ACC.
    
    - Llama internamente a APS Auth para obtener token.
    - Solicita a Data Connector API la preparación de los archivos.
    - Devuelve un **request_id** que debe ser monitoreado.
    """
    use_case = ServiceFactory.create_trigger_use_case(settings)
    return use_case.execute(request)


@app.get(
    "/extraction/status/{request_id}",
    response_model=ExtractionStatusResponse,
    tags=["Data Connector"],
    summary="Paso 2: Consultar Estado (Polling)",
)
def check_extraction_status(request_id: str, settings: Settings = Depends(get_settings)):
    """
    Consulta el estado de un trabajo de extracción.

    - **PROCESSING**: El trabajo sigue en curso (Autodesk tarda ~20min - 2h).
    - **SUCCESS**: El trabajo terminó. **Incluye la 'extraction_url'** para descargar.
    - **FAILED**: Hubo un error en ACC.
    """
    use_case = ServiceFactory.create_check_status_use_case(settings)
    return use_case.execute(request_id)


@app.post(
    "/extraction/process",
    response_model=ProcessExtractionResult,
    tags=["Data Connector"],
    summary="Paso 3: Streaming Download -> Upload GCS",
)
def process_extraction_data(
    request: ProcessExtractionRequest, settings: Settings = Depends(get_settings)
):
    """
    Transfiere los datos desde Autodesk hacia Google Cloud Storage.

    - Recibe la **extraction_url** obtenida en el Paso 2.
    - Realiza un **Stream Pipe** (No guarda en disco local).
    - Guarda el ZIP crudo en el Bucket configurado.
    - Este proceso puede tomar varios minutos dependiendo del tamaño.
    """
    # Importar aquí para evitar dependencias circulares si están en archivos distintos
    from app.application.factory import ServiceFactory

    use_case = ServiceFactory.create_process_use_case(settings)
    return use_case.execute(request)
