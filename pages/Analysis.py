import streamlit as st
import pandas as pd
import numpy as np

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle
)
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from reportlab.lib.units import mm


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Student Performance Analysis",
    page_icon="📊",
    layout="wide"
)


# ============================================================
# CHECK DATAFRAME FROM HOME PAGE
# ============================================================

if "df" not in st.session_state:

    st.warning(
        "⚠️ No student dataset is loaded."
    )

    st.info(
        "Please go to the Home page and upload the "
        "student dataset first."
    )

    st.stop()


# ============================================================
# GET DATAFRAME
# ============================================================

df = st.session_state["df"]


# Make a copy so that we do not accidentally modify
# the original DataFrame stored in session state.

df = df.copy()


# Clean column names

df.columns = (
    df.columns
    .astype(str)
    .str.strip()
)


# ============================================================
# GET SUBJECT POOL
# ============================================================

if "subject_pool" in st.session_state:

    subject_pool = st.session_state["subject_pool"]

else:

    subject_pool = []


# Make sure subject_pool is a list

if isinstance(subject_pool, str):

    subject_pool = [subject_pool]


subject_pool = list(subject_pool)


# ============================================================
# VALIDATE SUBJECT POOL AGAINST DATAFRAME
# ============================================================

valid_subjects = []

for subject in subject_pool:

    if subject in df.columns:

        valid_subjects.append(subject)


subject_pool = valid_subjects


# ============================================================
# PAGE TITLE
# ============================================================

st.title("📊 Student Performance Analysis")

st.write(
    "Analyse individual and class-level student performance."
)


# ============================================================
# DATASET INFORMATION
# ============================================================

with st.expander("🔍 Dataset Information"):

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Students",
            len(df)
        )

    with col2:

        st.metric(
            "Columns",
            len(df.columns)
        )

    with col3:

        st.metric(
            "Subjects",
            len(subject_pool)
        )

    st.write("### Dataset Columns")

    st.write(
        list(df.columns)
    )


# ============================================================
# CHECK SUBJECT POOL
# ============================================================

if len(subject_pool) == 0:

    st.error(
        "❌ No subjects have been configured."
    )

    st.info(
        "Please configure the Subject Pool on the "
        "Home page before using Analysis."
    )

    st.stop()


# ============================================================
# HELPER FUNCTION
# ============================================================

def get_student_value(
    row,
    possible_columns,
    default="Not Available"
):

    for column in possible_columns:

        if column in row.index:

            value = row[column]

            if pd.notna(value):

                value = str(value).strip()

                if value != "":

                    return value

    return default


# ============================================================
# GRADE FUNCTION
# ============================================================

def calculate_grade(marks):

    if pd.isna(marks):

        return "F"

    if marks >= 90:

        return "A+"

    elif marks >= 80:

        return "A"

    elif marks >= 70:

        return "B"

    elif marks >= 60:

        return "C"

    elif marks >= 50:

        return "D"

    elif marks >= 35:

        return "E"

    else:

        return "F"


# ============================================================
# ATTENDANCE COLUMN DETECTION
# ============================================================

attendance_column = None


possible_attendance_columns = [

    "Attendance_Percentage",

    "Attendance Percentage",

    "Attendance",

    "attendance",

    "attendance_percentage",

    "Attendance %",

    "Attendance_Percent",

    "AttendancePercentage"

]


for column in possible_attendance_columns:

    if column in df.columns:

        attendance_column = column

        break


# ============================================================
# ATTENDANCE DETAILS
# ============================================================

st.header("📅 Attendance Details")


if attendance_column is not None:

    attendance_values = pd.to_numeric(

        df[attendance_column],

        errors="coerce"

    )


    average_attendance = attendance_values.mean()

    highest_attendance = attendance_values.max()

    lowest_attendance = attendance_values.min()


    col1, col2, col3 = st.columns(3)


    with col1:

        if pd.notna(average_attendance):

            st.metric(
                "Average Attendance",
                f"{average_attendance:.1f}%"
            )

        else:

            st.metric(
                "Average Attendance",
                "N/A"
            )


    with col2:

        if pd.notna(highest_attendance):

            st.metric(
                "Highest Attendance",
                f"{highest_attendance:.1f}%"
            )

        else:

            st.metric(
                "Highest Attendance",
                "N/A"
            )


    with col3:

        if pd.notna(lowest_attendance):

            st.metric(
                "Lowest Attendance",
                f"{lowest_attendance:.1f}%"
            )

        else:

            st.metric(
                "Lowest Attendance",
                "N/A"
            )


