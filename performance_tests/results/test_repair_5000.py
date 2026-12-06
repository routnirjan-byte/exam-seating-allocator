import pandas as pd

from src.rooms import find_violations
from src.repair import repair_allocation

# Load the original 5k test allocation
allocation = pd.read_csv(
    "performance_tests/results/allocation_5000.csv"
)

# Load matching test rooms
rooms = pd.read_csv(
    "performance_tests/input/rooms_test_5000.csv"
)

# Count conflicts before repair
before = len(find_violations(allocation, rooms))

print("Violations before repair:", before)

# Repair without changing the original allocation
repaired = repair_allocation(
    allocation,
    rooms,
    max_passes=5
)

# Validate repaired allocation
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

# Save separately
repaired.to_csv(
    "performance_tests/results/allocation_5000_repaired.csv",
    index=False
)

print("\nRepaired allocation saved!")
