# automatisation des temps détudes 
def find_free_slots(commitments, days, time_slots):

    free_slots = []

    for day in days:

        for time in time_slots:

            occupied = False

            for activity in commitments:

                if activity["day"] == day:

                    if activity["start"] <= time < activity["end"]:
                        occupied = True
                        break

            if not occupied:
                free_slots.append({
                    "day": day,
                    "time": time
                })

    return free_slots
###############################
def select_study_slots(free_slots, daily_cap):

    study_slots = []
    daily_counts = {}

    max_slots = int(daily_cap * 2)

    for slot in free_slots:

        day = slot["day"]

        if day not in daily_counts:
            daily_counts[day] = 0

        if daily_counts[day] < max_slots:

            study_slots.append(slot)
            daily_counts[day] += 1

    return study_slots



#############

def generate_study_plan(free_slots, courses, daily_cap, commitments):

    study_plan = []

    difficulty_order = {
        "Difficile": 3,
        "Moyen": 2,
        "Facile": 1
    }

    # Ignore empty courses
    courses = [
        course for course in courses
        if course["name"].strip() and course["study_hours"] > 0
    ]

    sorted_courses = sorted(
        courses,
        key=lambda course: difficulty_order[course["difficulty"]],
        reverse=True
    )

    # Find the end of the last class/lab each day
    class_end = {}

    for activity in commitments:

        if activity["type"] in ["Cours", "Laboratoire"]:

            day = activity["day"]

            if day not in class_end or activity["end"] > class_end[day]:
                class_end[day] = activity["end"]

    # Separate available slots by day
    days = list(dict.fromkeys(slot["day"] for slot in free_slots))

    preferred_slots = {day: [] for day in days}
    other_slots = {day: [] for day in days}

    for slot in free_slots:

        day = slot["day"]

        is_weekend = day in ["Samedi", "Dimanche"]

        after_class = (
            day in class_end
            and slot["time"] >= class_end[day]
        )

        if is_weekend or after_class:
            preferred_slots[day].append(slot)
        else:
            other_slots[day].append(slot)

    # Maximum study periods per day
    max_slots = int(daily_cap * 4)  # Convert hours to 15-minute slots
    daily_counts = {day: 0 for day in days}

    balanced_slots = []

    # Select preferred periods first, then other periods
    for slot_group in [preferred_slots, other_slots]:

        while True:

            added_slot = False

            for day in days:

                if daily_counts[day] >= max_slots:
                    continue

                if slot_group[day]:

                    balanced_slots.append(slot_group[day].pop(0))
                    daily_counts[day] += 1
                    added_slot = True

            if not added_slot:
                break

    # Assign periods to courses
    for course in sorted_courses:

        required_slots = int(course["study_hours"] * 4)  # Convert hours to 15-minute slots

        for slot in balanced_slots[:required_slots]:

            study_plan.append({
                "course": course["name"],
                "day": slot["day"],
                "time": slot["time"]
            })

        balanced_slots = balanced_slots[required_slots:]

        if not balanced_slots:
            break

    return study_plan