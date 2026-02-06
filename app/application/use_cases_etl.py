import zipfile
import io
from google.cloud import storage
from app.infrastructure.bigquery_client import BigQueryAdapter
from app.infrastructure.config import Settings

class ProcessETLUseCase:
    def __init__(self, settings: Settings, bq_adapter: BigQueryAdapter):
        self.settings = settings
        self.bq_adapter = bq_adapter
        self.storage_client = storage.Client()

    def execute(self, gcs_uri: str):
        """
        1. Lee ZIP desde GCS
        2. Descomprime en memoria
        3. Carga tablas relevantes a BigQuery
        """
        # Parsear bucket y blob path desde gs://bucket/path/file.zip
        bucket_name = gcs_uri.split("/")[2]
        blob_name = "/".join(gcs_uri.split("/")[3:])
        
        bucket = self.storage_client.bucket(bucket_name)
        blob = bucket.blob(blob_name)
        
        # Descargamos el ZIP como bytes en memoria (Buffer)
        # Nota: Si el ZIP es > 1GB, conviene usar smart_open o streams más complejos.
        # Para ACC Exports estándar, suele caber en memoria de un contenedor de 2GB/4GB.
        zip_bytes = blob.download_as_bytes()
        
        with zipfile.ZipFile(io.BytesIO(zip_bytes)) as z:
            # Iteramos sobre los archivos dentro del ZIP
            for filename in z.namelist():
                
                # FILTRO: Solo procesamos los CSVs que nos interesan para no cargar basura
                # El nombre de la tabla será el nombre del archivo limpio (ej. admin_projects)
                if not filename.endswith(".csv"):
                    continue
                
                # Lógica de mapeo: 'admin_projects.csv' -> tabla 'projects'
                # Aquí puedes aplicar reglas de negocio
                table_name = filename.replace(".csv", "").replace("-", "_").lower()
                
                # Abrimos el archivo específico dentro del ZIP como stream
                with z.open(filename) as f:
                    print(f"Procesando {filename} -> Tabla {table_name}...")
                    self.bq_adapter.load_csv_from_stream(f, table_name)
                    
        return {"status": "ETL Completed", "source": gcs_uri}
