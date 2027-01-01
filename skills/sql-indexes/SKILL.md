---
name: sql-indexes
description: Use before designing, changing or auditing PostgreSQL, MySQL or SQL Server indexes and when diagnosing slow queries.
---

# SQL indexes

## Read the plan first

Check representative queries for scans, repeated lookups and disk sorts.
Start with `EXPLAIN` on PostgreSQL or MySQL and `SET SHOWPLAN_XML ON` on
SQL Server. Getting actual plans with `EXPLAIN ANALYZE` or
`SET STATISTICS XML ON` requires running the query.

| Engine | Coverage signal | Usage |
| --- | --- | --- |
| PostgreSQL | Index Only Scan | `pg_stat_user_indexes` |
| MySQL | Using index | `sys.schema_unused_indexes` |
| SQL Server | No Key Lookup | `sys.dm_db_index_usage_stats` |

## Design for the workload

* Match the leading B-tree columns to common filters. Start with equality
  predicates, then ranges. With `(a, b, c)`, filtering on `a` and `c` can
  still scan the whole `a` group. Avoid relying on skip scans.
* Check value distribution. A lone low-cardinality key seldom helps with
  evenly distributed values. For rare values, consider partial or filtered
  indexes where supported. Row width and storage affect when scans win.
* Cover frequent queries selectively. Account for projections, predicates,
  sorting and grouping. Use `INCLUDE` for payload columns on PostgreSQL and
  SQL Server. Check the plan for remaining table access.
* Compare read savings with index size relative to the table, buffer pressure
  and write cost at real insert, update and delete rates. Avoid speculative
  indexes.

## Audit

Recheck usage periodically and when queries change. Confirm an apparently
unused index serves no required workload or constraint before dropping it.