else:

    st.warning(
        "⚠️ Attendance column was not detected."
    )


# ============================================================
# CLASS SUBJECT PERFORMANCE
# ============================================================

st.header("📚 Subject Performance")


subject_analysis = []


for subject in subject_pool:

    marks = pd.to_numeric(

        df[subject],

        errors="coerce"

    )


    subject_analysis.append({

        "Subject": subject,

        "Average": round(
            marks.mean(),
            2
        ),

        "Highest": round(
            marks.max(),
            2
        ),

        "Lowest": round(
            marks.min(),
            2
        ),

        "Median": round(
            marks.median(),
            2
        )

    })


subject_analysis_df = pd.DataFrame(
    subject_analysis
)


st.dataframe(

    subject_analysis_df,

    use_container_width=True,

    hide_index=True

)


# ============================================================
# DETECT STUDENT NAME
# ============================================================

if "Name" in df.columns:

    student_names = (

        df["Name"]

        .fillna("")

        .astype(str)

        .str.strip()

    )


elif "Student_Name" in df.columns:

    student_names = (

        df["Student_Name"]

        .fillna("")

        .astype(str)

        .str.strip()

    )


elif (
    "First_Name" in df.columns
    and
    "Last_Name" in df.columns
):

    student_names = (

        df["First_Name"]

        .fillna("")

        .astype(str)

        .str.strip()

        + " "

        + df["Last_Name"]

        .fillna("")

        .astype(str)

        .str.strip()

    )


elif (
    "First Name" in df.columns
    and
    "Last Name" in df.columns
):

    student_names = (

        df["First Name"]

        .fillna("")

        .astype(str)

        .str.strip()

        + " "

        + df["Last Name"]

        .fillna("")

        .astype(str)

        .str.strip()

    )


elif "First_Name" in df.columns:

    student_names = (

        df["First_Name"]

        .fillna("")

        .astype(str)

        .str.strip()

    )


elif "First Name" in df.columns:

    student_names = (

        df["First Name"]

        .fillna("")

        .astype(str)

        .str.strip()

    )


else:

    st.error(
        "❌ Student name column was not found."
    )

    st.info(
        "The dataset should contain Name, "
        "Student_Name, or First Name + Last Name."
    )

    st.stop()


# ============================================================
# CLEAN STUDENT NAMES
# ============================================================

student_names = student_names.replace(
    "",
    "Unknown Student"
)


# ============================================================
# REMOVE DUPLICATE DISPLAY NAMES
# ============================================================

student_options = list(
    dict.fromkeys(
        student_names.tolist()
    )
)


# ============================================================
# STUDENT SELECTION
# ============================================================

st.header("🎯 Student Analysis")


selected_student = st.selectbox(

    "Select Student",

    student_options,

    key="analysis_student_selection"

)


# ============================================================
# FIND STUDENT
# ============================================================

matching_indices = (

    student_names[
        student_names == selected_student
    ]

    .index

    .tolist()

)


if len(matching_indices) == 0:

    st.error(
        "❌ Selected student could not be found."
    )

    st.stop()


selected_index = matching_indices[0]


student_data = df.loc[
    selected_index
]


# ============================================================
# STUDENT INFORMATION
# ============================================================

student_name = selected_student


roll_number = get_student_value(

    student_data,

    [

        "Roll_No",

        "Roll_Number",

        "Roll",

        "Roll No",

        "Roll Number",

        "RollNo"

    ]

)


class_name = get_student_value(

    student_data,

    [

        "Class",

        "Class_Name",

        "Class Name"

    ]

)


section = get_student_value(

    student_data,

    [

        "Section",

        "section"

    ]

)


father_name = get_student_value(

    student_data,

    [

        "Father_Name",

        "FatherName",

        "Father Name"

    ]

)


mother_name = get_student_value(

    student_data,

    [

        "Mother_Name",

        "MotherName",

        "Mother Name"

    ]

)


address = get_student_value(

    student_data,

    [

        "Address",

        "Student_Address",

        "Permanent_Address",

        "Permanent Address"

    ]

)


# ============================================================
# DISPLAY STUDENT INFORMATION
# ============================================================

st.subheader(
    "👤 Student Information"
)


info_col1, info_col2, info_col3 = st.columns(3)


