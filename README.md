# Descrição
Documentação dos processos e ferramentas usados na reconstrução do pipeline de dados da empresa Bluma utilizando o ecossistema GCP (Dataflow, Cloud Scheduler, Workflows, Cloud Functions e Dataform). O Datalake possui dados oriundos de bancos de dados Postgres e MongoDB, além de planilhas Google Sheets. O objetivo é sobretudo alimentar dashboards analíticos no Looker, mas também fornecer dados limpos, tratados e enriquecidos para outras áreas da empresa.
Obs: Evidentemente, os nomes de arquivos, pastas, tabelas e configurações foram alterados a fim de preservar a segurança e privacidade dos dados da empresa.

# Motivação
Percebi que o processo ETL que havia sido implantado anteriormente era excessivamente complexo e ineficiente. Toda a transformação dos dados ocorria dentro de um código Python com Apache Beam que estava consumindo muitos recursos computacionais nos jobs do Dataflow. Resolvi implantar um processo ELT com a carga dos dados sendo feita com os templates prontos do Dataflow para levar dados brutos para o BigQuery de forma mais simples e direta. Para realizar as transfomações nos dados (limpeza e enriquecimento) optei pelo Dataform, pela facilidade de integração com o ecossistema GCP. 

# Resultados
Houve uma melhora significativa na governança, observabilidade e facilidade de realizar transformações no pipeline, garantindo mais agilidade nas entregas da equipe de dados. Além disso, o custo mensal teve uma redução de 90%.

# Arquitetura da solução

## Camadas do Datalake no BigQuery
1) Camada Bronze: Tabelas com os dados brutos. 
Nas tabelas oriundas do Postgres, as colunas já estão com os tipos corretos (com exceção dos tipos de data que precisam vir como string para evitar erros e são posteriormente convertidas). As tabelas oriundas do MongoDB, possuem 3 colunas: id (id do registro no MongoDB), source_data (o registro completo em formato JSON) e timestamp (data e hora da carga dos dados no datalake). As tabelas referentes às planilhas Google Sheets, apenas referenciam as planilhas de origem com todas as colunas com o tipo STRING, a fim de evitar erros que quebram a tabela em caso de inserção manual incorreta nas planilhas de origem.
2) Camada Silver: Views que desdobram os registros JSON do MongoDB em colunas distintas, além de realizarem a renomeação e atribuição dos tipos corretos de cada coluna para todas as tabelas da camada bronze.
3) Camada Gold: Tabelas que materializam as views da camada Silver, além de criarem algumas colunas novas com eventuais agregações, enriquecimentos de dados e anonimização de dados sensíveis. Possui também tabelas analíticas com agregações de outras tabelas da camada Gold, além de tabelas da camada Silver de planilhas.

As camadas bronze e silver ficam em um dataset (com acesso restrito), e a camada gold em outro. Além de garantir uma melhor organização, isso garante que dados sensíveis fiquem protegidos.

## O pipeline ELT
### Tabelas em geral
1) Para praticamente todas as tabelas dos nossos bancos de dados, é disparada uma Cloud Function que trunca a tabela de destino no BigQuery e roda job Dataflow para realizar a carga dos dados atualizados. Essa function é disparada com o Cloud Scheduler, que passa como argumentos para a função: o dataset de destino, o nome das tabelas (tanto do MongoDB quanto do Postgres) e a frequência (hour ou day, apenas para fins de nomeação dos jobs dataflow e posterior monitoramento). Assim, temos flexibilidade para escolher diferentes intervalos de tempo de atualização para diferentes grupos de tabelas.

2) Os jobs Dataflow duram no máximo 10 minutos. Sendo assim, para materializar essas tabelas com os campos devidamente filtrados, transformados e enriquecidos (camada gold), são rodados jobs no Dataform 20min após o horário de início da Cloud Function respectiva (de modo a ter uma margem de erro). Para garantir que, caso o job dataflow falhe e a camada bronze fique vazia (porque foi truncada, mas não recebeu novos dados), a execução do Dataform não seja executada, cada execução é condicionada por um teste ('assertion') que verifica se a camada bronze contém dados. Se estiver vazia, a execução do Dataform para aquela tabela é suspensa. 

### Tabela Schedule
A tabela schedule é nossa tabela fato e demanda atualizações mais recorrentes. Como ela é muito grande e um full refresh no Dataflow demora cerca de 1h, a solução encontrada foi:

1) Realizar Full refresh diário juntamente com as demais tabelas de atualização diária. O Job Dataflow roda às 1h e o Dataform roda às 3h, para ter uma margem segura de término do job Dataflow.

2) Fazer append apenas dos dados recentes (coluna date com data maior ou igual a 30 dias atrás), pois nesse caso a duração do job é de cerca de 5min, e atualização incremental no job Dataform operando apenas sobre esse pequeno conjunto de dados. Além disso, registros de agendamentos anteriores a 30 dias atrás dificilmente tem algum update (e se por acaso isso ocorrer alguma vez, o full refresh diário corrige o registro já no dia seguinte). Para coordenar essas duas etapas, é utilizado o Workflow agendado com Cloud Scheduler a cada 20 minutos. Ele ativa o job Dataflow e aguarda o seu término. Se o Dataflow conclui com sucesso, dispara o job Dataform. O full refresh diário ajuda a manter a tabela sempre em um tamanho razoável, evitando duplicação cumulativa dos dados ao longo do tempo.

# Arquivos desse repositório
## diagrama_da_solucao.png
Presente na pasta raiz, é um diagrama que descreve de forma mais visual o desenho desta solução.

## fixJson.js
Função javascript salva no Cloud Storage que é utilizada nos jobs Dataflow para corrigir dados numéricos com valor NaN e que geram erro na migração para o BigQuery. A função converte valores 'NaN' para null utilizando regex. Essa função é colocada como parâmetro de função UDF, com o caminho do arquivo e o nome da função escritos como parâmetros no lançamento dos jobs Dataflow onde a função é necessária.

## /scripts_dataflow_terminal
Pasta que contém scripts para rodar diretamente os jobs do Dataflow do MongoDB com as configurações corretas. Foi o primeiro passo no desenho da solução e a parte mais complexa pelos diversos detalhes de configuração. Por isso, embora não seja efetivamente utilizado, é um bom material de consulta para entender os jobs Dataflow realizados. No README da pasta há também a descrição dos parâmetros dos jobs Dataflow do MongoDB.

## /codigo_function
Pasta que contém os códigos e configurações necessárias para criar a function que trunca as tabelas e roda jobs de carga total no dataflow. A função possui como argumentos o dataset onde serão carregadas as tabelas, as listas das tabelas e a frequência de carregamento (esta, apenas para nomear o job Dataflow e facilitar o monitoramento).

## /codigo_workflow
Pasta que contém o código e configurações necessárias para criar o workflow que roda o job Dataflow de carga de dados recentes na schedule e, em seguida, roda o job incremental no Dataform. Ele possui como argumentos o dataset de destino, o janela de dias para determinar o volume de dados a serem carregados e a tag dos jobs Dataform a serem executados.

## /exemplos_dataform
Pasta com alguns arquivos semelhantes aos utilizados nas transformações de dados com o Dataform.