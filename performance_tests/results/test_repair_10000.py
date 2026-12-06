import pandas as pd

from src.rooms import find_violations
from src.repair import repair_allocation

allocation = pd.read_csv(
    "performance_tests/results/allocation_10000.csv"
)

rooms = pd.read_csv(
    "performance_tests/input/rooms_test_10000.csv"
)

before = len(find_violations(allocation, rooms))

print("Violations before repair:", before)

repaired = repair_allocation(
    allocation,
    rooms,
    max_passes=5
)

after = len(find_violations(repaired, rooms))

print("\nViolations after repair:", after)
print("Students retained:", len(repaired))
print("Unique students:", repaired["roll_no"].nunique())

print(
    "Duplicate seats:",
    repaired.duplicated(
        subset=[
            "exam_date", "exam_slot", "room_id",
            "row", "bench", "seat"
        ]
    ).sum()
)

repaired.to_csv(
    "performance_tests/results/allocation_10000_repaired.csv",
    index=False
)

print("\nRepaired allocation saved!")