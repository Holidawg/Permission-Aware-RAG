## TODO

import time
from statistics import quantiles

def my_target_function():
    # Replace with your offline logic (e.g., data parsing, local model inference)
    sum(i * i for i in range(10_000))

def benchmark(func, iterations=1000, warmup=50):
    # 1. Warmup phase (populates caches, avoids cold-start spikes)
    for _ in range(warmup):
        func()

    # 2. Measurement phase
    latencies_ms = []
    for _ in range(iterations):
        start = time.perf_counter()
        func()
        elapsed_ms = (time.perf_counter() - start) * 1000
        latencies_ms.append(elapsed_ms)

    # 3. Calculate percentiles (n=100 creates 99 cut points: index 49 is p50, 98 is p99)
    cuts = quantiles(latencies_ms, n=100)
    print(f"Iterations: {iterations}")
    print(f"p50 (median): {cuts[49]:.4f} ms")
    print(f"p99 (tail):   {cuts[98]:.4f} ms")

benchmark(my_target_function)