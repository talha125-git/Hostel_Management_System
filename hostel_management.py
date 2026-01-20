import streamlit as st
import pandas as pd
import os

# ---------------- FILES ----------------
STUDENTS_FILE = "students.csv"
ROOMS_FILE = "rooms.csv"

# ---------------- CONSTANTS ----------------
STUDENT_FEE = 16000  # PKR

# ---------------- ROOM TYPE LOGIC ----------------
def assign_room_type(room_num: int) -> int:
    if 1 <= room_num <= 10:
        return 1
    elif 11 <= room_num <= 25:
        return 2
    elif 26 <= room_num <= 30:
        return 3
    elif 31 <= room_num <= 50:
        return 4
    return 1

# ---------------- LOAD DATA ----------------
def load_data():
    # ROOMS
    if os.path.exists(ROOMS_FILE):
        rooms_df = pd.read_csv(ROOMS_FILE, index_col=0)
        rooms_df.index = rooms_df.index.map(lambda x: str(int(x)))
        rooms = rooms_df.to_dict(orient="index")
    else:
        rooms = {
            str(i): {
                "capacity": assign_room_type(i),
                "occupied": 0,
                "type": assign_room_type(i)
            } for i in range(1, 51)
        }
        pd.DataFrame(rooms).T.to_csv(ROOMS_FILE)

    # STUDENTS
    if os.path.exists(STUDENTS_FILE):
        try:
            students = pd.read_csv(STUDENTS_FILE).to_dict(orient="records")
        except:
            students = []
    else:
        students = []

    return rooms, students

# ---------------- FIX ROOM OCCUPANCY ----------------
def fix_room_occupancy(rooms, students):
    for r in rooms:
        rooms[r]["occupied"] = 0

    for s in students:
        room = str(s["room"])
        if room in rooms:
            rooms[room]["occupied"] += 1

    pd.DataFrame(rooms).T.to_csv(ROOMS_FILE)

# ---------------- INIT ----------------
rooms, students = load_data()
fix_room_occupancy(rooms, students)

# ---------------- PAGE CONFIG ----------------
st.set_page_config("Hostel Management System", layout="wide")
st.title("🏠 Hostel Management System")

# ---------------- SIDEBAR ----------------
st.sidebar.title("🏨 Hostel Menu")

if "page" not in st.session_state:
    st.session_state.page = "Dashboard"

menu = {
    "📊 Dashboard": "Dashboard",
    "➕ Add Student": "Add",
    "📋 View Records": "View",
    "✏️ Edit / Delete": "Edit",
    "⚙️ Reset System": "Reset"
}

for label, page in menu.items():
    if st.sidebar.button(label, use_container_width=True):
        st.session_state.page = page

# --- Bottom Credit ---
st.sidebar.markdown("---")
st.sidebar.markdown(
    """
    <div style='text-align: center; color: grey;'>
        by <b>Abutalha 4279</b><br/>Rowaid 4306 <br/>Ehtesham 4299
    </div>
    <div style='text-align: center; color: grey;'>
        To <b>Sir Muhammad Ijaz</b> 
    </div>
    """, 
    unsafe_allow_html=True
)
# ---------------- DASHBOARD ----------------
if st.session_state.page == "Dashboard":
    st.subheader("📊 Hostel Overview")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Rooms", len(rooms))
    col2.metric("Total Students", len(students))
    col3.metric("Fee Paid", sum(1 for s in students if s["fee_paid"] > 0))
    col4.metric("Total Collected", f"{sum(s['fee_paid'] for s in students)} PKR")

    st.divider()
    data = []
    for r in sorted(rooms.keys(), key=int):
        d = rooms[r]
        data.append({
            "Room": r,
            "Type": d["type"],
            "Capacity": d["capacity"],
            "Occupied": d["occupied"],
            "Status": "🔴 Full" if d["occupied"] >= d["capacity"] else "🟢 Available"
        })

    st.dataframe(pd.DataFrame(data), use_container_width=True)

