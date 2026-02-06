from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from enum import Enum

class APSToken(BaseModel):
    """
    Entidad de Dominio que representa el Token de Acceso.
    Cumple con el principio de Responsabilidad Única (SRP).
    """
    model_config = ConfigDict(extra='ignore')

    access_token: str = Field(..., description="El JWT token retornado por APS")
    expires_in: int = Field(..., description="Tiempo de vida en segundos (usualmente 3599)")
    token_type: str = Field(default="Bearer", description="Tipo de token")
    scope: Optional[str] = Field(None, description="Scopes otorgados al token")

class ErrorResponse(BaseModel):
    detail: str

# --- Data Connector Models ---

class ExtractionServiceGroup(str, Enum):
    ALL = "all"
    ADMIN = "admin"
    ISSUES = "issues"
    COST = "cost"
    RFI = "rfis"
    SUBMITTALS = "submittals"
    LOCATIONS = "locations"

class TriggerExtractionRequest(BaseModel):
    description: str = Field(default="Extracción automática GCP Pipeline")
    service_groups: List[ExtractionServiceGroup] = Field(default=[ExtractionServiceGroup.ALL])

class ExtractionJob(BaseModel):
    request_id: str = Field(..., description="ID único del trabajo de extracción")
    status: str = Field(default="PROCESSING", description="Estado inicial")
    created_at: Optional[str] = None

class ExtractionStatusResponse(BaseModel):
    request_id: str
    status: str = Field(..., description="Ej: PROCESSING, SUCCESS, FAILED")
    message: Optional[str] = None
    extraction_url: Optional[str] = Field(None, description="URL firmada de descarga (Solo si status=SUCCESS)")
    expires_at: Optional[str] = None

class ProcessExtractionRequest(BaseModel):
    request_id: str
    extraction_url: str = Field(..., description="URL firmada proveniente de APS (Step 2)")

class ProcessExtractionResult(BaseModel):
    request_id: str
    status: str = "COMPLETED"
    gcs_path: str
    size_processed_mb: float
