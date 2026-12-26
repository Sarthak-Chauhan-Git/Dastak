# SQL tasks
Build these in order: 01_schema.sql, 02_load.sql, 03_order_rollup.sql, 04_label.sql, 05_quality_checks.sql. Test the rollup and label using the synthetic fixture before ingesting Olist. Keep labels logically separate from inference features; never join order items to payment rows without pre-aggregation.
