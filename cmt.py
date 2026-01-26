# Import necessary libraries
import streamlit as st  # For creating web application interface
import pandas as pd     # For data manipulation and CSV file handling
import os               # For operating system interactions (file existence checks)

# ---------------- FILES ----------------
# Define file names for storing student and room data
STUDENTS_FILE = "students.csv"  # CSV file to store student records
ROOMS_FILE = "rooms.csv"        # CSV file to store room information

# ---------------- CONSTANTS ----------------
STUDENT_FEE = 16000  # PKR - Fixed fee amount per student in Pakistani Rupees

# ---------------- ROOM TYPE LOGIC ----------------
def assign_room_type(room_num: int) -> int:
    """
    Assign room type based on room number ranges.
    Room types determine capacity (1-4 persons per room).
    
    Parameters:
    room_num (int): The room number
    
    Returns:
    int: Room type (capacity)
    """
    # Type 1: Rooms 1-10 (capacity 1)
    if 1 <= room_num <= 10:
        return 1
    # Type 2: Rooms 11-25 (capacity 2)  
    elif 11 <= room_num <= 25:
        return 2
    # Type 3: Rooms 26-30 (capacity 3)
    elif 26 <= room_num <= 30:
        return 3
    # Type 4: Rooms 31-50 (capacity 4)
    elif 31 <= room_num <= 50:
        return 4
    # Default to type 1 if room number is outside expected range
    return 1

# ---------------- LOAD DATA ----------------
def load_data():
    """
    Load student and room data from CSV files.
    If files don't exist, create default data structures.
    
    Returns:
    tuple: (rooms dictionary, students list)
    """
    # ROOMS DATA LOADING
    if os.path.exists(ROOMS_FILE):  # Check if rooms file exists
        # Read existing rooms data from CSV
        rooms_df = pd.read_csv(ROOMS_FILE, index_col=0)  # Use first column as index
        rooms_df.index = rooms_df.index.map(lambda x: str(int(x)))  # Convert index to string
        rooms = rooms_df.to_dict(orient="index")  # Convert DataFrame to dictionary
    else:
        # Create default rooms data if file doesn't exist
        rooms = {
            str(i): {  # Room number as string key
                "capacity": assign_room_type(i),  # Get room capacity
                "occupied": 0,  # Initially no students
                "type": assign_room_type(i)  # Room type
            } for i in range(1, 51)  # Create rooms 1 to 50
        }
        # Save default rooms to CSV file
        pd.DataFrame(rooms).T.to_csv(ROOMS_FILE)  # Transpose and save

    # STUDENTS DATA LOADING
    if os.path.exists(STUDENTS_FILE):  # Check if students file exists
        try:
            # Read existing students data
            students = pd.read_csv(STUDENTS_FILE).to_dict(orient="records")  # Convert to list of dicts
        except:
            # If file is corrupted, start with empty list
            students = []
    else:
        # Create empty students list if file doesn't exist
        students = []

    return rooms, students  # Return both data structures

# ---------------- FIX ROOM OCCUPANCY ----------------
def fix_room_occupancy(rooms, students):
    """
    Recalculate and update room occupancy based on current student assignments.
    This ensures data consistency between rooms and students.
    
    Parameters:
    rooms (dict): Rooms dictionary
    students (list): List of student records
    """
    # Reset all room occupancy to 0
    for r in rooms:
        rooms[r]["occupied"] = 0

    # Count students in each room
    for s in students:
        room = str(s["room"])  # Get room number as string
        if room in rooms:  # Check if room exists
            rooms[room]["occupied"] += 1  # Increment occupancy

    # Save updated rooms data to CSV
    pd.DataFrame(rooms).T.to_csv(ROOMS_FILE)

# ---------------- INIT ----------------
# Load data when app starts
rooms, students = load_data()
# Ensure room occupancy counts are accurate
fix_room_occupancy(rooms, students)

# ---------------- PAGE CONFIG ----------------
# Configure Streamlit page settings
st.set_page_config("Hostel Management System", layout="wide")  # Set page title and layout
st.title("🏠 Hostel Management System")  # Display main title

# ---------------- SIDEBAR ----------------
# Create sidebar navigation menu
st.sidebar.title("🏨 Hostel Menu")

