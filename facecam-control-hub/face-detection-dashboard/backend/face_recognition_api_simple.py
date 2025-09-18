# Face Recognition API Simple Implementation
# Copyright (c) 2025 AI Employee Monitoring System Team
# Licensed under MIT License - Free to use, modify, and distribute

import cv2
import numpy as np
import os
import json
from datetime import datetime, timedelta
import random

class FaceRecognitionAPI:
    def __init__(self):
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

        # Initialize face recognizer with fallback for different OpenCV versions
        try:
            self.recognizer = cv2.face.LBPHFaceRecognizer_create()
        except AttributeError:
            # Fallback for newer OpenCV versions
            try:
                self.recognizer = cv2.face_LBPHFaceRecognizer.create()
            except AttributeError:
                print("Warning: Face recognition not available, using mock mode")
                self.recognizer = None

        # Load or create training data
        self.load_training_data()

        # Initialize attendance tracking
        self.daily_checkins = {}
        self.load_attendance_data()

        # Sample student data
        self.students = [
            {"id": "STU001", "name": "John Doe", "class": "CS101", "face_id": 1},
            {"id": "STU002", "name": "Jane Smith", "class": "CS101", "face_id": 2},
            {"id": "STU003", "name": "Bob Johnson", "class": "CS102", "face_id": 3},
            {"id": "STU004", "name": "Alice Brown", "class": "CS102", "face_id": 4},
            {"id": "STU005", "name": "Charlie Wilson", "class": "CS103", "face_id": 5},
        ]

    def load_training_data(self):
        """Load or create face recognition training data"""
        try:
            if os.path.exists('trainer.yml'):
                self.recognizer.read('trainer.yml')
                print("Training data loaded successfully")
            else:
                print("No training data found, using mock recognition")
        except Exception as e:
            print(f"Error loading training data: {e}")

    def load_attendance_data(self):
        """Load attendance records from file"""
        try:
            if os.path.exists('attendance.json'):
                with open('attendance.json', 'r') as f:
                    self.daily_checkins = json.load(f)
            else:
                self.daily_checkins = {}
        except Exception as e:
            print(f"Error loading attendance data: {e}")
            self.daily_checkins = {}

    def save_attendance_data(self):
        """Save attendance records to file"""
        try:
            with open('attendance.json', 'w') as f:
                json.dump(self.daily_checkins, f, indent=2)
        except Exception as e:
            print(f"Error saving attendance data: {e}")

    def recognize_face(self, frame):
        """Recognize faces in the given frame"""
        try:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)

            results = []
            for (x, y, w, h) in faces:
                # Draw rectangle around face
                cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)

                # Try to recognize the face
                face_roi = gray[y:y+h, x:x+w]
                face_roi = cv2.resize(face_roi, (100, 100))

                try:
                    # Use mock recognition for demo
                    confidence = random.uniform(50, 95)
                    recognized = confidence > 70

                    if recognized:
                        # Mock student recognition
                        student = random.choice(self.students)
                        results.append({
                            'recognized': True,
                            'student_id': student['id'],
                            'name': student['name'],
                            'confidence': confidence,
                            'location': (x, y, w, h)
                        })
                    else:
                        results.append({
                            'recognized': False,
                            'confidence': confidence,
                            'location': (x, y, w, h)
                        })

                except Exception as e:
                    results.append({
                        'recognized': False,
                        'error': str(e),
                        'location': (x, y, w, h)
                    })

            return frame, results

        except Exception as e:
            print(f"Error in face recognition: {e}")
            return frame, []

    def auto_mark_attendance(self, result):
        """Automatically mark attendance for recognized student"""
        try:
            student_id = result.get('student_id')
            if not student_id:
                return {'error': 'No student ID provided'}

            current_time = datetime.now()
            today = current_time.strftime('%Y-%m-%d')
            time_str = current_time.strftime('%H:%M:%S')

            if student_id not in self.daily_checkins:
                # First check-in of the day
                self.daily_checkins[student_id] = {
                    'date': today,
                    'check_in': time_str,
                    'check_out': None,
                    'status': 'checked_in',
                    'total_hours': 0
                }
                self.save_attendance_data()
                return {
                    'success': True,
                    'action': 'check_in',
                    'student_id': student_id,
                    'time': time_str
                }
            else:
                # Check if already checked out
                if self.daily_checkins[student_id]['check_out'] is None:
                    # Check out
                    check_in_time = datetime.strptime(self.daily_checkins[student_id]['check_in'], '%H:%M:%S')
                    hours_worked = (current_time - check_in_time).total_seconds() / 3600

                    self.daily_checkins[student_id]['check_out'] = time_str
                    self.daily_checkins[student_id]['status'] = 'checked_out'
                    self.daily_checkins[student_id]['total_hours'] = round(hours_worked, 2)
                    self.save_attendance_data()

                    return {
                        'success': True,
                        'action': 'check_out',
                        'student_id': student_id,
                        'time': time_str,
                        'hours_worked': round(hours_worked, 2)
                    }
                else:
                    # Already checked out, ignore
                    return {
                        'success': False,
                        'message': 'Already checked out for today',
                        'student_id': student_id
                    }

        except Exception as e:
            return {'error': str(e)}

    def get_students(self):
        """Get all students"""
        return self.students

    def get_attendance_records(self):
        """Get all attendance records"""
        records = []
        for student_id, data in self.daily_checkins.items():
            student = next((s for s in self.students if s['id'] == student_id), None)
            if student:
                records.append({
                    'student_id': student_id,
                    'name': student['name'],
                    'class': student['class'],
                    **data
                })
        return records

    def get_today_attendance(self):
        """Get today's attendance records"""
        today = datetime.now().strftime('%Y-%m-%d')
        today_records = []

        for student_id, data in self.daily_checkins.items():
            if data.get('date') == today:
                student = next((s for s in self.students if s['id'] == student_id), None)
                if student:
                    today_records.append({
                        'student_id': student_id,
                        'name': student['name'],
                        'class': student['class'],
                        **data
                    })

        return today_records

    def get_attendance_summary(self):
        """Get attendance summary for today"""
        today_records = self.get_today_attendance()
        total_students = len(self.students)
        present_count = len([r for r in today_records if r.get('status') in ['checked_in', 'checked_out']])
        absent_count = total_students - present_count

        return {
            'total_students': total_students,
            'present_today': present_count,
            'absent_today': absent_count,
            'attendance_rate': round((present_count / total_students) * 100, 2) if total_students > 0 else 0
        }