DATASET="meu_dataset"
FILTER_DATE=$(date -u -d "-1 months" '+%Y-%m-%dT00:00:00Z')
SUFIXO=$(date +%Y%m%d-%H%M)
FILTER="{\"date\": {\"\$gte\": {\"\$date\": \"${FILTER_DATE}\"}}}"
bq query --use_legacy_sql=false "TRUNCATE TABLE \`projeto.${DATASET}.schedule\`"
gcloud dataflow flex-template run "teste-template-schedule-shell-$SUFIXO" \
  --project=projeto \
  --template-file-gcs-location=gs://dataflow-templates/2025-08-12-00_RC00/flex/MongoDB_to_BigQuery \
  --region=us-east4 \
  --worker-region=us-east4 \
  --network=minha-rede \
  --subnetwork=regions/us-east4/subnetworks/minha-subrede \
  --service-account-email=conta-servico@projeto.iam.gserviceaccount.com \
  --disable-public-ips \
  --staging-location=gs://minha-pasta/${table}-$SUFIXO/job_object \
  --temp-location=gs://minha-pasta/${table}-$SUFIXO/tmp \
  --worker-machine-type=n2-standard-4 \
  --parameters \
mongoDbUri="${MONGO_URI}",\
database="meudatabase",\
collection="schedule",\
outputTableSpec="projeto:${DATASET}.schedule",\
userOption="JSON",\
javascriptDocumentTransformFunctionName="fixJson",\
javascriptDocumentTransformGcsPath="gs://minhapasta/fixJson.js"
filter="$FILTER"