with info_col1:

    st.write(
        f"**Name:** {student_name}"
    )

    st.write(
        f"**Roll Number:** {roll_number}"
    )


with info_col2:

    st.write(
        f"**Father's Name:** {father_name}"
    )

    st.write(
        f"**Mother's Name:** {mother_name}"
    )


with info_col3:

    st.write(
        f"**Class:** {class_name}"
    )

    st.write(
        f"**Section:** {section}"
    )


st.write(
    f"**Address:** {address}"
)


# ============================================================
# SUBJECT SELECTION
# ============================================================

st.subheader(
    "📖 Select Subject"
)


selected_subject = st.selectbox(

    "Subject",

    ["All Subjects"] + subject_pool,

    key="analysis_subject_selection"

)


# ============================================================
# ALL SUBJECTS
# ============================================================

if selected_subject == "All Subjects":

    st.subheader(
        f"📊 Overall Performance — {student_name}"
    )


    student_marks = []


    for subject in subject_pool:

        marks = pd.to_numeric(

            student_data[subject],

            errors="coerce"

        )


        if pd.isna(marks):

            marks = 0


        student_marks.append(
            float(marks)
        )


    # --------------------------------------------------------
    # TOTAL MARKS
    # --------------------------------------------------------

    total_marks = sum(
        student_marks
    )


    # Assuming each subject is out of 100

    maximum_marks = (
        len(subject_pool) * 100
    )


    # --------------------------------------------------------
    # PERCENTAGE
    # --------------------------------------------------------

    if maximum_marks > 0:

        percentage = (

            total_marks
            /
            maximum_marks

        ) * 100

    else:

        percentage = 0


    # --------------------------------------------------------
    # GRADE
    # --------------------------------------------------------

    overall_grade = calculate_grade(
        percentage
    )


    # --------------------------------------------------------
    # FAILED SUBJECTS
    # --------------------------------------------------------

    failed_subjects = []


    for subject, marks in zip(

        subject_pool,

        student_marks

    ):

        if marks < 35:

            failed_subjects.append(
                subject
            )


    # --------------------------------------------------------
    # RESULT
    # --------------------------------------------------------

    if len(failed_subjects) == 0:

        result = "PASS"

    else:

        result = "FAIL"


    # ========================================================
    # METRICS
    # ========================================================

    col1, col2, col3, col4 = st.columns(4)


    with col1:

        st.metric(

            "Total Marks",

            f"{total_marks:.0f}/{maximum_marks}"

        )


    with col2:

        st.metric(

            "Percentage",

            f"{percentage:.2f}%"

        )


    with col3:

        st.metric(

            "Grade",

            overall_grade

        )


    with col4:

        st.metric(

            "Result",

            result

        )


    # ========================================================
    # RESULT MESSAGE
    # ========================================================

    if result == "PASS":

        st.success(
            "✅ Student has passed all subjects."
        )

    else:

        st.error(

            "❌ Failed Subjects: "
            +
            ", ".join(failed_subjects)

        )


    # ========================================================
    # SUBJECT TABLE
    # ========================================================

    student_subject_df = pd.DataFrame({

        "Subject": subject_pool,

        "Marks": student_marks

    })


    student_subject_df["Grade"] = (

        student_subject_df["Marks"]

        .apply(calculate_grade)

    )


    student_subject_df["Marks"] = (

        student_subject_df["Marks"]

        .round(0)

        .astype(int)

    )


    st.subheader(
        "📚 Individual Subject Marks"
    )


    st.dataframe(

        student_subject_df,

        use_container_width=True,

        hide_index=True

    )


    # ========================================================
    # CHART
    # ========================================================

    st.subheader(
        "📈 Subject Performance"
    )


    chart_data = (

        student_subject_df

        .set_index("Subject")

        [["Marks"]]

    )


    st.bar_chart(
        chart_data
    )


# ============================================================
# INDIVIDUAL SUBJECT ANALYSIS
# ============================================================

