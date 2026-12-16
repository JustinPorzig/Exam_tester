"""Referenzlösung: py_room_scheduler (Rank 05, Level 1)."""


def py_room_scheduler(meetings):
    """Minimaler Meeting-Raum-Bedarf: nach Startzeit sortieren und jedes
    Meeting im ersten freien Raum (Ende <= Start) ablegen, sonst neuen Raum."""
    if not meetings:
        return {"rooms_needed": 0, "room_assignments": {}}
    ordered = sorted(meetings, key=lambda m: (m[0], m[1]))
    room_ends = []
    room_assignments = {}
    for start, end in ordered:
        placed = False
        for i, finish in enumerate(room_ends):
            if finish <= start:
                room_ends[i] = end
                room_assignments[i].append([start, end])
                placed = True
                break
        if not placed:
            room_assignments[len(room_ends)] = [[start, end]]
            room_ends.append(end)
    return {"rooms_needed": len(room_ends), "room_assignments": room_assignments}