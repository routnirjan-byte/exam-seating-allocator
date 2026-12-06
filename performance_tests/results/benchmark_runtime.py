
import time
from pathlib import Path

import pandas as pd

from src.allocator import allocate
from src.repair import repair_allocation
from src.rooms import find_violations

BASE = Path("performance_tests")
INPUT = BASE / "input"
RESULTS = BASE / "results"

TESTS = [5000, 10000]
RUNS = 3

results = []

for size in TESTS:

    print(f"\n{'=' * 45}")
    print(f"BENCHMARKING {size:,} STUDENTS")
    print(f"{'=' * 45}")

    students = pd.read_csv(
        INPUT / f"students_test_{size}.csv"
    )

    rooms = pd.read_csv(
        INPUT / f"rooms_test_{size}.csv"
    )

    for run in range(1, RUNS + 1):

        print(f"\nRun {run}/{RUNS}")

        # Stage 1: Initial allocation
        start = time.perf_counter()

        allocation = allocate(
            students,
            rooms,
            seed=42
        )

        allocation_time = time.perf_counter() - start

        # Count initial conflicts
        initial_violations = len(
            find_violations(allocation, rooms)
        )

        # Stage 2: Repair
        start = time.perf_counter()

        repaired = repair_allocation(
            allocation,
            rooms,
            max_passes=5
        )

        repair_time = time.perf_counter() - start

        total_time = allocation_time + repair_time

        # Final validation
        final_violations = len(
            find_violations(repaired, rooms)
        )

        duplicate_students = int(
            repaired["roll_no"].duplicated().sum()
        )

        seat_columns = [
            "exam_date", "exam_slot", "room_id",
            "row", "bench", "seat"
        ]

        duplicate_seats = int(
            repaired.duplicated(
                subset=seat_columns
            ).sum()
        )

        record = {
            "students": size,
            "run": run,
            "allocation_seconds": allocation_time,
            "repair_seconds": repair_time,
            "total_seconds": total_time,
            "allocated": len(repaired),
            "initial_violations": initial_violations,
            "final_violations": final_violations,
            "duplicate_students": duplicate_students,
            "duplicate_seats": duplicate_seats,
        }

        results.append(record)

        print(f"Allocation time: {allocation_time:.3f}s")
        print(f"Repair time: {repair_time:.3f}s")
        print(f"Total time: {total_time:.3f}s")
        print(f"Initial violations: {initial_violations}")
        print(f"Final violations: {final_violations}")
        print(f"Students retained: {len(repaired)}")

# Save detailed results
df = pd.DataFrame(results)

df.to_csv(
    RESULTS / "runtime_results.csv",
    index=False
)

# Calculate average timings
summary = (
    df.groupby("students")[
        ["allocation_seconds", "repair_seconds", "total_seconds"]
    ]
    .mean()
    .reset_index()
)

summary.to_csv(
    RESULTS / "runtime_summary.csv",
    index=False
)

print("\n========== AVERAGE PERFORMANCE ==========")
print(summary.round(3).to_string(index=False))

print("\nDetailed results saved in:", RESULTS)

