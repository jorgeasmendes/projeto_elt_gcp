# Descrição
Os arquivos contidos nessa pasta (main.py e requirements.txt) são equivalentes aos da Função do Cloud Run para rodar jobs do Dataflow utilizando código Python. 
Ponto de entrada da função: trigger_dataflow_job


# Como agendar a execução da função com Cloud Scheduler
Após criar a função, é preciso criar um novo job do Cloud Scheduler com as seguintes configurações:

Tipo de destino: HTTP

URL: [a que é gerada ao criar a função]

Método HTTP: POST

Cabeçalhos HTTP:
    Nome1: Content-Type 
    Valor1: application/json
    Nome2: User-Agent
    Valor2: Google-Cloud-Scheduler

Corpo: [Aqui são definidos os parâmetros de execução da função, dentro de um dicionário com as chaves "frequency", "dataset", "mongo_tables" e "pg_tables". "frequency" pode ser "hour" ou "day" dependendo da frequência de atualização (é só para dar nome ao job dataflow e ajudar depois no monitoramento); "dataset" é o dataset do bigquery onde serão carregadas as tabelas; "mongo_tables" é a lista com o nome das tabelas do MongoDB a serem carregadas; "pg_tables" é a lista com o nome das tabelas do Postgres a serem carregadas. Segue abaixo um exemplo com a formatação correta]
{
"frequency": "hour",
"dataset": "testes_template",
"mongo_tables": ["clients",  "products"],
"pg_tables": ["assinaturas", "services"]
}