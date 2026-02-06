import sys
from app.infrastructure.config import get_settings
from app.infrastructure.bigquery_client import BigQueryAdapter
from app.application.use_cases_etl import ProcessETLUseCase

def run_job():
    # Argumentos desde línea de comandos (pasados por Workflows)
    # python -m app.job_runner gs://bucket/ruta/archivo.zip
    if len(sys.argv) < 2:
        print("Error: Se requiere la URI de GCS como argumento")
        sys.exit(1)
        
    gcs_uri = sys.argv[1]
    
    settings = get_settings()
    bq_adapter = BigQueryAdapter(settings)
    use_case = ProcessETLUseCase(settings, bq_adapter)
    
    print(f"--- Iniciando Job ETL para: {gcs_uri} ---")
    try:
        result = use_case.execute(gcs_uri)
        print(f"--- Éxito: {result} ---")
    except Exception as e:
        print(f"--- Error Fatal en Job: {e} ---")
        sys.exit(1)

if __name__ == "__main__":
    run_job()
