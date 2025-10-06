# Descrição
O arquivo contido nessa pasta (workflow.yml) é equivalente ao do Workflow que roda job do Dataflow para fazer append de registros recentes da schedule e se o job conclui com sucesso, roda a query no Dataform para materializar a tabela filtrando duplicatas pela data da última inserção. 
Variáveis de ambiente: MONGO_URI

# Como agendar a execução da função com Cloud Scheduler
Após criar a função, é preciso criar um novo job do Cloud Scheduler com as seguintes configurações:

Tipo de destino: HTTP

URL: [a URL de invocação que é gerada ao criar o workflow e pode ser obtida na aba Detalhes]

Método HTTP: POST

Cabeçalhos HTTP:
    Nome1: Content-Type 
    Valor1: application/json
    Nome2: User-Agent
    Valor2: Google-Cloud-Scheduler

Corpo: [Aqui são definidos os parâmetros de execução do workflow, dentro de um dicionário com as chaves "dataset", "days_fresh" e "dataform_tag". "dataset" é o dataset do bigquery onde serão carregados os dados recentes da schedule; "days_fresh" é o número de dias atrás da coluna date que serão considerados para filtrar os dados; "dataform_tag" é a tag dos jobs Dataform referentes à materialização da tabela schedule. Segue abaixo um exemplo com a formatação correta. Repare que os argumentos são passados dentro do campo argument e, por isso, precisam ter as aspas escapadas para ficar corretamente no formato json.]
{"argument": "{\"dataset\": \"testes_template\", \"days_fresh\": 30, \"dataform_tag\": \"schedule_test\"}","callLogLevel":"LOG_ERRORS_ONLY"}

Cabeçalho do Auth: Adicionar token OAuth

Escopo: https://www.googleapis.com/auth/cloud-platform