else:

    st.subheader(

        f"📚 {selected_subject} Analysis"

    )


    # --------------------------------------------------------
    # STUDENT MARKS
    # --------------------------------------------------------

    student_marks = pd.to_numeric(

        student_data[selected_subject],

        errors="coerce"

    )


    if pd.isna(student_marks):

        student_marks = 0


    student_marks = float(
        student_marks
    )


    # --------------------------------------------------------
    # CLASS MARKS
    # --------------------------------------------------------

    class_marks = pd.to_numeric(

        df[selected_subject],

        errors="coerce"

    )


    subject_average = (
        class_marks.mean()
    )


    subject_highest = (
        class_marks.max()
    )


    subject_lowest = (
        class_marks.min()
    )


    # --------------------------------------------------------
    # GRADE
    # --------------------------------------------------------

    student_grade = calculate_grade(
        student_marks
    )


    # ========================================================
    # METRICS
    # ========================================================

    col1, col2, col3, col4 = st.columns(4)


    with col1:

        st.metric(

            "Student Marks",

            f"{student_marks:.0f}"

        )


    with col2:

        st.metric(

            "Class Average",

            f"{subject_average:.2f}"

        )


    with col3:

        st.metric(

            "Highest",

            f"{subject_highest:.0f}"

        )


    with col4:

        st.metric(

            "Lowest",

            f"{subject_lowest:.0f}"

        )


    st.info(

        f"Grade in {selected_subject}: "
        f"**{student_grade}**"

    )


    # ========================================================
    # COMPARISON
    # ========================================================

    difference = (

        student_marks
        -
        subject_average

    )


    if difference > 0:

        st.success(

            f"🟢 {student_name} scored "
            f"{difference:.2f} marks above "
            "the class average."

        )


    elif difference < 0:

        st.warning(

            f"🟡 {student_name} scored "
            f"{abs(difference):.2f} marks below "
            "the class average."

        )


    else:

        st.info(

            f"{student_name} scored exactly "
            "at the class average."

        )


    # ========================================================
    # CHART
    # ========================================================

    comparison_df = pd.DataFrame({

        "Category": [

            "Student",

            "Class Average",

            "Highest",

            "Lowest"

        ],

        "Marks": [

            student_marks,

            subject_average,

            subject_highest,

            subject_lowest

        ]

    })


    st.bar_chart(

        comparison_df.set_index(
            "Category"
        )["Marks"]

    )


# ============================================================
# SELECTED STUDENT ATTENDANCE
# ============================================================

if attendance_column is not None:

    st.header(
        "📅 Selected Student Attendance"
    )


    student_attendance = pd.to_numeric(

        student_data[attendance_column],

        errors="coerce"

    )


    if pd.notna(student_attendance):

        st.metric(

            "Attendance",

            f"{float(student_attendance):.1f}%"

        )

    else:

        st.info(
            "Attendance is not available for this student."
        )


# ============================================================
# TEACHER REMARKS
# ============================================================

st.header(
    "📝 Teacher's Remarks"
)


teacher_remarks = st.text_area(

    "Enter remarks for this student",

    placeholder=(
        "Example: Student has shown good "
        "performance throughout the semester. "
        "Needs to improve consistency in Mathematics."
    ),

    height=120,

    key="teacher_remarks_box"

)


# ============================================================
# PDF REPORT FUNCTION
# ============================================================

