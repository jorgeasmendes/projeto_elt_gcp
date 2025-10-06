DATASET="meu_dataset"
TABLES=("schedule" "clients")
SUFIXO=$(date +%Y%m%d-%H%M)
MONGO_URI="xxxxxxxxxxxxxx"
for table in "${TABLES[@]}"; do
bq query --use_legacy_sql=false "TRUNCATE TABLE \`projeto.${DATASET}.${table}\`"
gcloud dataflow flex-template run "teste-template-${table}-shell-$SUFIXO" \
  --project=projeto \
  --template-file-gcs-location=gs://dataflow-templates/2025-08-12-00_RC00/flex/MongoDB_to_BigQuery \
  --region=us-east4 \
  --worker-region=us-east4 \
  --network=minha-rede \
  --subnetwork=regions/us-east4/subnetworks/minha-subrede \
  --service-account-email=conta-servico@projeto.iam.gserviceaccount.com \
  --disable-public-ips \
  --worker-machine-type=n2-standard-4 \
  --staging-location=gs://minha-pasta/${table}-$SUFIXO/job_object \
  --temp-location=gs://minha-pasta/${table}-$SUFIXO/tmp \
  --parameters \
mongoDbUri="${MONGO_URI}",\
database="meudatabase",\
collection="${table}",\
outputTableSpec="projeto:${DATASET}.${table}",\
userOption="JSON",\
javascriptDocumentTransformFunctionName="fixJson",\
javascriptDocumentTransformGcsPath="gs://minhapasta/fixJson.js"
done