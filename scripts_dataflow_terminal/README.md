# Descrição
Comandos para rodar no shell do GCP que iniciam jobs de carregamento das tabelas do MongoDB para o BigQuery no Dataflow.

## rodar_dataflow_geral
O arquivo "rodar_dataflow_geral" tem as variáveis DATASET (dataset onde a carga será feita) e TABLES (nomes das tabelas a serem carregadas entre aspas e separadas por espaço) e realiza o truncamento das tabelas no dataset escolhido e em seguida uma carga total.

## rodar_dataflow_fix_json
O arquivo "rodar_dataflow_fix_json" é similar ao anterior, mas acrescenta a função Javascript fixJson que conserta erros em campos numéricos com valores NaN. Isso é necessário em algumas tabelas para evitar falhas no carregamento.

## rodar_dataflow_schedule_filter
O arquivo "rodar_dataflow_schedule_filter" não possui a variável TABLES porque só atua na schedule. Além da função fixJson, acrescenta um filtro para pegar apenas dados com campo "date" superior a determinado número de meses atrás (no arquivo está com 2 meses). Ele também não tem a linha que trunca a tabela, realizando, portanto um append.

# Parâmetros de lançamento dos jobs com descrição do parâmetro e exemplo de uso
-project: Nome do projeto 

-template-file-gcs-location: Endereço do arquivo que contém o template utilizado -> Ex: gs://dataflow-templates/2025-08-12-00_RC00/flex/MongoDB_to_BigQuery

-region: Região do projeto -> Ex: us-east4

-worker-region: Região do worker -> Ex: us-east4

-network: Rede -> Ex: minha-vpc

-subnetwork: Subrede -> Ex: regions/us-east4/subnetworks/minha-subnet-east

-service-account-email: Conta de serviço -> minha-conta-servico@meu-projeto.iam.gserviceaccount.com

-disable-public-ips: Necessário para que os workers utilizem os ips da subrede, autorizados a acessar nosso banco de dados. Sem esse argumento, o processo falha por erro de autenticação no banco de dados.

-worker-machine-type: Tipo de máquina. Opcional, definido apenas para os jobs que usam função UDF de correção de valores NaN. Eventualmente, podemos revisar essa necessidade -> n2-standard-4

-staging-location: Endereço da pasta no Cloud Storage onde serão armazenados alguns dados de staging necessários ao job 

-temp-location: Endereço da pasta no Cloud Storage onde serão armazenados alguns dados temporários necessários ao job 

-parameters: Parâmetros específicos do template. No script shell são separados por vírgulas.
    -mongoDbUri: Endereço do banco de dados Mongo, com usuário e senha de autenticação
    -database: Nome do Banco de dados 
    -collection: Nome da collection que será carregada
    -outputTableSpec: Nome da tabela do BigQuery onde serão carregados os dados. Precisa estar nesse formato com nome do projeto, datadaset e nome da tabela -> "projeto:dataset.tabela"
    -userOption: Formato de saída dos dados. Pode ser NONE (cada registro como uma coluna Json em formato string), JSON (cada registro como uma coluna em formato Json) ou FLATTEN (Tentativa de colocar cada campo em uma coluna, maior chance de erros). Como usamos função de transformação de valores NaN, precisamos da saída em JSON -> "JSON"
    -javascriptDocumentTransformFunctionName: Nome da função UDF que usamos para transformar dados NaN em null -> "fixJson"
    -javascriptDocumentTransformGcsPath: Localização da função UDF no Cloud Storage
    -filter: Filtro para pegar só uma parte dos dados da tabela. Utilizamos apenas na schedule quando queremos pegar apenas os dados mais recentes