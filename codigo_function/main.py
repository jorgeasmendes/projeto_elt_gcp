import os
import requests
import google.auth
from google.auth.transport.requests import Request
from google.cloud import bigquery

def trigger_dataflow_job(request):
    try:
        # Autentica com Google Cloud
        credentials, project_id = google.auth.default()
        credentials.refresh(Request())
        access_token = credentials.token

        # Inicializa cliente do BigQuery
        bq_client = bigquery.Client(credentials=credentials, project=project_id)

        #Pegar argumentos da função: frequency (para nomear o job), dataset (onde serão armazenados os dados) e mongo_tables/pg_tables (tabelas carregadas)
        request_json = request.get_json(silent=True)
        if not request_json:
            return {"message": "O corpo da requisição precisa estar em formato JSON válido."}, 400

        dataset = request_json.get("dataset")
        mongo_tables = request_json.get("mongo_tables", [])
        pg_tables = request_json.get("pg_tables", [])
        frequency = request_json.get("frequency")

        if frequency not in ["hour", "day"]:
            return {"message": "Parâmetro 'frequency' deve ser 'hour' ou 'day'."}, 400
        if not dataset or not isinstance(dataset, str):
            return {"message": "Parâmetro 'dataset' é obrigatório e deve ser uma string."}, 400

        #Outras variáveis
        region = 'us-east4'
        # URL da API do Dataflow
        dataflow_template_url = f"https://dataflow.googleapis.com/v1b3/projects/{project_id}/locations/{region}/flexTemplates:launch"
        results = []
        #Lista de tabelas que precisam usar função de correção de campos double com valor NaN (para uso de função UDF e máquina de worker mais potente)
        fix_json_tables = ["vouchers", "schedule", "areas"]

        # Processar MongoDB tables
        for table in mongo_tables:
            #TRUNCAR tabela de destino
            table_id = f"{project_id}.{dataset}.bronze_mongo_{table}"
            truncate_query = f"TRUNCATE TABLE `{table_id}`"

            try:
                bq_client.query(truncate_query).result()
                print(f"Tabela {table_id} truncada com sucesso.")
            except Exception as e:
                results.append({"table": table, "source": "mongo", "message": "Erro ao truncar", "error": str(e)})

            # Parâmetros do job do Dataflow. É preciso ajustar o nome do job para não dar erro (dataflow não aceita maiúsculas nem _)
            fix_table_name = table.lower().replace("_", "-")
            job_name = f"load-job-{fix_table_name}-{frequency}"

            body = {
                "launchParameter": {
                    "jobName": job_name,
                    "containerSpecGcsPath": "gs://dataflow-templates/2025-08-12-00_RC00/flex/MongoDB_to_BigQuery",
                    "parameters": {
                        "mongoDbUri": os.environ["MONGO_URI"],
                        "database": "singu",
                        "collection": table,
                        "outputTableSpec": f"{project_id}:{dataset}.bronze_mongo_{table}",
                        "userOption": "JSON"
                    },
                    "environment": {
                        "workerRegion": region,
                        "network": "bluma-pipeline-vpc",
                        "subnetwork": "regions/us-east4/subnetworks/bluma-pipeline-subnet-east",
                        "serviceAccountEmail": "bluma-pipeline@singu-80b9b.iam.gserviceaccount.com",
                        "stagingLocation": f"gs://dataflow-staging-us-east4-1019187824662/staging/template_launches/{table}-{frequency}/job_object",
                        "tempLocation": f"gs://dataflow-staging-us-east4-1019187824662/{table}-{frequency}/tmp",
                        "ipConfiguration": "WORKER_IP_PRIVATE"
                    }
                }
            }

            #Parâmetros das tabelas que precisam de correção de double com valor NaN
            if table in fix_json_tables:
                body["launchParameter"]["environment"]["machineType"] = "n2-standard-4"
                body["launchParameter"]["parameters"]["javascriptDocumentTransformFunctionName"] = "fixJson"
                body["launchParameter"]["parameters"]["javascriptDocumentTransformGcsPath"] = "gs://dataflow-bluma/scripts-template/fixJson.js"

            # Iniciar job
            response = requests.post(dataflow_template_url, headers={
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json"
            }, json=body)

            if response.status_code == 200:
                job_info = response.json()
                results.append({
                    "table": table,
                    "source": "mongo",
                    "message": "Job MongoDB iniciado com sucesso!",
                    "jobId": job_info.get("job", {}).get("id", "desconhecido")
                })
            else:
                results.append({
                    "table": table,
                    "source": "mongo",
                    "message": "Erro ao iniciar o job MongoDB",
                    "error": response.text
                })

        #Pegar variáveis do secrets
        secrets = os.environ.get("SECRETS", "")
        keys_pairs = [key_pair for key_pair in secrets.split('\n')]
        def get_secret(searched_key):
            for pair in keys_pairs:
                key = pair.split('=')[0] 
                value = pair.split('=')[1] 
                if searched_key == key:
                    return value
            return 'None'

        PSQL_HOST = get_secret('PSQL_HOST')
        PSQL_NAME = get_secret('PSQL_NAME')
        PSQL_USER = get_secret('PSQL_USER')
        PSQL_PORT = get_secret('PSQL_PORT')
        PSQL_PASSWORD = get_secret('PSQL_PASSWORD')

        # Processar PostgreSQL tables
        for table in pg_tables:
            #TRUNCAR tabela de destino
            table_id = f"{project_id}.{dataset}.bronze_pg_{table}"
            truncate_query = f"TRUNCATE TABLE `{table_id}`"
            try:
                bq_client.query(truncate_query).result()
                print(f"Tabela {table_id} truncada com sucesso.")
            except Exception as e:
                results.append({"table": table, "source": "pg", "message": "Erro ao truncar", "error": str(e)})

            job_name = f"load-job-{table.lower().replace('_','-')}-{frequency}"
            pg_template_url = f"https://dataflow.googleapis.com/v1b3/projects/{project_id}/locations/{region}/templates:launch"

            parameters = {
                "driverClassName": "org.postgresql.Driver",
                "driverJars": "gs://dataflow-bluma/jdbc-driver/postgresql-42.7.8.jar",
                "connectionURL": f"jdbc:postgresql://{PSQL_HOST}:{PSQL_PORT}/{PSQL_NAME}",
                "username": PSQL_USER,
                "password": PSQL_PASSWORD,
                "query": f"SELECT * FROM {table}",
                "outputTable": table_id,
                "bigQueryLoadingTemporaryDirectory": f"gs://dataflow-staging-us-east4-1019187824662/{table}-{frequency}/tmp"
            }

            pg_body = {
                "jobName": job_name,
                "parameters": parameters,
                "environment": {
                    "tempLocation": f"gs://dataflow-staging-us-east4-1019187824662/{table}-{frequency}/tmp",
                    "zone": f"{region}-a",
                    "ipConfiguration": "WORKER_IP_PRIVATE",
                    "subnetwork": "regions/us-east4/subnetworks/bluma-pipeline-subnet-east",
                    "serviceAccountEmail": "bluma-pipeline@singu-80b9b.iam.gserviceaccount.com"
                }
            }

            response = requests.post(pg_template_url, headers={
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json"
            }, params={
                "gcsPath": "gs://dataflow-templates/2025-09-16-00_RC00/Jdbc_to_BigQuery"
            }, json=pg_body)

            if response.status_code == 200:
                job_info = response.json()
                results.append({
                    "table": table,
                    "source": "postgres",
                    "message": "Job PostgreSQL iniciado com sucesso!",
                    "jobId": job_info.get("job", {}).get("id", "desconhecido")
                })
            else:
                results.append({
                    "table": table,
                    "source": "postgres",
                    "message": "Erro ao iniciar job PostgreSQL",
                    "error": response.text
                })

        return {"results": results}, 200

    except Exception as e:
        return {"message": "Erro inesperado", "error": str(e)}, 500
