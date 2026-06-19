import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="Workforce Skills Gap Tracker", layout="wide")

st.title("🧠 Workforce Skills Gap & Certification Tracker")

st.markdown("""
Upload your employee, qualification, and training data to analyze:
- Skill coverage gaps
- Expiry risks
- Compliance readiness
- Training needs
""")

# ---------------------------
# Upload data
# ---------------------------
st.header("📂 Data Input")

emp_file = st.file_uploader("Upload Employee Data (CSV)", type=["csv"])
qual_file = st.file_uploader("Upload Qualification Data (CSV)", type=["csv"])
train_file = st.file_uploader("Upload Training Data (CSV)", type=["csv"])

if emp_file and qual_file:
    employees = pd.read_csv(emp_file)
    qualifications = pd.read_csv(qual_file)

    training = None
    if train_file:
        training = pd.read_csv(train_file)

    st.subheader("👥 Employees")
    st.dataframe(employees)

    st.subheader("🎓 Qualifications")
    st.dataframe(qualifications)

    if training is not None:
        st.subheader("📚 Training Records")
        st.dataframe(training)

    # ---------------------------
    # STEP 1: Validation
    # ---------------------------
    st.header("STEP 1 — MATRIX VALIDATION")

    emp_ids = set(employees["employee_id"].astype(str))
    qual_emp_ids = set(qualifications["employee_id"].astype(str))

    missing_quals = emp_ids - qual_emp_ids

    st.write("🚨 Employees with ZERO qualifications:")
    st.write(list(missing_quals) if missing_quals else "None")

    # ---------------------------
    # STEP 2: Expiry Analysis
    # ---------------------------
    st.header("STEP 2 — EXPIRY RISK REPORT")

    today = datetime.today()

    qualifications["expiry_date"] = pd.to_datetime(qualifications["expiry_date"], errors="coerce")

    def calc_days(expiry):
        if pd.isna(expiry):
            return None
        return (expiry - today).days

    qualifications["days_remaining"] = qualifications["expiry_date"].apply(calc_days)

    def status(days):
        if days is None:
            return "EXPIRED"
        if days < 0:
            return "EXPIRED"
        elif days <= 90:
            return "EXPIRES_SOON"
        else:
            return "CURRENT"

    qualifications["status"] = qualifications["days_remaining"].apply(status)

    exp_report = qualifications.sort_values(by="days_remaining")

    st.dataframe(exp_report[[
        "employee_id", "skill_code", "expiry_date",
        "days_remaining", "status"
    ]])

    # ---------------------------
    # Summary
    # ---------------------------
    st.subheader("📊 Summary")
    st.write({
        "Total Records": len(qualifications),
        "Expired": len(qualifications[qualifications["status"] == "EXPIRED"]),
        "Expiring ≤90 days": len(qualifications[qualifications["status"] == "EXPIRES_SOON"]),
        "Current": len(qualifications[qualifications["status"] == "CURRENT"]),
    })

    # ---------------------------
    # STEP 3: Simple Coverage View
    # ---------------------------
    st.header("STEP 3 — SKILL COVERAGE SNAPSHOT")

    if "work_centre" in employees.columns:
        merged = qualifications.merge(employees, on="employee_id", how="left")

        coverage = merged[merged["status"] == "CURRENT"] \
            .groupby(["work_centre", "skill_code"])["employee_id"] \
            .nunique().reset_index()

        coverage.rename(columns={"employee_id": "qualified_count"}, inplace=True)

        st.dataframe(coverage)

    # ---------------------------
    # STEP 4: Simple Training Suggestions
    # ---------------------------
    st.header("STEP 4 — TRAINING INSIGHTS")

    if training is not None:
        st.write("Employees in training records:")
        st.dataframe(training.groupby("skill_code").count())

    st.success("Analysis complete ✅")
else:
    st.info("Please upload Employee + Qualification CSV files to begin analysis.")