-- BRONZE: one streaming table per source feed, ingested incrementally with Auto Loader.
-- Everything is kept as landed (all columns as strings, no trimming), plus the source file and load time.
-- R3 (FAIL): a vendor schema change puts data in _rescued_data and stops the update (D-024).

CREATE OR REFRESH STREAMING TABLE bronze_coverage (
  CONSTRAINT r3_no_unexpected_columns EXPECT (_rescued_data IS NULL) ON VIOLATION FAIL UPDATE
)
COMMENT 'Raw coverage list from internal research management, as landed. Synthetic data.'
AS SELECT *, regexp_extract(_metadata.file_path, 'period=([0-9]{4}Q[0-9])', 1) AS _period_from_path,
          _metadata.file_path AS _source_file, current_timestamp() AS _ingested_at
FROM STREAM read_files('${landing_path}/coverage/', format => 'csv', header => true,
  inferColumnTypes => false, ignoreLeadingWhiteSpace => false, ignoreTrailingWhiteSpace => false,
  schemaEvolutionMode => 'rescue');

CREATE OR REFRESH STREAMING TABLE bronze_fundamentals (
  CONSTRAINT r3_no_unexpected_columns EXPECT (_rescued_data IS NULL) ON VIOLATION FAIL UPDATE
)
COMMENT 'Raw quarterly fundamentals from the fundamentals vendor, as landed (duplicates and gaps included). Synthetic data.'
AS SELECT *, regexp_extract(_metadata.file_path, 'period=([0-9]{4}Q[0-9])', 1) AS _period_from_path,
          _metadata.file_path AS _source_file, current_timestamp() AS _ingested_at
FROM STREAM read_files('${landing_path}/fundamentals/', format => 'csv', header => true,
  inferColumnTypes => false, ignoreLeadingWhiteSpace => false, ignoreTrailingWhiteSpace => false,
  schemaEvolutionMode => 'rescue');

CREATE OR REFRESH STREAMING TABLE bronze_estimates (
  CONSTRAINT r3_no_unexpected_columns EXPECT (_rescued_data IS NULL) ON VIOLATION FAIL UPDATE
)
COMMENT 'Raw consensus estimates from the estimates vendor, as landed (padded symbols included). Synthetic data.'
AS SELECT *, regexp_extract(_metadata.file_path, 'period=([0-9]{4}Q[0-9])', 1) AS _period_from_path,
          _metadata.file_path AS _source_file, current_timestamp() AS _ingested_at
FROM STREAM read_files('${landing_path}/estimates/', format => 'csv', header => true,
  inferColumnTypes => false, ignoreLeadingWhiteSpace => false, ignoreTrailingWhiteSpace => false,
  schemaEvolutionMode => 'rescue');

CREATE OR REFRESH STREAMING TABLE bronze_transcripts
COMMENT 'Raw earnings-call transcripts and summaries, one row per file. Synthetic data.'
AS SELECT value AS raw_text, regexp_extract(_metadata.file_path, 'period=([0-9]{4}Q[0-9])', 1) AS _period_from_path,
          _metadata.file_path AS _source_file, current_timestamp() AS _ingested_at
FROM STREAM read_files('${landing_path}/transcripts/', format => 'text', wholeText => true);

CREATE OR REFRESH STREAMING TABLE bronze_news (
  CONSTRAINT r3_no_unexpected_columns EXPECT (_rescued_data IS NULL) ON VIOLATION FAIL UPDATE
)
COMMENT 'Raw news items from the news feed, as landed (unknown tickers and late items included). Synthetic data.'
AS SELECT *, regexp_extract(_metadata.file_path, 'period=([0-9]{4}Q[0-9])', 1) AS _period_from_path,
          _metadata.file_path AS _source_file, current_timestamp() AS _ingested_at
FROM STREAM read_files('${landing_path}/news/', format => 'json', inferColumnTypes => false,
  schemaEvolutionMode => 'rescue');

CREATE OR REFRESH STREAMING TABLE bronze_manifests
COMMENT 'Raw control-total manifests, one row per feed per period. Synthetic data.'
AS SELECT *, regexp_extract(_metadata.file_path, 'period=([0-9]{4}Q[0-9])', 1) AS _period_from_path,
          _metadata.file_path AS _source_file, current_timestamp() AS _ingested_at
FROM STREAM read_files('${landing_path}/_manifests/', format => 'json', inferColumnTypes => false);
