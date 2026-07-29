import streamlit as st
import pandas as pd
import os


# --------------------------------
# Page Configuration
# --------------------------------

st.set_page_config(
    page_title="Student Performance Dashboard",
    page_icon="🎓",
    layout="wide"
)


# --------------------------------
# Title
# --------------------------------

st.title("🎓 Student Performance Dashboard")

st.write(
    """
    Upload student marks dataset.
    The system automatically detects subjects
    and calculates student performance.
    """
)


# --------------------------------
# Load Subject Pool
# --------------------------------

@st.cache_data
def load_subject_pool():

    if os.path.exists("subjects.csv"):

        subjects = pd.read_csv(
            "subjects.csv"
        )

        return subjects["Subject"].tolist()

    else:

        return []


SUBJECT_POOL = load_subject_pool()



# --------------------------------
# Upload Student Dataset
# --------------------------------

st.subheader("📂 Upload Student Dataset")


uploaded_file = st.file_uploader(
    "Upload CSV File",
    type=["csv"]
)



if uploaded_file is not None:


    # Read Dataset

    df = pd.read_csv(uploaded_file)


    st.success(
        "Dataset uploaded successfully!"
    )


    # --------------------------------
    # Clean Column Names
    # --------------------------------

    df.columns = (
        df.columns
        .str.strip()
    )


    # --------------------------------
    # Analyze Button
    # --------------------------------

    analyze = st.button(
        "🔍 Analyze Dataset"
    )


    if analyze:


        # --------------------------------
        # Detect Subjects
        # --------------------------------

        available_subjects = []


        for subject in SUBJECT_POOL:


            if subject in df.columns:

                available_subjects.append(subject)



        # --------------------------------
        # Subject Validation
        # --------------------------------

        if len(available_subjects) == 0:


            st.error(
                "No matching subjects found."
            )


            st.info(
                "Add subject names to subjects.csv "
                "or check dataset column names."
            )


        else:


            st.success(
                f"Curriculum Subjects: {available_subjects}"
            )


            # --------------------------------
            # Calculate Total Marks
            # --------------------------------

            df["Total Marks"] = (
                df[available_subjects]
                .sum(axis=1)
            )


            # --------------------------------
            # Calculate Percentage
            # --------------------------------

            maximum_marks = (
                len(available_subjects)
                *
                100
            )


            df["Percentage"] = (
                df["Total Marks"]
                /
                maximum_marks
                *
                100
            )


            df["Percentage"] = (
                df["Percentage"]
                .round(2)
            )


            # --------------------------------
            # Display Final Report
            # --------------------------------

            st.subheader(
                "📊 Student Performance Report"
            )


            st.dataframe(
                df,
                use_container_width=True,
                height=600
            )


            # --------------------------------
            # Performance Summary
            # --------------------------------

            st.subheader(
                "📈 Performance Summary"
            )


            col1, col2, col3 = st.columns(3)


            with col1:

                st.metric(
                    "Total Students",
                    len(df)
                )


            with col2:

                st.metric(
                    "Subjects Used",
                    len(available_subjects)
                )


            with col3:

                st.metric(
                    "Average Percentage",
                    f"{df['Percentage'].mean():.2f}%"
                )



else:

    st.info(
        "Please upload a CSV file to continue."
    )



# --------------------------------
# Admin Section: Add Subject
# --------------------------------

st.sidebar.title(
    "⚙️ Subject Management"
)


new_subject = st.sidebar.text_input(
    "Add New Subject"
)


if st.sidebar.button(
    "➕ Add Subject"
):


    if new_subject.strip() == "":

        st.sidebar.warning(
            "Enter a subject name."
        )


    else:


        if os.path.exists("subjects.csv"):


            subjects_df = pd.read_csv(
                "subjects.csv"
            )


        else:


            subjects_df = pd.DataFrame(
                columns=["Subject"]
            )



        if new_subject not in subjects_df["Subject"].values:


            subjects_df.loc[len(subjects_df)] = [
                new_subject
            ]


            subjects_df.to_csv(
                "subjects.csv",
                index=False
            )


            st.sidebar.success(
                f"{new_subject} added successfully!"
            )


        else:

            st.sidebar.info(
                "Subject already exists."
            )