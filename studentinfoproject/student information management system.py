import cx_Oracle

def get_connection():
    dsn = cx_Oracle.makedsn("localhost", 1521, service_name="XEPDB1")  # replace with your real service
    return cx_Oracle.connect(user="system", password="manager", dsn=dsn)

# Main menu loop
while True:
    print("\n--- ICURD Menu ---")
    print("1. Insert")
    print("2. Create Table")
    print("3. Update")
    print("4. Read (Select)")
    print("5. Delete")
    print("6. Exit")

    try:
        choice = int(input("Enter your choice: "))
    except ValueError:
        print("Invalid input! Enter a number between 1-6.")
        continue

    # INSERT
    if choice == 1:
        try:
            conn = get_connection()
            cur = conn.cursor()
            student_id = int(input("Enter ID: "))
            name = input("Enter Name: ")
            course = input("Enter Course: ")

            # Check if ID already exists with a different name
            cur.execute("SELECT student_name FROM st_info WHERE student_id=:1", (student_id,))
            row = cur.fetchone()
            if row and row[0].lower() != name.lower():
                print(f"ID {student_id} is already assigned to {row[0]}, cannot use different name!")
            else:
                # Check if Name already exists with a different ID
                cur.execute("SELECT student_id FROM st_info WHERE LOWER(student_name)=:1", (name.lower(),))
                row = cur.fetchone()
                if row and row[0] != student_id:
                    print(f"Name {name} already exists with ID {row[0]}, cannot use different ID!")
                else:
                    # Check duplicate course for same student
                    cur.execute("SELECT COUNT(*) FROM st_info WHERE student_id=:1 AND student_course=:2",
                                (student_id, course))
                    count = cur.fetchone()[0]

                    if count == 0:
                        cur.execute(
                            "INSERT INTO st_info (student_id, student_name, student_course) VALUES (:1, :2, :3)",
                            (student_id, name, course)
                        )
                        conn.commit()
                        print("Record Inserted Successfully!")
                    else:
                        print("Duplicate course for this student! Not inserted.")

        except cx_Oracle.DatabaseError as e:
            print("Database Error:", e)
        finally:
            if 'cur' in locals(): cur.close()
            if 'conn' in locals(): conn.close()

    # CREATE TABLE
    elif choice == 2:
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE st_info (
                    student_id NUMBER(10),
                    student_name VARCHAR2(50),
                    student_course VARCHAR2(50),
                    CONSTRAINT stu_pk PRIMARY KEY (student_id, student_course),
                    CONSTRAINT stu_name_unique UNIQUE (student_name)
                )
            """)
            print("Table 'st_info' Created Successfully!")
        except cx_Oracle.DatabaseError as e:
            print("Error:", e)
        finally:
            if 'cur' in locals(): cur.close()
            if 'conn' in locals(): conn.close()

    # UPDATE
    elif choice == 3:
        try:
            conn = get_connection()
            cur = conn.cursor()
            student_id = int(input("Enter ID to update: "))
            old_course = input("Enter old course: ")
            new_course = input("Enter new course: ")

            cur.execute(
                "UPDATE st_info SET student_course=:1 WHERE student_id=:2 AND student_course=:3",
                (new_course, student_id, old_course)
            )
            conn.commit()

            if cur.rowcount > 0:
                print("Record Updated Successfully!")
            else:
                print("No matching record found to update.")

        except cx_Oracle.DatabaseError as e:
            print("Database Error:", e)
        finally:
            if 'cur' in locals(): cur.close()
            if 'conn' in locals(): conn.close()

    # READ
    elif choice == 4:
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("SELECT * FROM st_info ORDER BY student_id")
            rows = cur.fetchall()

            print("\nID    NAME               COURSE")
            print("--------------------------------------")
            for r in rows:
                print(f"{r[0]:<5} {r[1]:<18} {r[2]}")

        except cx_Oracle.DatabaseError as e:
            print("Database Error:", e)
        finally:
            if 'cur' in locals(): cur.close()
            if 'conn' in locals(): conn.close()

    # DELETE
    elif choice == 5:
        try:
            conn = get_connection()
            cur = conn.cursor()
            student_id = int(input("Enter ID to delete: "))
            course = input("Enter course to delete: ")

            cur.execute(
                "DELETE FROM st_info WHERE student_id=:1 AND student_course=:2",
                (student_id, course)
            )
            conn.commit()

            if cur.rowcount > 0:
                print("Record Deleted Successfully!")
            else:
                print("No matching record found to delete.")

        except cx_Oracle.DatabaseError as e:
            print("Database Error:", e)
        finally:
            if 'cur' in locals(): cur.close()
            if 'conn' in locals(): conn.close()

    # EXIT
    elif choice == 6:
        print("Exiting program...")
        break

    else:
        print("Invalid choice! Please enter a number between 1-6.")


