-- PhonePe Pulse in PostgreSQL. Run from the repository folder:
--   createdb phonepe && psql -d phonepe -f sql/01_schema_load.sql
DROP TABLE IF EXISTS agg_trans, agg_user, agg_merchant, map_trans CASCADE;
CREATE TABLE agg_trans    (state TEXT, year INT, quarter INT, transaction_type TEXT, count BIGINT, PRIMARY KEY (state, year, quarter, transaction_type));
CREATE TABLE agg_user     (state TEXT, year INT, quarter INT, registered_count BIGINT, PRIMARY KEY (state, year, quarter));
CREATE TABLE agg_merchant (state TEXT, year INT, quarter INT, registered_count BIGINT, PRIMARY KEY (state, year, quarter));
CREATE TABLE map_trans    (state TEXT, year INT, quarter INT, district TEXT, count BIGINT, amount DOUBLE PRECISION, PRIMARY KEY (state, year, quarter, district));
\copy agg_trans    FROM 'data/aggregated_transaction.csv' CSV HEADER
\copy agg_user     FROM 'data/aggregated_user.csv'        CSV HEADER
\copy agg_merchant FROM 'data/aggregated_merchant.csv'    CSV HEADER
\copy map_trans    FROM 'data/map_transaction.csv'        CSV HEADER
