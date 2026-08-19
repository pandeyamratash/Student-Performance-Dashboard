import streamlit as st
import pandas as pd
import os


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Student Performance Dashboard",
    page_icon="🎓",
    layout="wide"
)


# ============================================================
# FILE PATH
# ============================================================

SUBJECT_FILE = os.path.join(
    "data",
    "subjects.csv"
)


# ============================================================
# SESSION STATE
# ============================================================

if "df" not in st.session_state:
    st.session_state["df"] = None

if "subject_pool" not in st.session_state:
    st.session_state["subject_pool"] = []

if "available_subjects" not in st.session_state:
    st.session_state["available_subjects"] = []

if "calculated_df" not in st.session_state:
    st.session_state["calculated_df"] = None

if "dataset_analyzed" not in st.session_state:
    st.session_state["dataset_analyzed"] = False

if "uploaded_file_name" not in st.session_state:
    st.session_state["uploaded_file_name"] = None


# ============================================================
# PAGE TITLE
# ============================================================

st.title("🎓 Student Performance Dashboard")

st.write(
    """
    Upload a student marks dataset to analyse academic
    performance, results, rankings and overall statistics.
    """
)


# ============================================================
# LOAD SUBJECT POOL
# ============================================================

@st.cache_data
def load_subject_pool():

    if not os.path.exists(SUBJECT_FILE):
        return []

    try:

        subjects_df = pd.read_csv(
            SUBJECT_FILE
        )

        if "Subject" not in subjects_df.columns:
            return []

        subjects = (
            subjects_df["Subject"]
            .dropna()
            .astype(str)
            .str.strip()
            .tolist()
        )

        subjects = [
            subject
            for subject in subjects
            if subject != ""
        ]

        # Remove duplicates
        subjects = list(
            dict.fromkeys(subjects)
        )

        return subjects

    except Exception:
        return []


SUBJECT_POOL = load_subject_pool()

st.session_state["subject_pool"] = SUBJECT_POOL


# ============================================================
# SIDEBAR - SUBJECT MANAGEMENT
# ============================================================

st.sidebar.title("⚙️ Subject Management")


new_subject = st.sidebar.text_input(
    "Add New Subject",
    key="new_subject"
)


if st.sidebar.button(
    "➕ Add Subject",
    key="add_subject_button"
):

    new_subject = new_subject.strip()

    if new_subject == "":

        st.sidebar.warning(
            "Please enter a subject name."
        )

    else:

        # Make sure data folder exists

        os.makedirs(
            "data",
            exist_ok=True
        )

        # Load existing subject file

        if os.path.exists(SUBJECT_FILE):

            try:

                subjects_df = pd.read_csv(
                    SUBJECT_FILE
                )

            except Exception:

                subjects_df = pd.DataFrame(
                    columns=["Subject"]
                )

        else:

            subjects_df = pd.DataFrame(
                columns=["Subject"]
            )


        # Make sure Subject column exists

        if "Subject" not in subjects_df.columns:

            subjects_df = pd.DataFrame(
                columns=["Subject"]
            )


        # Clean subject names

        subjects_df["Subject"] = (
            subjects_df["Subject"]
            .fillna("")
            .astype(str)
            .str.strip()
        )


        existing_subjects = (
            subjects_df["Subject"]
            .str.lower()
            .tolist()
        )


        if new_subject.lower() in existing_subjects:

            st.sidebar.info(
                "Subject already exists."
            )

        else:

            new_row = pd.DataFrame({
                "Subject": [new_subject]
            })


            subjects_df = pd.concat(
                [
                    subjects_df,
                    new_row
                ],
                ignore_index=True
            )


            subjects_df.to_csv(
                SUBJECT_FILE,
                index=False
            )


            load_subject_pool.clear()

            st.sidebar.success(
                f"✅ {new_subject} added successfully."
            )

            st.rerun()


# ============================================================
# UPLOAD STUDENT DATASET
# ============================================================

st.subheader(
    "📂 Upload Student Dataset"
)


uploaded_file = st.file_uploader(
    "Upload CSV File",
    type=["csv"],
    key="student_dataset"
)


# ============================================================
# PROCESS UPLOADED FILE
# ============================================================