# Initialize current page in session state if not exists
if "page" not in st.session_state:
    st.session_state.page = "Dashboard"  # Default to Dashboard page

# Define menu options with labels and corresponding page names
menu = {
    "📊 Dashboard": "Dashboard",
    "➕ Add Student": "Add",
    "📋 View Records": "View",
    "✏️ Edit / Delete": "Edit",
    "⚙️ Reset System": "Reset"
}

# Create buttons for each menu option
for label, page in menu.items():
    # Each button updates the current page in session state
    if st.sidebar.button(label, use_container_width=True):
        st.session_state.page = page

# --- Bottom Credit ---
st.sidebar.markdown("---")  # Horizontal line separator
# Display credits at bottom of sidebar
st.sidebar.markdown(
    """
    <div style='text-align: center; color: grey;'>
        by <b>Abutalha 4279</b><br/>Rowaid 4306 <br/>Ehtesham 4299
    </div>
    <div style='text-align: center; color: grey;'>
        To <b>Sir Muhammad Ijaz</b> 
    </div>
    """, 
    unsafe_allow_html=True  # Allow HTML rendering for formatting
)

# ---------------- DASHBOARD PAGE ----------------
if st.session_state.page == "Dashboard":
    st.subheader("📊 Hostel Overview")  # Page subheader
    
    # Create 4 columns for metrics display
    col1, col2, col3, col4 = st.columns(4)
    
    # Display metrics in each column
    col1.metric("Total Rooms", len(rooms))  # Count of all rooms
    col2.metric("Total Students", len(students))  # Count of all students
    # Count students who have paid fee (fee_paid > 0)
    col3.metric("Fee Paid", sum(1 for s in students if s["fee_paid"] > 0))
    # Sum of all fees collected
    col4.metric("Total Collected", f"{sum(s['fee_paid'] for s in students)} PKR")
    
    st.divider()  # Horizontal line
    
    # Prepare data for rooms table
    data = []
    # Sort rooms numerically (by converting key to int for sorting)
    for r in sorted(rooms.keys(), key=int):
        d = rooms[r]  # Get room details
        data.append({
            "Room": r,  # Room number
            "Type": d["type"],  # Room type
            "Capacity": d["capacity"],  # Maximum capacity
            "Occupied": d["occupied"],  # Current occupancy
            # Display status with emoji: red if full, green if available
            "Status": "🔴 Full" if d["occupied"] >= d["capacity"] else "🟢 Available"
        })
    
    # Display rooms data as a table
    st.dataframe(pd.DataFrame(data), use_container_width=True)

# ---------------- ADD STUDENT PAGE ----------------
elif st.session_state.page == "Add":
    st.subheader("➕ Add Student")  # Page subheader
    
    # Create form for adding new student
    with st.form("add_student", clear_on_submit=True):  # Form clears after submit
        # Input fields for student information
        name = st.text_input("Name")
        sid = st.text_input("Student ID")
        dept = st.text_input("Department")
        
        # Find available rooms (where occupied < capacity)
        available_rooms = sorted(
            [r for r, d in rooms.items() if d["occupied"] < d["capacity"]],
            key=int  # Sort numerically
        )
        
        # Dropdown for selecting available room
        room = st.selectbox("Available Room", available_rooms)
        # Checkbox for fee payment status
        fee = st.checkbox("Fee Paid (16,000 PKR)")
        
        # Submit button
        submit = st.form_submit_button("Add")
        
        # Process form submission
        if submit:
            # Validate required fields
            if not name or not sid:
                st.error("Fill all fields")  # Show error if missing info
            else:
                # Create new student record
                students.append({
                    "name": name,
                    "id": sid,
                    "department": dept,
                    "room": room,
                    "room_type": rooms[room]["type"],  # Get room type from rooms dict
                    "fee_paid": STUDENT_FEE if fee else 0  # Full fee or 0
                })
                
                # Update room occupancy
                rooms[room]["occupied"] += 1
                
                # Save updated data to CSV files
                pd.DataFrame(students).to_csv(STUDENTS_FILE, index=False)
                pd.DataFrame(rooms).T.to_csv(ROOMS_FILE)
                
                # Show success message and celebration animation
                st.success("Student Added!")
                st.balloons()