def create_student_report(

    student_name,

    roll_number,

    class_name,

    section,

    father_name,

    mother_name,

    address,

    attendance,

    subject_data,

    total_marks,

    maximum_marks,

    percentage,

    overall_grade,

    result,

    teacher_remarks

):

    # --------------------------------------------------------
    # FILE NAME
    # --------------------------------------------------------

    safe_name = (

        str(student_name)

        .replace("/", "_")

        .replace("\\", "_")

        .replace(" ", "_")

    )


    report_file = (

        f"{safe_name}_Performance_Report.pdf"

    )


    # --------------------------------------------------------
    # DOCUMENT
    # --------------------------------------------------------

    doc = SimpleDocTemplate(

        report_file,

        pagesize=A4,

        rightMargin=18 * mm,

        leftMargin=18 * mm,

        topMargin=18 * mm,

        bottomMargin=18 * mm

    )


    # --------------------------------------------------------
    # STYLES
    # --------------------------------------------------------

    styles = getSampleStyleSheet()


    title_style = ParagraphStyle(

        "ReportTitle",

        parent=styles["Title"],

        alignment=TA_CENTER,

        fontSize=18,

        leading=22,

        spaceAfter=6

    )


    subtitle_style = ParagraphStyle(

        "Subtitle",

        parent=styles["Normal"],

        alignment=TA_CENTER,

        fontSize=10,

        leading=14,

        spaceAfter=12

    )


    heading_style = ParagraphStyle(

        "Heading",

        parent=styles["Heading2"],

        fontSize=13,

        leading=16,

        spaceBefore=8,

        spaceAfter=8

    )


    normal_style = ParagraphStyle(

        "NormalCustom",

        parent=styles["Normal"],

        fontSize=9.5,

        leading=13

    )


    story = []


    # ========================================================
    # TITLE
    # ========================================================

    story.append(

        Paragraph(

            "STUDENT PERFORMANCE REPORT",

            title_style

        )

    )


    story.append(

        Paragraph(

            "Academic Performance Report",

            subtitle_style

        )

    )


    # ========================================================
    # STUDENT INFORMATION
    # ========================================================

    story.append(

        Paragraph(

            "Student Information",

            heading_style

        )

    )


    student_info = [

        [

            "Student Name",

            student_name,

            "Roll Number",

            roll_number

        ],

        [

            "Class",

            class_name,

            "Section",

            section

        ],

        [

            "Father's Name",

            father_name,

            "Mother's Name",

            mother_name

        ],

        [

            "Address",

            Paragraph(

                str(address),

                normal_style

            ),

            "Attendance",

            attendance

        ]

    ]


    info_table = Table(

        student_info,

        colWidths=[

            32 * mm,

            58 * mm,

            32 * mm,

            48 * mm

        ]

    )


    info_table.setStyle(

        TableStyle([

            (

                "GRID",

                (0, 0),

                (-1, -1),

                0.5,

                colors.grey

            ),

            (

                "BACKGROUND",

                (0, 0),

                (0, -1),

                colors.lightgrey

            ),

            (

                "BACKGROUND",

                (2, 0),

                (2, -1),

                colors.lightgrey

            ),

            (

                "FONTNAME",

                (0, 0),

                (0, -1),

                "Helvetica-Bold"

            ),

            (

                "FONTNAME",

                (2, 0),

                (2, -1),

                "Helvetica-Bold"

            ),

            (

                "VALIGN",

                (0, 0),

                (-1, -1),

                "MIDDLE"

            ),

            (

                "PADDING",

                (0, 0),

                (-1, -1),

                6

            )

        ])

    )


    story.append(
        info_table
    )


    story.append(
        Spacer(1, 12)
    )


    # ========================================================
    # ACADEMIC PERFORMANCE
    # ========================================================

    story.append(

        Paragraph(

            "Academic Performance",

            heading_style

        )

    )


    subject_table = [

        [

            "Subject",

            "Marks",

            "Grade"

        ]

    ]


    for item in subject_data:

        subject_table.append(

            [

                item["Subject"],

                str(
                    int(item["Marks"])
                ),

                item["Grade"]

            ]

        )


    performance_table = Table(

        subject_table,

        colWidths=[

            85 * mm,

            40 * mm,

            40 * mm

        ],

        repeatRows=1

    )


    performance_table.setStyle(

        TableStyle([

            (

                "GRID",

                (0, 0),

                (-1, -1),

                0.5,

                colors.grey

            ),

            (

                "BACKGROUND",

                (0, 0),

                (-1, 0),

                colors.lightgrey

            ),

            (

                "FONTNAME",

                (0, 0),

                (-1, 0),

                "Helvetica-Bold"

            ),

            (

                "ALIGN",

                (1, 1),

                (-1, -1),

                "CENTER"

            ),

            (

                "PADDING",

                (0, 0),

                (-1, -1),

                7

            )

        ])

    )


    story.append(
        performance_table
    )


    story.append(
        Spacer(1, 12)
    )


    # ========================================================
    # OVERALL RESULT
    # ========================================================

    story.append(

        Paragraph(

            "Overall Result",

            heading_style

        )

    )


    result_table = Table(

        [

            [

                "Total Marks",

                f"{total_marks:.0f} / {maximum_marks}"

            ],

            [

                "Percentage",

                f"{percentage:.2f}%"

            ],

            [

                "Overall Grade",

                overall_grade

            ],

            [

                "Result",

                result

            ]

        ],

        colWidths=[

            65 * mm,

            100 * mm

        ]

    )


    result_table.setStyle(

        TableStyle([

            (

                "GRID",

                (0, 0),

                (-1, -1),

                0.5,

                colors.grey

            ),

            (

                "BACKGROUND",

                (0, 0),

                (0, -1),

                colors.lightgrey

            ),

            (

                "FONTNAME",

                (0, 0),

                (0, -1),

                "Helvetica-Bold"

            ),

            (

                "PADDING",

                (0, 0),

                (-1, -1),

                7

            )

        ])

    )


    story.append(
        result_table
    )


    story.append(
        Spacer(1, 15)
    )


    # ========================================================
    # TEACHER REMARKS
    # ========================================================

    story.append(

        Paragraph(

            "Teacher's Remarks",

            heading_style

        )

    )


    remarks = teacher_remarks.strip()


    if not remarks:

        remarks = "No remarks entered."


    # Basic HTML escaping

    remarks = (

        remarks

        .replace("&", "&amp;")

        .replace("<", "&lt;")

        .replace(">", "&gt;")

        .replace("\n", "<br/>")

    )


    story.append(

        Paragraph(

            remarks,

            normal_style

        )

    )


    story.append(
        Spacer(1, 35)
    )


    # ========================================================
    # SIGNATURES
    # ========================================================

    signature_table = Table(

        [

            [

                "________________________",

                "________________________"

            ],

            [

                "Class Teacher",

                "Principal"

            ]

        ],

        colWidths=[

            82 * mm,

            82 * mm

        ]

    )


    signature_table.setStyle(

        TableStyle([

            (

                "ALIGN",

                (0, 0),

                (-1, -1),

                "CENTER"

            ),

            (

                "FONTNAME",

                (0, 1),

                (-1, 1),

                "Helvetica-Bold"

            ),

            (

                "TOPPADDING",

                (0, 0),

                (-1, -1),

                5

            )

        ])

    )


    story.append(
        signature_table
    )


    # ========================================================
    # BUILD PDF
    # ========================================================

    doc.build(
        story
    )


    return report_file


