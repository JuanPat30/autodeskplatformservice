from google.cloud import bigquery
from app.infrastructure.config import Settings
import logging

logger = logging.getLogger("uvicorn")

class BigQueryAdapter:
    def __init__(self, settings: Settings):
        self.client = bigquery.Client()
        self.dataset_id = f"{self.client.project}.{settings.BQ_DATASET_NAME}"
        
    def load_csv_from_stream(self, file_stream, table_name: str, schema: list = None):
        """
        Carga un stream (file-like) directamente a una tabla de BigQuery.
        """
        table_ref = f"{self.dataset_id}.{table_name}"
        
        job_config = bigquery.LoadJobConfig(
            source_format=bigquery.SourceFormat.CSV,
            skip_leading_rows=1, # Los CSV de Autodesk traen header
            autodetect=True,     # Detectar esquema automáticamente (o pasar schema manual)
            write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE, # Reemplazar datos diarios
            allow_quoted_newlines=True # Crítico para descripciones largas en Issues
        )

        try:
            logger.info(f"Iniciando carga a BigQuery tabla: {table_name}")
            load_job = self.client.load_table_from_file(
                file_stream,
                table_ref,
                job_config=job_config
            )
            
            load_job.result() # Esperar a que termine (Síncrono para el Job)
            
            logger.info(f"Carga completada: {load_job.output_rows} filas cargadas en {table_name}.")
            return load_job.output_rows
            
        except Exception as e:
            logger.error(f"Error cargando a BigQuery: {str(e)}")
            raise e