# ---------------- ADD STUDENT ----------------
elif st.session_state.page == "Add":
    st.subheader("➕ Add Student")

    with st.form("add_student", clear_on_submit=True):
        name = st.text_input("Name")
        sid = st.text_input("Student ID")
        dept = st.text_input("Department")

        available_rooms = sorted(
            [r for r, d in rooms.items() if d["occupied"] < d["capacity"]],
            key=int
        )

        room = st.selectbox("Available Room", available_rooms)
        fee = st.checkbox("Fee Paid (16,000 PKR)")

        submit = st.form_submit_button("Add")

        if submit:
            if not name or not sid:
                st.error("Fill all fields")
            else:
                students.append({
                    "name": name,
                    "id": sid,
                    "department": dept,
                    "room": room,
                    "room_type": rooms[room]["type"],
                    "fee_paid": STUDENT_FEE if fee else 0
                })

                rooms[room]["occupied"] += 1
                pd.DataFrame(students).to_csv(STUDENTS_FILE, index=False)
                pd.DataFrame(rooms).T.to_csv(ROOMS_FILE)
                st.success("Student Added!")
                st.balloons()

# ---------------- VIEW RECORDS ----------------
elif st.session_state.page == "View":
    st.subheader("📋 Student Records")

    if students:
        df = pd.DataFrame(students)
        df["Fee Status"] = df["fee_paid"].apply(lambda x: "✅ Paid" if x > 0 else "❌ Unpaid")
        st.dataframe(df.drop(columns=["fee_paid"]), use_container_width=True)
    else:
        st.info("No records found")

# ---------------- EDIT / DELETE ----------------
elif st.session_state.page == "Edit":
    st.subheader("✏️ Edit / Delete Student")

    if not students:
        st.info("No students available")
    else:
        ids = [str(s["id"]) for s in students]
        selected = st.selectbox("Select Student ID", ids)
        idx = next(i for i, s in enumerate(students) if str(s["id"]) == selected)
        s = students[idx]

        with st.form("edit_form"):
            name = st.text_input("Name", s["name"])
            dept = st.text_input("Department", s["department"])
            new_room = st.selectbox(
                "Room",
                sorted(rooms.keys(), key=int),
                index=sorted(rooms.keys(), key=int).index(str(s["room"]))
            )
            fee = st.checkbox("Fee Paid", value=s["fee_paid"] > 0)
            update = st.form_submit_button("Update")

            if update:
                old_room = str(s["room"])

                if new_room != old_room:
                    if rooms[new_room]["occupied"] >= rooms[new_room]["capacity"]:
                        st.error("Room is full")
                        st.stop()
                    rooms[old_room]["occupied"] -= 1
                    rooms[new_room]["occupied"] += 1
                    s["room"] = new_room
                    s["room_type"] = rooms[new_room]["type"]

                s["name"] = name
                s["department"] = dept
                s["fee_paid"] = STUDENT_FEE if fee else 0

                pd.DataFrame(students).to_csv(STUDENTS_FILE, index=False)
                pd.DataFrame(rooms).T.to_csv(ROOMS_FILE)
                st.success("Updated Successfully")
                st.rerun()

        st.divider()
        if st.button("🗑 Delete Student"):
            room = str(s["room"])
            rooms[room]["occupied"] -= 1
            students.pop(idx)

            pd.DataFrame(students).to_csv(STUDENTS_FILE, index=False)
            pd.DataFrame(rooms).T.to_csv(ROOMS_FILE)
            st.warning("Student Deleted")
            st.rerun()

# ---------------- RESET ----------------
elif st.session_state.page == "Reset":
    st.error("⚠ This will delete ALL data")

    confirm = st.text_input("Type RESET to confirm")
    if st.button("Delete Everything"):
        if confirm == "RESET":
            if os.path.exists(STUDENTS_FILE): os.remove(STUDENTS_FILE)
            if os.path.exists(ROOMS_FILE): os.remove(ROOMS_FILE)
            st.success("System Reset. Refresh Page.")
        else:
            st.warning("Wrong confirmation")


