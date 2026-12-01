import streamlit as st

from planner import (
    find_free_slots,
    generate_study_plan
)

st.set_page_config(
    page_title="Étudiplan",
    page_icon="📚",
    layout="wide"
)
########### intro
st.title("Étudiplan")
st.subheader("Une semaine qui vous ressemble.")

st.write("Dites-nous ce qui remplit déjà vos journées. "
    "On vous aidera à trouver du temps pour étudier.")

st.divider()

########### data
# commitments = sports, activities, free time, classes. line 77
if "commitments" not in st.session_state:
    st.session_state.commitments = []
#####
st.header("Étape 1: Votre semaine")

#diviser la page en 2
col1, col2 = st.columns(2)

#nombre de cours
with col1:
    course_count = st.selectbox("Nombre de cours",
            options=list(range(1,9)),
            index=3)
    
#nombre de labs

    lab_count = st.selectbox("Nombre de laboratoires",
            options=list(range(0,7)),
            index=1)

# heure de lever
times =[f"{hour:02d}:{minutes:02d}" 
        for hour in range(24) for minutes in (0, 30)]
with col2:
    wake_up_time = st.selectbox("Heure de lever",
            options=times,
            index=14)
#hour de coucher
    sleep_time= st.selectbox("Heure de coucher",
            options=times,
            index=46)

#temps d'édudes max
daily_cap = st.selectbox(
    "Temps d'études maximum par jour",
    options=[value / 2 for value in range(2, 13)],
    index=4
)
st.divider()

#profil complet
#st.subheader("Résumé de votre profil")

#st.write(f"- Nombre de cours : {course_count}")
#st.write(f"- Nombre de laboratoires : {lab_count}")
#st.write(f"- Heure de lever : {wake_up_time}")
#st.write(f"- Heure de coucher : {sleep_time}")
#st.write(f"- Temps d'études maximum par jour : {study_time}")

#horaire de la semaine
st.header("Étape 2: Votre horaire")

#jours de la semaine
days = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]

#bonds de 30 minutes dans l'horaire
wake_minutes = int(wake_up_time[:2]) * 60 + int(wake_up_time[3:])
sleep_minutes = int(sleep_time[:2]) * 60 + int(sleep_time[3:])

time_slots = [
    f"{minute // 60:02d}:{minute % 60:02d}"
    for minute in range(wake_minutes, sleep_minutes + 1, 15)
]

calendar_slots = time_slots[:-1]

####### ajouter un form pour commitments

st.subheader("Ajouter une activité")

with st.form("commitment_form"):

    activity_name = st.text_input("Nom de l'activité")

    activity_type = st.selectbox(
        "Type d'activité",
        ["Cours", "Laboratoire", "Travail", "Sport", "Autre"]
    )

    activity_day = st.selectbox(
        "Jour",
        days
    )

    col1, col2 = st.columns(2)

    with col1:
        start_time = st.selectbox(
            "Heure de début",
            time_slots
        )

    with col2:
        end_time = st.selectbox(
            "Heure de fin",
            time_slots
        )

    submitted = st.form_submit_button("Ajouter")

    if submitted:

        if activity_name and start_time < end_time:

            commitment = {
                "name": activity_name,
                "type": activity_type,
                "day": activity_day,
                "start": start_time,
                "end": end_time
            }

            st.session_state.commitments.append(commitment)

            st.success("Activité ajoutée!")

        else:
            st.error("Vérifiez le nom et les heures.")

#bouton pour modifier toutes les activités
st.subheader("Modifier vos activités")

if not st.session_state.commitments:
    st.info("Aucune activité ajoutée pour le moment.")

else:
    for index, activity in enumerate(st.session_state.commitments):
        col1, col2 = st.columns([4, 1])

        with col1:
            st.write(f"**{activity['day']} - {activity['name']}**")
            st.write(f"({activity['start']} - {activity['end']})")

        with col2:
            if st.button("Supprimer", key=f"delete_{index}"):
                st.session_state.commitments.pop(index)
                st.rerun()
########

########### préparer l'étude des cours pour trouver les meilleurs moments pour étudier
st.header("Préférences des cours")

if "courses" not in st.session_state:
    st.session_state.courses = []

for i in range(course_count):

    st.subheader(f"Cours {i + 1}")

    col1, col2, col3 = st.columns(3)

    with col1:
        course_name = st.text_input(
            "Nom du cours",
            key=f"course_name_{i}"
        )

    with col2:
        difficulty = st.selectbox(
            "Difficulté",
            ["Facile", "Moyen", "Difficile"],
            key=f"difficulty_{i}"
        )

    with col3:
        study_hours = st.number_input(
            "Heures d'étude souhaitées par semaine",
            min_value=0.0,
            max_value=50.0,
            step=0.5,
            key=f"study_hours_{i}"
        )

    course = {
        "name": course_name,
        "difficulty": difficulty,
        "study_hours": study_hours
    }

    if len(st.session_state.courses) <= i:
        st.session_state.courses.append(course)
    else:
        st.session_state.courses[i] = course


#générer le plan d'étude

st.divider()
st.header("Génération de l'horaire")

if st.button("Générer mon horaire"):

    free_slots = find_free_slots(
        st.session_state.commitments,
        days,
        calendar_slots
    )

    study_plan = generate_study_plan(
        free_slots,
        st.session_state.courses,
        daily_cap,
        st.session_state.commitments
    )

    st.session_state.study_plan = study_plan

    st.success("Horaire généré avec succès!")

if "study_plan" in st.session_state:

    st.subheader("Périodes d'étude générées")

    st.write(f"Nombre de périodes : {len(st.session_state.study_plan)}")


#collums d'horaire
# Calendar headers
headers = st.columns(8)

headers[0].write("**Heure**")

for i, day in enumerate(days):
    headers[i + 1].write(f"**{day}**")


# Display one row for each time slot
for time in calendar_slots:

    row = st.columns(8)

    # Time label
    row[0].write(time)

    # Activities for each day
    for i, day in enumerate(days):

        with row[i + 1]:

            activities = [
                activity
                for activity in st.session_state.commitments
                if activity["day"] == day
                and activity["start"] <= time < activity["end"]
            ]

            study_activities = [
                session
                for session in st.session_state.get("study_plan", [])
                if session["day"] == day
                and session["time"] == time
            ]

            if activities:

                names = ", ".join(
                    activity["name"] for activity in activities
                )

                st.info(names)

            elif study_activities:

                names = ", ".join(
                    session["course"] for session in study_activities
                )

                st.success(f"Étude : {names}")

            else:
                st.write(" ")