# ============================================================
# GENERATE REPORT
# ============================================================

st.header(
    "📄 Student Report"
)


if st.button(

    "Generate Student Report",

    type="primary",

    use_container_width=True,

    key="generate_student_report"

):

    # ========================================================
    # BUILD SUBJECT DATA
    # ========================================================

    report_subjects = []


    for subject in subject_pool:

        marks = pd.to_numeric(

            student_data[subject],

            errors="coerce"

        )


        if pd.isna(marks):

            marks = 0


        marks = float(marks)


        report_subjects.append({

            "Subject": subject,

            "Marks": marks,

            "Grade": calculate_grade(
                marks
            )

        })


    # ========================================================
    # TOTAL MARKS
    # ========================================================

    total_marks = sum(

        item["Marks"]

        for item in report_subjects

    )


    maximum_marks = (

        len(subject_pool) * 100

    )


    # ========================================================
    # PERCENTAGE
    # ========================================================

    if maximum_marks > 0:

        percentage = (

            total_marks
            /
            maximum_marks

        ) * 100

    else:

        percentage = 0


    # ========================================================
    # OVERALL GRADE
    # ========================================================

    overall_grade = calculate_grade(
        percentage
    )


    # ========================================================
    # RESULT
    # ========================================================

    failed_subjects = [

        item["Subject"]

        for item in report_subjects

        if item["Marks"] < 35

    ]


    if len(failed_subjects) == 0:

        result = "PASS"

    else:

        result = "FAIL"


    # ========================================================
    # ATTENDANCE
    # ========================================================

    if attendance_column is not None:

        attendance_value = pd.to_numeric(

            student_data[
                attendance_column
            ],

            errors="coerce"

        )


        if pd.notna(attendance_value):

            attendance = (

                f"{float(attendance_value):.1f}%"

            )

        else:

            attendance = "Not Available"

    else:

        attendance = "Not Available"


    # ========================================================
    # CREATE PDF
    # ========================================================

    try:

        pdf_file = create_student_report(

            student_name=student_name,

            roll_number=roll_number,

            class_name=class_name,

            section=section,

            father_name=father_name,

            mother_name=mother_name,

            address=address,

            attendance=attendance,

            subject_data=report_subjects,

            total_marks=total_marks,

            maximum_marks=maximum_marks,

            percentage=percentage,

            overall_grade=overall_grade,

            result=result,

            teacher_remarks=teacher_remarks

        )


        st.success(
            "✅ Student report generated successfully!"
        )


        # ====================================================
        # DOWNLOAD PDF
        # ====================================================

        with open(

            pdf_file,

            "rb"

        ) as file:

            pdf_bytes = file.read()


        st.download_button(

            label="⬇️ Download Student Report",

            data=pdf_bytes,

            file_name=pdf_file,

            mime="application/pdf",

            use_container_width=True,

            key="download_student_report"

        )


    except Exception as e:

        st.error(

            f"❌ Error generating report: {e}"

        )