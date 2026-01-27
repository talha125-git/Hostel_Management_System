# Import Streamlit library for creating web apps
import streamlit as st

# Import pandas for data handling (CSV files, tables)
import pandas as pd

# Import os module to check file existence and delete files
import os


# ---------------- FILE NAMES ----------------
# File where student records will be stored
STUDENTS_FILE = "students.csv"

# File where room data will be stored
ROOMS_FILE = "rooms.csv"


# ---------------- CONSTANTS ----------------
# Fixed hostel fee per student
STUDENT_FEE = 16000  # PKR


# ---------------- ROOM TYPE LOGIC ----------------
# This function decides room type & capacity based on room number
def assign_room_type(room_num: int) -> int:
    # Rooms 1–10 → 1 person rooms
    if 1 <= room_num <= 10:
        return 1

    # Rooms 11–25 → 2 person rooms
    elif 11 <= room_num <= 25:
        return 2

    # Rooms 26–30 → 3 person rooms
    elif 26 <= room_num <= 30:
        return 3

    # Rooms 31–50 → 4 person rooms
    elif 31 <= room_num <= 50:
        return 4

    # Default room type (safety fallback)
    return 1


# ---------------- LOAD DATA ----------------
# This function loads room and student data from CSV files
def load_data():

    # ---------- LOAD ROOMS ----------
    # Check if rooms.csv already exists
    if os.path.exists(ROOMS_FILE):

        # Read CSV file into DataFrame
        rooms_df = pd.read_csv(ROOMS_FILE, index_col=0)

        # Convert room numbers to string format
        rooms_df.index = rooms_df.index.map(lambda x: str(int(x)))

        # Convert DataFrame into dictionary
        rooms = rooms_df.to_dict(orient="index")

    else:
        # If rooms.csv does not exist, create default rooms
        rooms = {
            str(i): {
                "capacity": assign_room_type(i),  # Max students
                "occupied": 0,                    # Current students
                "type": assign_room_type(i)       # Room type
            } for i in range(1, 51)
        }

        # Save newly created rooms to CSV
        pd.DataFrame(rooms).T.to_csv(ROOMS_FILE)

    # ---------- LOAD STUDENTS ----------
    # Check if students.csv exists
    if os.path.exists(STUDENTS_FILE):
        try:
            # Read students data into list of dictionaries
            students = pd.read_csv(STUDENTS_FILE).to_dict(orient="records")
        except:
            # If file is broken, start empty
            students = []
    else:
        # If file does not exist, start empty
        students = []

    # Return both rooms and students data
    return rooms, students


# ---------------- FIX ROOM OCCUPANCY ----------------
# This function recalculates how many students are in each room
def fix_room_occupancy(rooms, students):

    # Reset occupied count for all rooms
    for r in rooms:
        rooms[r]["occupied"] = 0

    # Count students per room
    for s in students:
        room = str(s["room"])
        if room in rooms:
            rooms[room]["occupied"] += 1

    # Save updated room data to CSV
    pd.DataFrame(rooms).T.to_csv(ROOMS_FILE)


# ---------------- INIT ----------------
# Load room and student data
rooms, students = load_data()

# Fix occupancy in case CSV data was inconsistent
fix_room_occupancy(rooms, students)


# ---------------- PAGE CONFIG ----------------
# Set Streamlit page title and layout
st.set_page_config("Hostel Management System", layout="wide")

# Main page title
st.title("🏠 Hostel Management System")


# ---------------- SIDEBAR ----------------
# Sidebar title
st.sidebar.title("🏨 Hostel Menu")

# Store current page in session state
if "page" not in st.session_state:
    st.session_state.page = "Dashboard"

# Sidebar menu buttons
menu = {
    "📊 Dashboard": "Dashboard",
    "➕ Add Student": "Add",
    "📋 View Records": "View",
    "✏️ Edit / Delete": "Edit",
    "⚙️ Reset System": "Reset"
}

