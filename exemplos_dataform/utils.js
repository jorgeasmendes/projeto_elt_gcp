/*  Funções para extrair campos de JSON e converter para os tipos corretos  */
function json_datetime(fieldName) {
  return `DATETIME(SAFE.PARSE_TIMESTAMP('%b %d, %Y, %I:%M:%S %p', JSON_EXTRACT_SCALAR(source_data, '$.${fieldName}') ), "America/Sao_Paulo")`;
};

function json_date(fieldName) {
  return `DATE(SAFE.PARSE_TIMESTAMP('%b %d, %Y, %I:%M:%S %p', JSON_EXTRACT_SCALAR(source_data, '$.${fieldName}') ))`;
};

function json_float(fieldName) {
  return `SAFE_CAST(JSON_EXTRACT_SCALAR(source_data, '$.${fieldName}') AS FLOAT64) `
};

function json_int(fieldName) {
  return `SAFE_CAST(JSON_EXTRACT_SCALAR(source_data, '$.${fieldName}') AS INT64) `
};

function json_uint(fieldName) {
  return `SAFE_CAST(JSON_EXTRACT_SCALAR(source_data, '$.${fieldName}') AS UINT64) `
};

function json_bool(fieldName) {
  return `SAFE_CAST(JSON_EXTRACT_SCALAR(source_data, '$.${fieldName}') AS BOOL) `
};

function json_string(fieldName) {
  return `JSON_EXTRACT_SCALAR(source_data, '$.${fieldName}')`
};

/*  Funções para converter campos do postgres para os tipos corretos  */
function pg_datetime(fieldName) {
  return `SAFE_CAST(
            COALESCE(SAFE.PARSE_TIMESTAMP('%Y-%m-%dT%H:%M:%E*S%Ez', ${fieldName}),
                         SAFE.PARSE_TIMESTAMP('%Y-%m-%d %H:%M:%E*SZ', ${fieldName}))
            AS DATETIME)`
};

/*  Funções para converter campos de planilhas de string para os tipos corretos  */
function sheets_datetime(fieldName) {
  return `COALESCE(SAFE.PARSE_TIMESTAMP('%d/%m/%Y %H', ${fieldName}),
      SAFE.PARSE_TIMESTAMP('%Y-%m-%d %H:%M:%E*S', ${fieldName}),
      SAFE.PARSE_TIMESTAMP('%d/%m/%Y %H:%M:%S', ${fieldName}),
      SAFE.PARSE_TIMESTAMP('%Y-%m-%d %H:%M:%S', ${fieldName}),
      SAFE.PARSE_TIMESTAMP('%d/%m/%Y %H:%M', ${fieldName}))`;
};

function sheets_date(fieldName) {
  return `SAFE.PARSE_DATE('%d/%m/%Y', LEFT(${fieldName}, 10))`;
};

function sheets_float(fieldName) {
  return `SAFE_CAST(REPLACE(REPLACE(${fieldName}, '.', ''), ',', '.') AS FLOAT64)`;
};

function sheets_int(fieldName) {
  return `SAFE_CAST(REPLACE(REPLACE(${fieldName}, '.', ''), ',', '.') AS INT64)`;
};

function sheets_rs(fieldName) {
  return `COALESCE(SAFE_CAST(REPLACE(REPLACE(REPLACE(${fieldName}, '.', ''), ',', '.'), 'R$ ', '') AS FLOAT64),
              SAFE_CAST(REPLACE(REPLACE(REPLACE(${fieldName}, '.', ''), ',', '.'), 'R$', '') AS FLOAT64) )`;
};


function gender(fieldName) {
  return `CASE 
        WHEN LOWER(${fieldName}) LIKE '%f' OR
             LOWER(${fieldName}) LIKE '%fem%' OR
             LOWER(${fieldName}) LIKE '%mulher%' OR
             LOWER(${fieldName}) LIKE '%w' OR
             LOWER(${fieldName}) LIKE '%woman%' THEN 'M'
        WHEN LOWER(${fieldName}) LIKE '%m' OR
             LOWER(${fieldName}) LIKE '%male%' OR
             LOWER(${fieldName}) LIKE '%homem%' OR
             LOWER(${fieldName}) LIKE '%h' OR
             LOWER(${fieldName}) LIKE '%man%' OR
             LOWER(${fieldName}) LIKE '%men%' THEN 'H'
        WHEN TRIM(${fieldName}) = '' OR ${fieldName} IS NULL THEN 'Não informado'
        ELSE 'O' END`
};



    


module.exports = { json_datetime, json_date, json_float, json_int, json_uint, json_bool, json_string,
                    pg_datetime,
                    sheets_datetime, sheets_date, sheets_float, sheets_int, sheets_rs,
                    gender };