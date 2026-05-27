from prometheus_client import Counter, Gauge, Histogram


db_cpu_gauge = Gauge("dataops_db_cpu_percent", "CPU percent by database", ["db"])
db_memory_gauge = Gauge("dataops_db_memory_percent", "Memory percent by database", ["db"])
db_locks_gauge = Gauge("dataops_db_locks", "Active locks by database", ["db"])
db_deadlocks_gauge = Gauge("dataops_db_deadlocks", "Deadlocks by database", ["db"])
db_disk_gauge = Gauge("dataops_db_disk_percent", "Disk usage percent by database", ["db"])
alerts_counter = Counter("dataops_alerts_total", "Total generated alerts", ["severity"])
cache_counter = Counter("dataops_cache_events_total", "Cache hit/miss count", ["event"])
query_duration_histogram = Histogram("dataops_query_duration_ms", "Analyzed query duration in ms")


def publish_db_metrics(db_name: str, cpu: float, memory: float, locks: int, deadlocks: int, disk: float) -> None:
    db_cpu_gauge.labels(db=db_name).set(cpu)
    db_memory_gauge.labels(db=db_name).set(memory)
    db_locks_gauge.labels(db=db_name).set(locks)
    db_deadlocks_gauge.labels(db=db_name).set(deadlocks)
    db_disk_gauge.labels(db=db_name).set(disk)
