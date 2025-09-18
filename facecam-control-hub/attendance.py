import mysql.connector
from datetime import datetime, date
import os

class AttendanceManager:
    def __init__(self):
        self.db_connection = None
        self.connect_database()

    def connect_database(self):
        try:
            self.db_connection = mysql.connector.connect(
                host="localhost",
                user="root",
                password="",
                database="face_recognition_db"
            )
            print("Attendance Manager: Database connected successfully")
        except mysql.connector.Error as err:
            print(f"Attendance Manager: Database connection error: {err}")
            self.db_connection = None

    def create_tables(self):
        if not self.db_connection:
            return

        cursor = self.db_connection.cursor()

        # Create students table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                id INT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                roll_no VARCHAR(20) UNIQUE,
                class VARCHAR(50),
                face_data LONGBLOB,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Create attendance table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS attendance (
                id INT AUTO_INCREMENT PRIMARY KEY,
                student_id INT,
                name VARCHAR(100),
                roll_no VARCHAR(20),
                class VARCHAR(50),
                date DATE NOT NULL,
                check_in_time TIME,
                check_out_time TIME,
                status VARCHAR(20) DEFAULT 'Present',
                total_hours DECIMAL(4,2) DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES students(id)
            )
        ''')

        # Create attendance_summary table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS attendance_summary (
                id INT AUTO_INCREMENT PRIMARY KEY,
                student_id INT,
                name VARCHAR(100),
                month VARCHAR(7),
                total_days INT DEFAULT 0,
                present_days INT DEFAULT 0,
                absent_days INT DEFAULT 0,
                attendance_percentage DECIMAL(5,2) DEFAULT 0,
                FOREIGN KEY (student_id) REFERENCES students(id)
            )
        ''')

        self.db_connection.commit()
        cursor.close()
        print("Attendance Manager: Tables created successfully")

    def add_student(self, student_id, name, roll_no, class_name):
        if not self.db_connection:
            return False

        try:
            cursor = self.db_connection.cursor()
            cursor.execute('''
                INSERT INTO students (id, name, roll_no, class)
                VALUES (%s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                name = VALUES(name), roll_no = VALUES(roll_no), class = VALUES(class)
            ''', (student_id, name, roll_no, class_name))

            self.db_connection.commit()
            cursor.close()
            print(f"Attendance Manager: Student {name} added/updated successfully")
            return True
        except mysql.connector.Error as err:
            print(f"Attendance Manager: Error adding student: {err}")
            return False

    def mark_attendance(self, student_id, name="", roll_no="", class_name=""):
        if not self.db_connection:
            return False

        current_date = datetime.now().date()
        current_time = datetime.now().time()

        try:
            cursor = self.db_connection.cursor()

            # Get student info if not provided
            if not name or not roll_no:
                cursor.execute("SELECT name, roll_no, class FROM students WHERE id = %s", (student_id,))
                result = cursor.fetchone()
                if result:
                    name, roll_no, class_name = result

            # Check if attendance already marked for today
            cursor.execute("""
                SELECT id, check_in_time, check_out_time FROM attendance
                WHERE student_id = %s AND date = %s
            """, (student_id, current_date))

            existing_record = cursor.fetchone()

            if existing_record:
                record_id, check_in, check_out = existing_record

                if check_out is None:
                    # Update check-out time
                    hours_worked = self.calculate_hours(check_in, current_time)
                    cursor.execute("""
                        UPDATE attendance
                        SET check_out_time = %s, total_hours = %s
                        WHERE id = %s
                    """, (current_time, hours_worked, record_id))

                    print(f"Attendance Manager: Check-out marked for {name} at {current_time}")
                else:
                    print(f"Attendance Manager: Attendance already complete for {name} today")
            else:
                # Mark new attendance
                cursor.execute("""
                    INSERT INTO attendance (student_id, name, roll_no, class, date, check_in_time, status)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, (student_id, name, roll_no, class_name, current_date, current_time, "Present"))

                print(f"Attendance Manager: Check-in marked for {name} at {current_time}")

            self.db_connection.commit()
            cursor.close()
            return True

        except mysql.connector.Error as err:
            print(f"Attendance Manager: Error marking attendance: {err}")
            return False

    def calculate_hours(self, check_in, check_out):
        if not check_in or not check_out:
            return 0

        # Convert times to minutes
        check_in_minutes = check_in.hour * 60 + check_in.minute
        check_out_minutes = check_out.hour * 60 + check_out.minute

        total_minutes = check_out_minutes - check_in_minutes
        hours = total_minutes / 60

        return round(hours, 2)

    def get_daily_attendance(self, target_date=None):
        if not self.db_connection:
            return []

        if target_date is None:
            target_date = datetime.now().date()

        try:
            cursor = self.db_connection.cursor(dictionary=True)
            cursor.execute("""
                SELECT * FROM attendance
                WHERE date = %s
                ORDER BY check_in_time
            """, (target_date,))

            records = cursor.fetchall()
            cursor.close()
            return records

        except mysql.connector.Error as err:
            print(f"Attendance Manager: Error getting daily attendance: {err}")
            return []

    def get_student_attendance(self, student_id, month=None):
        if not self.db_connection:
            return []

        try:
            cursor = self.db_connection.cursor(dictionary=True)

            if month:
                cursor.execute("""
                    SELECT * FROM attendance
                    WHERE student_id = %s AND DATE_FORMAT(date, '%Y-%m') = %s
                    ORDER BY date
                """, (student_id, month))
            else:
                cursor.execute("""
                    SELECT * FROM attendance
                    WHERE student_id = %s
                    ORDER BY date DESC
                """, (student_id,))

            records = cursor.fetchall()
            cursor.close()
            return records

        except mysql.connector.Error as err:
            print(f"Attendance Manager: Error getting student attendance: {err}")
            return []

    def generate_monthly_report(self, month=None):
        if not self.db_connection:
            return []

        if month is None:
            month = datetime.now().strftime('%Y-%m')

        try:
            cursor = self.db_connection.cursor(dictionary=True)

            # Get all students
            cursor.execute("SELECT id, name, roll_no, class FROM students")
            students = cursor.fetchall()

            report = []

            for student in students:
                # Get attendance for the month
                cursor.execute("""
                    SELECT COUNT(*) as total_days,
                           SUM(CASE WHEN status = 'Present' THEN 1 ELSE 0 END) as present_days
                    FROM attendance
                    WHERE student_id = %s AND DATE_FORMAT(date, '%Y-%m') = %s
                """, (student['id'], month))

                attendance_stats = cursor.fetchone()

                total_days = attendance_stats['total_days'] or 0
                present_days = attendance_stats['present_days'] or 0
                absent_days = total_days - present_days
                percentage = (present_days / total_days * 100) if total_days > 0 else 0

                report.append({
                    'student_id': student['id'],
                    'name': student['name'],
                    'roll_no': student['roll_no'],
                    'class': student['class'],
                    'total_days': total_days,
                    'present_days': present_days,
                    'absent_days': absent_days,
                    'attendance_percentage': round(percentage, 2)
                })

            cursor.close()
            return report

        except mysql.connector.Error as err:
            print(f"Attendance Manager: Error generating monthly report: {err}")
            return []

    def export_attendance_csv(self, filename, month=None):
        import csv

        if month is None:
            month = datetime.now().strftime('%Y-%m')

        report = self.generate_monthly_report(month)

        try:
            with open(filename, 'w', newline='') as csvfile:
                fieldnames = ['student_id', 'name', 'roll_no', 'class',
                            'total_days', 'present_days', 'absent_days', 'attendance_percentage']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

                writer.writeheader()
                for record in report:
                    writer.writerow(record)

            print(f"Attendance Manager: Report exported to {filename}")
            return True

        except Exception as e:
            print(f"Attendance Manager: Error exporting CSV: {e}")
            return False

    def get_attendance_statistics(self):
        if not self.db_connection:
            return {}

        try:
            cursor = self.db_connection.cursor(dictionary=True)

            # Today's statistics
            today = datetime.now().date()
            cursor.execute("""
                SELECT
                    COUNT(DISTINCT student_id) as total_students_today,
                    COUNT(CASE WHEN check_in_time IS NOT NULL THEN 1 END) as checked_in_today,
                    COUNT(CASE WHEN check_out_time IS NOT NULL THEN 1 END) as checked_out_today
                FROM attendance
                WHERE date = %s
            """, (today,))

            today_stats = cursor.fetchone()

            # Overall statistics
            cursor.execute("""
                SELECT
                    COUNT(DISTINCT student_id) as total_students,
                    COUNT(*) as total_records,
                    AVG(total_hours) as avg_hours_per_day
                FROM attendance
            """)

            overall_stats = cursor.fetchone()

            cursor.close()

            return {
                'today': today_stats,
                'overall': overall_stats
            }

        except mysql.connector.Error as err:
            print(f"Attendance Manager: Error getting statistics: {err}")
            return {}

# Test the attendance manager
if __name__ == "__main__":
    attendance_mgr = AttendanceManager()
    attendance_mgr.create_tables()

    # Add sample students
    attendance_mgr.add_student(1, "John Doe", "CS001", "Computer Science")
    attendance_mgr.add_student(2, "Jane Smith", "CS002", "Computer Science")

    # Test attendance marking
    attendance_mgr.mark_attendance(1, "John Doe", "CS001", "Computer Science")

    # Get daily attendance
    daily_records = attendance_mgr.get_daily_attendance()
    print("Daily Attendance Records:")
    for record in daily_records:
        print(record)

    # Generate monthly report
    monthly_report = attendance_mgr.generate_monthly_report()
    print("\nMonthly Report:")
    for record in monthly_report:
        print(record)