# Handle menu navigation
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

    # Create four columns
    col1, col2, col3, col4 = st.columns(4)

    # Show metrics
    col1.metric("Total Rooms", len(rooms))
    col2.metric("Total Students", len(students))
    col3.metric("Fee Paid", sum(1 for s in students if s["fee_paid"] > 0))
    col4.metric("Total Collected", f"{sum(s['fee_paid'] for s in students)} PKR")

    st.divider()

    # Prepare room status data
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

    # Display room table
    st.dataframe(pd.DataFrame(data), use_container_width=True)


# ---------------- ADD STUDENT ----------------
elif st.session_state.page == "Add":

    st.subheader("➕ Add Student")

    # Student form
    with st.form("add_student", clear_on_submit=True):

        name = st.text_input("Name")
        sid = st.text_input("Student ID")
        dept = st.text_input("Department")

        # Show only available rooms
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
                # Add student record
                students.append({
                    "name": name,
                    "id": sid,
                    "department": dept,
                    "room": room,
                    "room_type": rooms[room]["type"],
                    "fee_paid": STUDENT_FEE if fee else 0
                })

                # Update room occupancy
                rooms[room]["occupied"] += 1

                # Save data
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
        
        # Display records
        st.dataframe(df.drop(columns=["fee_paid"]), use_container_width=True)
        
        # Create a formatted version for downloads
        df_display = df.copy()
        df_display = df_display.drop(columns=["fee_paid"])
        
        # Download section with design
        st.markdown("---")
        st.markdown("### 📥 Download Records")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Download as HTML
            from io import BytesIO
            
            # Create HTML content
            html_content = f"""
            <!DOCTYPE html>
            <html lang="en">
            <head>
                <meta charset="UTF-8">
                <meta name="viewport" content="width=device-width, initial-scale=1.0">
                <title>Hostel Management System - Student Records</title>
                <style>
                    * {{
                        margin: 0;
                        padding: 0;
                        box-sizing: border-box;
                    }}
                    body {{
                        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                        line-height: 1.6;
                        color: #333;
                        background-color: #f8f9fa;
                        padding: 20px;
                    }}
                    .container {{
                        max-width: 1200px;
                        margin: 0 auto;
                        background: white;
                        padding: 30px;
                        border-radius: 15px;
                        box-shadow: 0 5px 15px rgba(0,0,0,0.1);
                    }}
                    .header {{
                        text-align: center;
                        margin-bottom: 30px;
                        padding-bottom: 20px;
                        border-bottom: 3px solid #3498db;
                    }}
                    .header h1 {{
                        color: #2c3e50;
                        font-size: 32px;
                        margin-bottom: 10px;
                    }}
                    .header h2 {{
                        color: #3498db;
                        font-size: 24px;
                        font-weight: normal;
                        margin-bottom: 15px;
                    }}
                    .header .date {{
                        color: #7f8c8d;
                        font-size: 14px;
                    }}
                    .stats {{
                        display: flex;
                        justify-content: space-around;
                        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                        color: white;
                        padding: 20px;
                        border-radius: 10px;
                        margin-bottom: 30px;
                    }}
                    .stat-item {{
                        text-align: center;
                    }}
                    .stat-value {{
                        font-size: 28px;
                        font-weight: bold;
                        margin-bottom: 5px;
                    }}
                    .stat-label {{
                        font-size: 14px;
                        opacity: 0.9;
                    }}
                    table {{
                        width: 100%;
                        border-collapse: collapse;
                        margin: 30px 0;
                        border-radius: 10px;
                        overflow: hidden;
                        box-shadow: 0 0 20px rgba(0,0,0,0.1);
                    }}
                    th {{
                        background-color: #3498db;
                        color: white;
                        padding: 15px;
                        text-align: left;
                        font-weight: 600;
                        text-transform: uppercase;
                        letter-spacing: 0.5px;
                    }}
                    td {{
                        padding: 12px 15px;
                        border-bottom: 1px solid #ddd;
                    }}
                    tr:nth-child(even) {{
                        background-color: #f8f9fa;
                    }}
                    tr:hover {{
                        background-color: #e8f4fc;
                    }}
                    .paid {{
                        color: #27ae60;
                        font-weight: bold;
                        background-color: #d5f4e6;
                        padding: 5px 10px;
                        border-radius: 20px;
                        display: inline-block;
                    }}
                    .unpaid {{
                        color: #e74c3c;
                        font-weight: bold;
                        background-color: #fadbd8;
                        padding: 5px 10px;
                        border-radius: 20px;
                        display: inline-block;
                    }}
                    .footer {{
                        text-align: center;
                        margin-top: 50px;
                        padding-top: 20px;
                        border-top: 2px solid #eee;
                        color: #7f8c8d;
                    }}
                    .credits {{
                        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
                        color: white;
                        padding: 15px;
                        border-radius: 10px;
                        margin-top: 20px;
                    }}
                    .credits h3 {{
                        margin-bottom: 10px;
                        font-size: 18px;
                    }}
                    .developer {{
                        display: inline-block;
                        margin: 0 15px;
                        font-weight: bold;
                    }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>🏨 Hostel Management System</h1>
                        <h2>Student Records Report</h2>
                        <div class="date">Generated on: {pd.Timestamp.now().strftime('%B %d, %Y at %I:%M %p')}</div>
                    </div>
                    
                    <div class="stats">
                        <div class="stat-item">
                            <div class="stat-value">{len(students)}</div>
                            <div class="stat-label">Total Students</div>
                        </div>
                        <div class="stat-item">
                            <div class="stat-value">{sum(1 for s in students if s['fee_paid'] > 0)}</div>
                            <div class="stat-label">Fee Paid</div>
                        </div>
                        <div class="stat-item">
                            <div class="stat-value">{sum(s['fee_paid'] for s in students):,} PKR</div>
                            <div class="stat-label">Total Revenue</div>
                        </div>
                    </div>
                    
                    <table>
                        <thead>
                            <tr>
                                <th>Sr. No</th>
                                <th>Student Name</th>
                                <th>Student ID</th>
                                <th>Department</th>
                                <th>Room No</th>
                                <th>Room Type</th>
                                <th>Fee Status</th>
                            </tr>
                        </thead>
                        <tbody>
            """
            
            # Add table rows
            for i, (_, row) in enumerate(df.iterrows(), 1):
                fee_status = "Paid" if row['fee_paid'] > 0 else "Unpaid"
                fee_class = "paid" if row['fee_paid'] > 0 else "unpaid"
                html_content += f"""
                            <tr>
                                <td>{i}</td>
                                <td>{row['name']}</td>
                                <td>{row['id']}</td>
                                <td>{row['department']}</td>
                                <td>{row['room']}</td>
                                <td>Type {row['room_type']}</td>
                                <td><span class="{fee_class}">{fee_status}</span></td>
                            </tr>
                """
            
            # Add footer with credits
            html_content += f"""
                        </tbody>
                    </table>
                    
                    <div class="credits">
                        <h3>🏆 Project Team</h3>
                        <div>
                            <span class="developer">👨‍💻 Abutalha 4279</span>
                            <span class="developer">👨‍💻 Rowaid 4306</span>
                            <span class="developer">👨‍💻 Ehtesham 4299</span>
                        </div>
                    </div>
                    
                    <div class="footer">
                        <p>This report is generated by Hostel Management System v1.0</p>
                        <p>Submitted to: <strong>Sir Muhammad Ijaz</strong></p>
                        <p>© {pd.Timestamp.now().year} Hostel Management System. All rights reserved.</p>
                    </div>
                </div>
            </body>
            </html>
            """
            
            # Create HTML download button
            html_bytes = html_content.encode('utf-8')
            
            st.download_button(
                label="🌐 Download as HTML",
                data=html_bytes,
                file_name="hostel_records.html",
                mime="text/html",
                use_container_width=True,
               
            )
        
        with col2:
            # Download as PDF using reportlab
            try:
                from reportlab.lib.pagesizes import letter
                from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
                from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
                from reportlab.lib import colors
                from reportlab.lib.units import inch
                from io import BytesIO
                
                # Create a BytesIO buffer for the PDF
                buffer = BytesIO()
                
                # Create PDF document
                doc = SimpleDocTemplate(buffer, pagesize=letter)
                elements = []
                
                # Get styles
                styles = getSampleStyleSheet()
                
                # Title
                title_style = ParagraphStyle(
                    'CustomTitle',
                    parent=styles['Heading1'],
                    fontSize=24,
                    spaceAfter=30,
                    alignment=1,  # Center alignment
                    textColor=colors.HexColor('#2c3e50')
                )
                title = Paragraph("🏨 Hostel Management System", title_style)
                elements.append(title)
                
                # Subtitle
                subtitle_style = ParagraphStyle(
                    'CustomSubtitle',
                    parent=styles['Heading2'],
                    fontSize=18,
                    spaceAfter=20,
                    alignment=1,
                    textColor=colors.HexColor('#3498db')
                )
                subtitle = Paragraph("Student Records Report", subtitle_style)
                elements.append(subtitle)
                
                # Date
                date_style = ParagraphStyle(
                    'DateStyle',
                    parent=styles['Normal'],
                    fontSize=10,
                    spaceAfter=30,
                    alignment=1,
                    textColor=colors.grey
                )
                date = Paragraph(f"Generated on: {pd.Timestamp.now().strftime('%B %d, %Y at %I:%M %p')}", date_style)
                elements.append(date)
                
                # Statistics
                stats_data = [
                    ["Total Students", "Fee Paid Students", "Total Revenue"],
                    [str(len(students)), str(sum(1 for s in students if s['fee_paid'] > 0)), f"{sum(s['fee_paid'] for s in students):,} PKR"]
                ]
                
                stats_table = Table(stats_data, colWidths=[2*inch, 2*inch, 2.5*inch])
                stats_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 12),
                    ('TOPPADDING', (0, 0), (-1, -1), 15),  # Increased top padding
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 15),  # Increased bottom padding
                    ('LEFTPADDING', (0, 0), (-1, -1), 10),  # Added left padding
                    ('RIGHTPADDING', (0, 0), (-1, -1), 10),  # Added right padding
                    ('BACKGROUND', (0, 1), (-1, 1), colors.HexColor('#f8f9fa')),
                    ('FONTNAME', (0, 1), (-1, 1), 'Helvetica'),
                    ('FONTSIZE', (0, 1), (-1, 1), 14),
                    ('GRID', (0, 0), (-1, -1), 1, colors.grey),
                    ('BOX', (0, 0), (-1, -1), 2, colors.black),
                ]))
                elements.append(stats_table)
                elements.append(Spacer(1, 20))
                
                # Student Records Table
                # Prepare table data
                table_data = [["Sr.", "Name", "ID", "Department", "Room", "Type", "Fee Status"]]
                
                for i, student in enumerate(students, 1):
                    fee_status = "Paid" if student['fee_paid'] > 0 else "Unpaid"  # Removed emojis
                    table_data.append([
                        str(i),
                        student['name'],
                        str(student['id']),
                        student['department'],
                        str(student['room']),
                        f"Type {student['room_type']}",
                        fee_status
                    ])
                
                # Create table
                student_table = Table(table_data, colWidths=[0.4*inch, 1.5*inch, 1*inch, 1.5*inch, 0.6*inch, 0.8*inch, 1*inch])
                student_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c3e50')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                    ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                    ('FONTSIZE', (0, 1), (-1, -1), 9),
                    ('GRID', (0, 0), (-1, -1), 1, colors.grey),
                    ('BOX', (0, 0), (-1, -1), 2, colors.black),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
                ]))
                elements.append(student_table)
                elements.append(Spacer(1, 30))
                
                # Credits section
                credits_style = ParagraphStyle(
                    'CreditsStyle',
                    parent=styles['Normal'],
                    fontSize=10,
                    spaceBefore=20,
                    alignment=1,
                    textColor=colors.grey
                )
                
                credits = Paragraph(
                    f"""
                    <b>Developed by:</b> Abutalha 4279 | Rowaid 4306 | Ehtesham 4299<br/>
                    <b>Submitted to:</b> Sir Muhammad Ijaz<br/>
                    <b>Date:</b> {pd.Timestamp.now().strftime('%Y-%m-%d')}<br/>
                    © {pd.Timestamp.now().year} Hostel Management System
                    """,
                    credits_style
                )
                elements.append(credits)
                
                # Build PDF
                doc.build(elements)
                
                # Get PDF bytes
                pdf_bytes = buffer.getvalue()
                buffer.close()
                
                # Create download button for PDF - this will download immediately when clicked
                st.download_button(
                    label="📄 Download as PDF",
                    data=pdf_bytes,
                    file_name="hostel_records.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                   
                )
                
            except ImportError:
                st.warning("⚠️ PDF generation requires 'reportlab' library. Install with: pip install reportlab")
                st.info("HTML download is still available.")
        # # Stats summary
        # st.markdown("---")
        # st.markdown("### 📊 Quick Statistics")
        
        # col1, col2, col3 = st.columns(3)
        # with col1:
        #     st.metric("Total Students", len(students))
        # with col2:
        #     paid_count = sum(1 for s in students if s["fee_paid"] > 0)
        #     st.metric("Fee Paid", f"{paid_count} / {len(students)}")
        # with col3:
        #     st.metric("Total Revenue", f"{sum(s['fee_paid'] for s in students):,} PKR")
        
         # Credits at bottom
        st.markdown("---")
        st.markdown("""
        <div style='text-align: center; padding: 20px; background-color: #f8f9fa; border-radius: 10px;'>
            <div style='font-size: 14px; color: #6c757d;'>
                <strong>Hostel Management System v1.0</strong><br>
                Developed by: 
                <span style='color: #3498db;'>Abutalha 4279</span> | 
                <span style='color: #2ecc71;'>Rowaid 4306</span> | 
                <span style='color: #9b59b6;'>Ehtesham 4299</span><br>
                <span style='font-size: 12px;'>Submitted to: <strong>Sir Muhammad Ijaz</strong></span>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
    else:
        st.info("No records found")
        
        # Still show credits even when no records
        st.markdown("---")
        st.markdown("""
        <div style='text-align: center; padding: 20px; background-color: #f8f9fa; border-radius: 10px;'>
            <div style='font-size: 14px; color: #6c757d;'>
                <strong>Hostel Management System v2.0</strong><br>
                Developed by: 
                <span style='color: #3498db;'>Abutalha 4279</span> | 
                <span style='color: #2ecc71;'>Rowaid 4306</span> | 
                <span style='color: #9b59b6;'>Ehtesham 4299</span><br>
                <span style='font-size: 12px;'>Submitted to: <strong>Sir Muhammad Ijaz</strong></span>
            </div>
        </div>
        """, unsafe_allow_html=True)

# ---------------- EDIT / DELETE ----------------
elif st.session_state.page == "Edit":

    st.subheader("✏️ Edit / Delete Student")

    if not students:
        st.info("No students available")
    else:
        ids = [str(s["id"]) for s in students]
        selected = st.selectbox("Select Student ID", ids)

        # Find selected student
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

                # Handle room change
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

        # Delete student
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
            if os.path.exists(STUDENTS_FILE):
                os.remove(STUDENTS_FILE)
            if os.path.exists(ROOMS_FILE):
                os.remove(ROOMS_FILE)

            st.success("System Reset. Refresh Page.")
        else:
            st.warning("Wrong confirmation")
