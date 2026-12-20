"""Replace only the local disposable lab database table."""
import sys
import duckdb
case=sys.argv[1]
if case not in {"clean","bad","stale"}:
    raise ValueError("expected clean, bad or stale")
with duckdb.connect("lab.duckdb") as con:
    con.execute("create or replace table raw_orders(order_id integer, state varchar, region varchar, loaded_at timestamptz)")
    clock="current_timestamp - interval '3 hours'" if case=="stale" else "current_timestamp"
    rows=[(1,"dispatched","NORTH"),(2,"pending",None)]
    if case=="bad":rows=[(1,"dispatched",None),(1,"pending",None),(None,"invalid","WEST")]
    con.executemany(f"insert into raw_orders values (?, ?, ?, {clock})",rows)
