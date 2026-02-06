# APS Data Connector ETL Pipeline

Microservicio hexagonal desarrollado en Python (FastAPI) diseñado para orquestar la extracción de datos masivos desde Autodesk Construction Cloud (ACC) hacia Google Cloud Platform (GCS y BigQuery).

## 🏛 Arquitectura y Flujos

El proyecto implementa una **Arquitectura Hexagonal (Ports & Adapters)** que garantiza el desacoplamiento entre la lógica de negocio y las tecnologías de infraestructura.

### Diagrama de Arquitectura (GCP + APS)

```mermaid
graph TD
    subgraph External_Services [Servicios Externos]
        APS[Autodesk APS]
        GCS[Google Cloud Storage]
        BQ[BigQuery]
    end

    subgraph API_Service [Cloud Run Service - API]
        Controller[FastAPI Controller]
        UC_Trigger[Trigger Extraction UC]
        UC_Status[Check Status UC]
        UC_Process[Process Streaming UC]
        
        Adapter_APS[APS Adapter]
        Adapter_GCS[GCS Adapter]
        
        Controller --> UC_Trigger
        Controller --> UC_Status
        Controller --> UC_Process
        
        UC_Trigger --> Adapter_APS
        UC_Status --> Adapter_APS
        UC_Process --> Adapter_GCS
    end

    subgraph Worker_Job [Cloud Run Job - ETL]
        JobRunner[Job Runner Script]
        UC_ETL[ETL Load UC]
        Adapter_BQ[BigQuery Adapter]
        
        JobRunner --> UC_ETL
        UC_ETL --> Adapter_BQ
    end

    %% Flujos de Información
    User((Workflow/User)) -->|HTTP POST/GET| Controller
    Adapter_APS <-->|Auth / Data| APS
    Adapter_GCS -->|Stream Upload| GCS
    UC_ETL <-->|Memory Unzip| GCS
    Adapter_BQ -->|Load Job| BQ
```

## 🚀 El Pipeline ETL (4 Pasos)

El flujo de datos está diseñado para ser eficiente en memoria y escalable mediante streaming.

1.  **Trigger (API)**: Solicita a Autodesk iniciar la extracción masiva de datos de ACC.
2.  **Status Polling (API)**: Monitorea el estado del trabajo hasta obtener una URL firmada de descarga.
3.  **Process (API)**: Transfiere el ZIP desde Autodesk a GCS mediante un "Pipe" de streaming (sin descargar a disco local).
4.  **ETL Load (Job)**: Worker que descarga el ZIP desde GCS, lo descomprime en memoria y carga los CSVs directamente a BigQuery.

---

## 📡 Documentación de la API

### 1. Autenticación
-   **`POST /auth/token`**: Obtiene un token OAuth2 2-Legged para interactuar con APS.

### 2. Extracción (Data Connector)
-   **`POST /extraction/trigger`**: Inicia el proceso asíncrono en ACC. Retorna un `request_id`.
-   **`GET /extraction/status/{request_id}`**: Consulta estado. Si es `SUCCESS`, devuelve la `extraction_url`.
-   **`POST /extraction/process`**: Streaming del ZIP desde Autodesk hacia el Bucket de GCS.

---

## 🏗 Cloud Run Jobs (ETL Worker)

Para el procesamiento pesado que no debe bloquear el ciclo HTTP, se utiliza un script dedicado.

### Ejecución Local
```bash
python -m app.job_runner gs://mi-bucket/acc-exports/2026/02/06/request_id.zip
```

---

## 🛠 Configuración (.env)

| Variable | Descripción |
| :--- | :--- |
| `APS_CLIENT_ID` | Client ID de tu App en APS. |
| `APS_CLIENT_SECRET` | Client Secret de tu App en APS. |
| `ACC_ACCOUNT_ID` | GUID de tu cuenta de ACC. |
| `GCP_BUCKET_NAME` | Bucket de destino para los archivos ZIP crudos. |
| `BQ_DATASET_NAME` | Dataset en BigQuery donde se crearán las tablas. |

---

## 🧪 Pruebas Unitarias y Cobertura

El proyecto cuenta con una suite de pruebas robusta que cubre casos de uso, adaptadores y endpoints.

### Ejecutar Tests
```bash
# Instalar dependencias de testing
pip install -r requirements.txt

# Ejecutar todos los tests
python -m pytest

# Ejecutar con reporte de cobertura
python -m pytest --cov=app tests/
```

---

## 📦 Despliegue con Docker

### API REST
```bash
docker build -t aps-etl-api .
docker run -p 8000:8000 --env-file .env aps-etl-api
```

### Cloud Run Job (Override entrypoint)
```bash
docker run --env-file .env aps-etl-api python -m app.job_runner gs://...
```
