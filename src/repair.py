
import pandas as pd

from src.rooms import (
    find_violations,
    neighbors,
    normalize_rooms,
    seat_positions
)


def make_grid(group):
    """Create a mapping of seat positions to subject codes."""
    return {
        (int(r.row), int(r.bench), int(r.seat)): r.subject_code
        for r in group.itertuples()
    }


def count_group_violations(group, room, strict=False):
    """Count adjacent students with the same subject in one room."""

    grid = make_grid(group)

    R = int(room["rows"])
    B = int(room["benches_per_row"])
    S = int(room["seats_per_bench"])

    count = 0

    for pos, subject in grid.items():
        for nb in neighbors(*pos, R, B, S, strict):
            if nb > pos and grid.get(nb) == subject:
                count += 1

    return count


def position_conflicts(grid, pos, subject, room, strict=False):
    """Count same-subject neighbours around one seat."""

    R = int(room["rows"])
    B = int(room["benches_per_row"])
    S = int(room["seats_per_bench"])

    return sum(
        grid.get(nb) == subject
        for nb in neighbors(*pos, R, B, S, strict)
    )


def repair_group(
    group,
    room,
    max_passes=5,
    strict=False,
    allowed_positions=None
):
    """Try moving or swapping students to reduce violations."""

    group = group.copy()

    if allowed_positions is None:
        allowed_positions = set(seat_positions(room))
    else:
        allowed_positions = set(allowed_positions)

    for _ in range(max_passes):

        changed = False

        for idx in list(group.index):

            row = group.loc[idx]

            pos = (
                int(row["row"]),
                int(row["bench"]),
                int(row["seat"])
            )

            subject = row["subject_code"]

            grid = make_grid(group)

            if position_conflicts(
                grid, pos, subject, room, strict
            ) == 0:
                continue

            before = count_group_violations(
                group, room, strict
            )

            # STEP 1: Try moving the student to an allowed empty seat.

            occupied = set(grid)

            for new_pos in allowed_positions:

                if new_pos in occupied:
                    continue

                trial = group.copy()

                trial.loc[idx, ["row", "bench", "seat"]] = list(new_pos)

                trial_grid = make_grid(trial)

                after = count_group_violations(
                    trial, room, strict
                )

                if (
                    position_conflicts(
                        trial_grid,
                        new_pos,
                        subject,
                        room,
                        strict
                    ) == 0
                    and after < before
                ):
                    group = trial
                    changed = True
                    break

            if changed:
                continue

            # STEP 2: Try swapping with a student of another subject.

            for other_idx in list(group.index):

                if other_idx == idx:
                    continue

                other = group.loc[other_idx]

                other_subject = other["subject_code"]

                if other_subject == subject:
                    continue

                other_pos = (
                    int(other["row"]),
                    int(other["bench"]),
                    int(other["seat"])
                )

                trial = group.copy()

                trial.loc[
                    idx, ["row", "bench", "seat"]
                ] = list(other_pos)

                trial.loc[
                    other_idx, ["row", "bench", "seat"]
                ] = list(pos)

                trial_grid = make_grid(trial)

                after = count_group_violations(
                    trial, room, strict
                )

                first_clear = position_conflicts(
                    trial_grid,
                    other_pos,
                    subject,
                    room,
                    strict
                ) == 0

                second_clear = position_conflicts(
                    trial_grid,
                    pos,
                    other_subject,
                    room,
                    strict
                ) == 0

                if first_clear and second_clear and after < before:
                    group = trial
                    changed = True
                    break

            if changed:
                continue

        if not changed:
            break

    return group


def repair_allocation(
    allocation_df,
    rooms_df,
    max_passes=20,
    strict=False,
    buffer_pct=10,
    unavailable_rooms=None
):
    """Repair adjacency violations while respecting the UI seat buffer."""

    required = {
        "exam_date",
        "exam_slot",
        "room_id",
        "subject_code",
        "row",
        "bench",
        "seat"
    }

    missing = required - set(allocation_df.columns)

    if missing:
        raise ValueError(
            f"Missing allocation columns: {sorted(missing)}"
        )

    if max_passes < 1:
        raise ValueError("max_passes must be at least 1")

    if not 0 <= buffer_pct < 100:
        raise ValueError("buffer_pct must be between 0 and 99")

    result = allocation_df.copy()

    rooms_df = normalize_rooms(rooms_df)

    unavailable_set = {
        str(r) for r in (unavailable_rooms or [])
    }

    allowed_positions_by_room = {}

    for _, room in rooms_df.iterrows():

        room_id = str(room["room_id"])

        if room_id in unavailable_set:
            continue

        all_positions = seat_positions(room)

        effective_capacity = max(
            1,
            int(len(all_positions) * (1 - buffer_pct / 100.0))
        )

        allowed_positions_by_room[room_id] = set(
            all_positions[:effective_capacity]
        )

    rooms = rooms_df.set_index("room_id")

    for (date, slot, room_id), indexes in result.groupby(
        ["exam_date", "exam_slot", "room_id"]
    ).groups.items():

        room_key = str(room_id)

        if room_id not in rooms.index:
            raise ValueError(
                f"Room {room_id} not found in rooms data"
            )

        if room_key not in allowed_positions_by_room:
            raise ValueError(
                f"Room {room_id} is unavailable for repair"
            )

        room = rooms.loc[room_id]

        group = result.loc[list(indexes)].copy()

        repaired = repair_group(
            group,
            room,
            max_passes=max_passes,
            strict=strict,
            allowed_positions=allowed_positions_by_room[room_key]
        )

        result.loc[
            repaired.index, ["row", "bench", "seat"]
        ] = repaired[["row", "bench", "seat"]]

    return result


if __name__ == "__main__":

    allocation = pd.read_csv(
        "data/processed/allocation.csv"
    )

    rooms = pd.read_csv(
        "data/raw/rooms.csv"
    )

    before = len(
        find_violations(allocation, rooms)
    )

    repaired = repair_allocation(
        allocation,
        rooms,
        max_passes=5,
        buffer_pct=10
    )

    after = len(
        find_violations(repaired, rooms)
    )

    repaired.to_csv(
        "data/processed/repaired_allocation.csv",
        index=False
    )

    print(f"Violations before repair: {before}")
    print(f"Violations after repair: {after}")
    print(f"Students retained: {len(repaired)}")

    print(
        "Unique students:",
        repaired["roll_no"].nunique()
    )

    print("Repaired allocation saved!")
