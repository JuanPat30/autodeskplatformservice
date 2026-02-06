# APS Data Connector ETL Pipeline

Microservicio hexagonal desarrollado en Python (FastAPI) diseñado para orquestar la extracción de datos masivos desde Autodesk Construction Cloud (ACC) hacia Google Cloud Platform (GCS y BigQuery).

## 🏛 Arquitectura Hexagonal (Ports & Adapters)

El proyecto implementa una arquitectura limpia que garantiza el desacoplamiento entre la lógica de negocio y las tecnologías de infraestructura.

-   **Domain**: Entidades de negocio (`ExtractionJob`, `APSToken`) e interfaces (`AuthProvider`, `DataConnectorProvider`, `StorageProvider`).
-   **Infrastructure**: Implementaciones concretas (Adaptadores) para APS, GCS y BigQuery.
-   **Application**: Casos de uso que orquestan el flujo y una `ServiceFactory` para la inyección de dependencias.
-   **Interfaces**: 
    -   **API REST**: Expone el control del pipeline.
    -   **Job Runner**: Punto de entrada para procesos batch (Cloud Run Jobs).

## 🚀 El Pipeline ETL (4 Pasos)

El flujo de datos está diseñado para ser eficiente en memoria y escalable mediante streaming.

1.  **Trigger (API)**: Solicita a Autodesk iniciar la extracción masiva de datos de ACC.
2.  **Status Polling (API)**: Monitorea el estado del trabajo hasta obtener una URL firmada de descarga.
3.  **Process (API)**: Transfiere el ZIP desde Autodesk a GCS mediante un "Pipe" de streaming (sin descargar a disco local).
4.  **ETL Load (Job)**: Worker que descomprime el ZIP en memoria y carga los CSVs directamente a BigQuery.

---

## 📡 Documentación de la API

### 1. Autenticación
-   **`POST /auth/token`**
    -   **Propósito**: Obtener un token OAuth2 2-Legged para interactuar con APS.
    -   **Respuesta**: `access_token`, `expires_in`.

### 2. Extracción (Data Connector)
-   **`POST /extraction/trigger`**
    -   **Propósito**: Inicia el proceso asíncrono en ACC.
    -   **Body**: 
        ```json
        { "description": "ETL Diario", "service_groups": ["all"] }
        ```
    -   **Respuesta**: `request_id` (UUID).

-   **`GET /extraction/status/{request_id}`**
    -   **Propósito**: Consultar estado.
    -   **Respuesta**: Si el status es `SUCCESS`, devuelve la `extraction_url`.

-   **`POST /extraction/process`**
    -   **Propósito**: Streaming del ZIP hacia el Bucket de GCS.
    -   **Body**: 
        ```json
        { "request_id": "uuid", "extraction_url": "https://..." }
        ```
    -   **Respuesta**: `gcs_path` (gs://bucket/...), `size_processed_mb`.

---

## 🏗 Cloud Run Jobs (ETL Worker)

Para el procesamiento pesado (ETL) que no debe bloquear el ciclo HTTP, se utiliza un script dedicado.

### Ejecución Local
```bash
python -m app.job_runner gs://mi-bucket/acc-exports/2026/02/06/request_id.zip
```
**Funcionamiento técnico:**
1.  Descarga el ZIP desde GCS a un buffer de memoria.
2.  Usa `zipfile` para iterar sobre los archivos CSV internos.
3.  Usa el cliente de BigQuery para cargar cada CSV mediante un `LoadJob` con autodetección de esquema.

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

## 🧪 Pruebas con Postman

Se incluyen dos archivos en la raíz para facilitar las pruebas:
1.  `postman_collection.json`: Contiene todas las peticiones configuradas.
2.  `postman_environment.json`: Define las variables `base_url`, `request_id` y `extraction_url`.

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