if uploaded_file is not None:

    # --------------------------------------------------------
    # Only process a newly uploaded file
    # --------------------------------------------------------

    if (
        st.session_state["uploaded_file_name"]
        != uploaded_file.name
    ):

        try:

            # Read CSV

            df = pd.read_csv(
                uploaded_file
            )


            # Clean column names

            df.columns = (
                df.columns
                .astype(str)
                .str.strip()
            )


            # Remove completely empty columns

            df = df.dropna(
                axis=1,
                how="all"
            )


            # Save raw dataframe

            st.session_state["df"] = df


            # Save filename

            st.session_state[
                "uploaded_file_name"
            ] = uploaded_file.name


            # Reset analysis

            st.session_state[
                "dataset_analyzed"
            ] = False


            st.session_state[
                "available_subjects"
            ] = []


            st.session_state[
                "calculated_df"
            ] = None


        except Exception as e:

            st.error(
                f"❌ Error reading CSV file: {e}"
            )


    # ========================================================
    # DISPLAY DATASET ONLY ONCE AFTER UPLOAD
    # ========================================================

    if st.session_state["df"] is not None:

        df = st.session_state["df"]


        st.success(
            "✅ Dataset uploaded successfully!"
        )


        st.subheader(
            "📋 Dataset Preview"
        )


        st.dataframe(
            df,
            use_container_width=True,
            height=350,
            hide_index=True
        )


# ============================================================
# STOP IF DATASET DOES NOT EXIST
# ============================================================

if st.session_state["df"] is None:

    st.info(
        "👆 Upload a CSV file to begin."
    )

    st.stop()


# ============================================================
# GET DATAFRAME
# ============================================================

df = st.session_state["df"]


# ============================================================
# ANALYZE BUTTON
# ============================================================

st.divider()


analyze = st.button(
    "🔍 Analyze Dataset",
    type="primary",
    use_container_width=True
)


# ============================================================
# ANALYZE DATASET
# ============================================================

if analyze:

    # --------------------------------------------------------
    # Detect subjects from Subject Pool
    # --------------------------------------------------------

    available_subjects = []


    for subject in SUBJECT_POOL:

        if subject in df.columns:

            available_subjects.append(
                subject
            )


    # Save detected subjects

    st.session_state[
        "available_subjects"
    ] = available_subjects


    st.session_state[
        "dataset_analyzed"
    ] = True


# ============================================================
# GET AVAILABLE SUBJECTS
# ============================================================

available_subjects = (
    st.session_state[
        "available_subjects"
    ]
)


# ============================================================
# VALIDATE SUBJECTS
# ============================================================