# ---------------- VIEW RECORDS PAGE ----------------
elif st.session_state.page == "View":
    st.subheader("📋 Student Records")  # Page subheader
    
    # Check if there are any students
    if students:
        # Convert students list to DataFrame
        df = pd.DataFrame(students)
        # Add fee status column with emojis
        df["Fee Status"] = df["fee_paid"].apply(lambda x: "✅ Paid" if x > 0 else "❌ Unpaid")
        # Display DataFrame, hiding the numeric fee_paid column
        st.dataframe(df.drop(columns=["fee_paid"]), use_container_width=True)
    else:
        st.info("No records found")  # Message when no students exist

# ---------------- EDIT / DELETE PAGE ----------------
elif st.session_state.page == "Edit":
    st.subheader("✏️ Edit / Delete Student")  # Page subheader
    
    # Check if students exist
    if not students:
        st.info("No students available")  # Message when no students
    else:
        # Create list of student IDs for dropdown
        ids = [str(s["id"]) for s in students]
        # Dropdown to select student
        selected = st.selectbox("Select Student ID", ids)
        # Find index of selected student
        idx = next(i for i, s in enumerate(students) if str(s["id"]) == selected)
        s = students[idx]  # Get selected student data
        
        # Create form for editing student
        with st.form("edit_form"):
            # Pre-fill form with current student data
            name = st.text_input("Name", s["name"])
            dept = st.text_input("Department", s["department"])
            
            # Room selection dropdown, pre-selecting current room
            new_room = st.selectbox(
                "Room",
                sorted(rooms.keys(), key=int),  # All rooms sorted
                index=sorted(rooms.keys(), key=int).index(str(s["room"]))  # Current room index
            )
            
            # Fee payment checkbox
            fee = st.checkbox("Fee Paid", value=s["fee_paid"] > 0)
            update = st.form_submit_button("Update")  # Update button
            
            # Process form submission
            if update:
                old_room = str(s["room"])  # Get current room as string
                
                # Check if room is being changed
                if new_room != old_room:
                    # Validate new room has capacity
                    if rooms[new_room]["occupied"] >= rooms[new_room]["capacity"]:
                        st.error("Room is full")  # Error if room is full
                        st.stop()  # Stop execution
                    
                    # Update room occupancy counts
                    rooms[old_room]["occupied"] -= 1  # Remove from old room
                    rooms[new_room]["occupied"] += 1  # Add to new room
                    
                    # Update student room info
                    s["room"] = new_room
                    s["room_type"] = rooms[new_room]["type"]
                
                # Update other student information
                s["name"] = name
                s["department"] = dept
                s["fee_paid"] = STUDENT_FEE if fee else 0
                
                # Save updated data
                pd.DataFrame(students).to_csv(STUDENTS_FILE, index=False)
                pd.DataFrame(rooms).T.to_csv(ROOMS_FILE)
                
                # Show success message and refresh page
                st.success("Updated Successfully")
                st.rerun()
        
        st.divider()  # Horizontal line
        
        # Delete student button (outside edit form)
        if st.button("🗑 Delete Student"):
            # Get student's room
            room = str(s["room"])
            # Decrement room occupancy
            rooms[room]["occupied"] -= 1
            # Remove student from list
            students.pop(idx)
            
            # Save updated data
            pd.DataFrame(students).to_csv(STUDENTS_FILE, index=False)
            pd.DataFrame(rooms).T.to_csv(ROOMS_FILE)
            
            # Show warning and refresh page
            st.warning("Student Deleted")
            st.rerun()

# ---------------- RESET SYSTEM PAGE ----------------
elif st.session_state.page == "Reset":
    st.error("⚠ This will delete ALL data")  # Warning message
    
    # Confirmation input for safety
    confirm = st.text_input("Type RESET to confirm")
    
    # Delete button
    if st.button("Delete Everything"):
        if confirm == "RESET":  # Check confirmation text
            # Delete data files if they exist
            if os.path.exists(STUDENTS_FILE): 
                os.remove(STUDENTS_FILE)
            if os.path.exists(ROOMS_FILE): 
                os.remove(ROOMS_FILE)
            # Success message
            st.success("System Reset. Refresh Page.")
        else:
            st.warning("Wrong confirmation")  # Wrong confirmation text