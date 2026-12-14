import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path

# Path Definitions

base_dataset = str(Path.cwd().parent) + '\\data\\pyproj_data.csv'
base_dataset_2 = str(Path.cwd().parent) + '\\PyProj\\data\\pyproj_data.csv'


st.title("Student Grade Dashboard")
st.header("A dashboard parsing and visualizing the student data stored in a csv file.")
st.divider()
st.subheader("A base dataset exists to showcase how this dashboard would work, you can upload your own dataset.")

# Checking if a dataset has been uploaded yet

uploaded_dataset = st.file_uploader(label="Upload a csv file up to 10 MBs in size and with a similar structure as shown below.",
                type="csv", max_upload_size=10)

if not uploaded_dataset:
    try:
        df = pd.read_csv(base_dataset)
    except FileNotFoundError:
        df = pd.read_csv(base_dataset_2)
else:
    df = pd.read_csv(uploaded_dataset)

df.rename(columns={"first_name": "First Name", "last_name": "Last Name", "python": "Python",
                   "math": "Math", "english": "English"}, inplace=True)

# User control over the dataset

subject = st.radio(label="**Choose a subject**", options=("Python", "Math", "English"))

value = st.slider(label="**Choose a minimum grade**", min_value=0, max_value=20, value=0, step=1)

want_nones = st.checkbox(label="Remove None Values?")

df_only_names = df.drop(columns=["Python", "Math", "English"])
df_one_subject = pd.concat(objs=[df_only_names, pd.DataFrame(df[subject])], axis=1)

if want_nones:
    st.dataframe(df[df[subject] >= value].dropna(), hide_index=True)
    st.dataframe(df_one_subject[df_one_subject[subject] >= value].dropna(), hide_index=True)
else:
    st.dataframe(df[df[subject] >= value], hide_index=True)
    st.dataframe(df_one_subject[df_one_subject[subject] >= value], hide_index=True)

st.divider()

# readying the plotting dataframe

df_averages = df.copy()

try:
    df_average_subject = pd.DataFrame({"Subject": ["Math", "Python", "English"],
                                   "Average Grade": [round(df_averages["Math"].dropna().mean(), 2), round(df_averages["Python"].dropna().mean(), 2),
                                                     round(df_averages["English"].dropna().mean(), 2)]})
    st.dataframe(df_average_subject, hide_index=True)
    st.markdown("*Note that 'None' rows have been dropped where appropriate.*")

except Exception as e:
    st.error("Csv file format is incorrect")
    st.text(e)

fig, ax = plt.subplots()

ax.bar(df_average_subject["Subject"], df_average_subject["Average Grade"])
ax.set(xlabel="Subject", ylabel="Average Grade")
ax.set_title("Average Grade Per Subject")
ax.set_yticks(range(21), minor=True)
ax.grid(which="major", color="gray", linestyle="-", linewidth=0.5, axis="y", alpha=0.5)

st.pyplot(fig)

st.divider()

# finding, then showing, the student with the highest average

try:
    df_only_nums = df.drop(columns=["First Name", "Last Name"])

    df_average_student = pd.concat(objs=[df_only_names, pd.DataFrame({"Average Grade": df_only_nums.mean(axis=1, numeric_only=True)})], axis=1)
    df_average_student["Average Grade"] = round(df_average_student["Average Grade"], 2)
except Exception:
    st.error("Creating dataframe error")

if not df_average_student.empty:
    st.dataframe(df_average_student, hide_index=True)
else:
    pass

try:
    student_highest_average_name = df_average_student["First Name"].max() + " "+ df_average_student["Last Name"].max()
    student_highest_average_grade = df_average_student["Average Grade"].max()
except Exception:
    st.error("Finding highest average grade error")

df_table_display = pd.DataFrame( data={
    "Student Name": student_highest_average_name,
    "Student Average Grade": student_highest_average_grade
}, index=[0])

st.markdown("""#### Student with the highest average grade:""")


st.table(df_table_display, alt="The student with the highest average grade", hide_index=True)