if st.session_state["dataset_analyzed"]:

    if len(available_subjects) == 0:

        st.error(
            "❌ No matching subjects found."
        )

        st.info(
            """
            Please check that the subject names in your
            dataset match the subjects configured by the
            administrator.
            """
        )

        st.stop()


    # ========================================================
    # CONVERT SUBJECT MARKS TO NUMERIC
    # ========================================================

    subject_marks = (
        df[available_subjects]
        .apply(
            pd.to_numeric,
            errors="coerce"
        )
    )


    # ========================================================
    # TOTAL MARKS
    # ========================================================

    total_marks = (
        subject_marks.sum(axis=1)
    )


    # ========================================================
    # MAXIMUM MARKS
    # ========================================================

    maximum_marks = (
        len(available_subjects) * 100
    )


    # ========================================================
    # PERCENTAGE
    # ========================================================

    percentage = (
        total_marks
        / maximum_marks
        * 100
    )

    percentage = percentage.round(2)


    # ========================================================
    # RESULT
    # ========================================================

    passed_each_subject = (
        subject_marks >= 35
    )


    student_pass = (
        passed_each_subject.all(axis=1)
    )


    result = student_pass.map({
        True: "PASS",
        False: "FAIL"
    })


    # ========================================================
    # GRADE
    # ========================================================

    def calculate_grade(value):

        if value >= 90:
            return "A+"

        elif value >= 80:
            return "A"

        elif value >= 70:
            return "B"

        elif value >= 60:
            return "C"

        elif value >= 50:
            return "D"

        elif value >= 35:
            return "E"

        else:
            return "F"


    grades = percentage.apply(
        calculate_grade
    )


    # ========================================================
    # RANK
    # ========================================================

    ranks = (
        percentage
        .rank(
            ascending=False,
            method="dense"
        )
        .astype(int)
    )


    # ========================================================
    # CREATE CALCULATED DATAFRAME
    # ========================================================

    calculated_df = df.copy()


    calculated_df["Total Marks"] = (
        total_marks
    )


    calculated_df["Percentage"] = (
        percentage
    )


    calculated_df["Grade"] = (
        grades
    )


    calculated_df["Result"] = (
        result
    )


    calculated_df["Rank"] = (
        ranks
    )


    # Store calculated dataframe

    st.session_state[
        "calculated_df"
    ] = calculated_df


    # ========================================================
    # DASHBOARD OVERVIEW
    # ========================================================

    st.subheader(
        "📊 Dashboard Overview"
    )


    kpi1, kpi2, kpi3 = st.columns(3)


    with kpi1:

        st.metric(
            "👨‍🎓 Total Students",
            len(df)
        )


    with kpi2:

        st.metric(
            "📚 Subjects",
            len(available_subjects)
        )


    with kpi3:

        st.metric(
            "📈 Average Percentage",
            f"{percentage.mean():.2f}%"
        )


    kpi4, kpi5 = st.columns(2)


    with kpi4:

        st.metric(
            "🏆 Highest Percentage",
            f"{percentage.max():.2f}%"
        )


    with kpi5:

        st.metric(
            "📉 Lowest Percentage",
            f"{percentage.min():.2f}%"
        )


    # ========================================================
    # RESULT DISTRIBUTION
    # ========================================================

    st.subheader(
        "🎯 Result Distribution"
    )


    pass_count = int(
        (result == "PASS").sum()
    )


    fail_count = int(
        (result == "FAIL").sum()
    )


    total_students = len(df)


    if total_students > 0:

        pass_percentage = (
            pass_count
            / total_students
            * 100
        )

    else:

        pass_percentage = 0


    r1, r2, r3 = st.columns(3)


    with r1:

        st.metric(
            "✅ Passed",
            pass_count
        )


    with r2:

        st.metric(
            "❌ Failed",
            fail_count
        )


    with r3:

        st.metric(
            "Pass Percentage",
            f"{pass_percentage:.2f}%"
        )


    result_chart = pd.DataFrame({

        "Result": [
            "PASS",
            "FAIL"
        ],

        "Students": [
            pass_count,
            fail_count
        ]

    })


    st.bar_chart(
        result_chart.set_index(
            "Result"
        )
    )


    # ========================================================
    # QUICK ANALYTICS
    # ========================================================

    st.subheader(
        "📈 Quick Analytics"
    )


    average_marks = (
        total_marks.mean()
    )


    subject_averages = (
        subject_marks.mean()
    )


    best_subject = (
        subject_averages.idxmax()
    )


    qa1, qa2 = st.columns(2)


    with qa1:

        st.metric(
            "🎯 Average Total Marks",
            f"{average_marks:.2f}"
        )


    with qa2:

        st.metric(
            "⭐ Best Subject",
            best_subject
        )


    # ========================================================
    # TOP PERFORMERS
    # ========================================================

    st.subheader(
        "🏆 Top Performers"
    )


    top_students = (
        calculated_df
        .sort_values(
            by="Percentage",
            ascending=False
        )
        .head(3)
    )


    medals = [
        "🥇 Gold",
        "🥈 Silver",
        "🥉 Bronze"
    ]


    cols = st.columns(3)


    for i in range(
        len(top_students)
    ):

        student = (
            top_students.iloc[i]
        )


        with cols[i]:

            st.markdown(
                f"### {medals[i]}"
            )


            # ------------------------------------------------
            # Detect student name
            # ------------------------------------------------

            if "Name" in calculated_df.columns:

                student_name = (
                    student["Name"]
                )


            elif "Student_Name" in calculated_df.columns:

                student_name = (
                    student["Student_Name"]
                )


            elif (
                "First_Name" in calculated_df.columns
                and
                "Last_Name" in calculated_df.columns
            ):

                student_name = (
                    str(student["First_Name"])
                    + " "
                    +
                    str(student["Last_Name"])
                )


            elif (
                "First Name" in calculated_df.columns
                and
                "Last Name" in calculated_df.columns
            ):

                student_name = (
                    str(student["First Name"])
                    + " "
                    +
                    str(student["Last Name"])
                )


            else:

                student_name = "Student"


            st.write(
                f"**{student_name}**"
            )


            st.metric(
                "Percentage",
                f"{student['Percentage']:.2f}%"
            )


            st.write(
                f"**Total Marks:** "
                f"{student['Total Marks']:.0f}"
            )


            st.write(
                f"**Rank:** "
                f"{student['Rank']}"
            )


# ============================================================
# END OF HOME PAGE
# ============================================================