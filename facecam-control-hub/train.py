import cv2
import numpy as np
import os
import mysql.connector
from PIL import Image
import tkinter as tk
from tkinter import messagebox, filedialog
import threading

class FaceTrainer:
    def __init__(self):
        self.face_cascade = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')
        self.recognizer = cv2.face.LBPHFaceRecognizer_create()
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
            print("Face Trainer: Database connected successfully")
        except mysql.connector.Error as err:
            print(f"Face Trainer: Database connection error: {err}")
            self.db_connection = None

    def create_dataset_directory(self):
        """Create directory structure for face data"""
        if not os.path.exists('dataset'):
            os.makedirs('dataset')
            print("Face Trainer: Dataset directory created")

    def capture_faces(self, student_id, name, num_samples=100):
        """Capture face samples for training"""
        self.create_dataset_directory()

        cap = cv2.VideoCapture(0)
        count = 0

        print(f"Face Trainer: Starting face capture for {name} (ID: {student_id})")

        while count < num_samples:
            ret, frame = cv2.VideoCapture.read(cap)
            if not ret:
                break

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)

            for (x, y, w, h) in faces:
                count += 1

                # Save face image
                face_img = gray[y:y+h, x:x+w]
                face_img = cv2.resize(face_img, (200, 200))

                img_path = f'dataset/User.{student_id}.{count}.jpg'
                cv2.imwrite(img_path, face_img)

                # Draw rectangle and display count
                cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
                cv2.putText(frame, f"Capturing {name} - Sample {count}/{num_samples}",
                           (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

            cv2.imshow('Face Capture', frame)

            # Break on 'q' key or when samples are collected
            if cv2.waitKey(1) & 0xFF == ord('q') or count >= num_samples:
                break

        cap.release()
        cv2.destroyAllWindows()

        print(f"Face Trainer: Captured {count} face samples for {name}")
        return count

    def get_images_and_labels(self, path):
        """Get images and labels for training"""
        image_paths = [os.path.join(path, f) for f in os.listdir(path) if f.endswith('.jpg')]
        faces = []
        ids = []

        for image_path in image_paths:
            # Get ID from filename (User.ID.Sample.jpg)
            filename = os.path.split(image_path)[-1]
            id_str = filename.split('.')[1]
            id = int(id_str)

            # Convert image to grayscale
            pil_image = Image.open(image_path).convert('L')
            image_np = np.array(pil_image, 'uint8')

            faces.append(image_np)
            ids.append(id)

        return faces, ids

    def train_model(self):
        """Train the face recognition model"""
        try:
            print("Face Trainer: Starting model training...")

            if not os.path.exists('dataset'):
                messagebox.showerror("Error", "Dataset directory not found! Please capture face samples first.")
                return False

            faces, ids = self.get_images_and_labels('dataset')

            if len(faces) == 0:
                messagebox.showerror("Error", "No face samples found! Please capture face samples first.")
                return False

            print(f"Face Trainer: Training on {len(faces)} face samples from {len(set(ids))} unique IDs")

            # Train the recognizer
            self.recognizer.train(faces, np.array(ids))

            # Save the trained model
            self.recognizer.save('classifier.xml')
            print("Face Trainer: Model trained and saved successfully!")

            messagebox.showinfo("Success", f"Model trained successfully!\n\nTrained on {len(faces)} samples from {len(set(ids))} students.")
            return True

        except Exception as e:
            error_msg = f"Training failed: {str(e)}"
            print(f"Face Trainer: {error_msg}")
            messagebox.showerror("Training Error", error_msg)
            return False

    def add_student_gui(self):
        """GUI for adding new students"""
        def submit_student():
            student_id = id_entry.get().strip()
            name = name_entry.get().strip()
            roll_no = roll_entry.get().strip()
            class_name = class_entry.get().strip()

            if not student_id or not name:
                messagebox.showerror("Error", "Student ID and Name are required!")
                return

            try:
                student_id = int(student_id)
            except ValueError:
                messagebox.showerror("Error", "Student ID must be a number!")
                return

            # Add to database
            if self.db_connection:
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

                    messagebox.showinfo("Success", f"Student {name} added successfully!")
                    add_window.destroy()

                except mysql.connector.Error as err:
                    messagebox.showerror("Database Error", f"Failed to add student: {err}")
            else:
                messagebox.showerror("Error", "Database connection not available!")

        add_window = tk.Toplevel()
        add_window.title("Add New Student")
        add_window.geometry("400x300")

        tk.Label(add_window, text="Add New Student", font=("Arial", 16, "bold")).pack(pady=10)

        # Student ID
        tk.Label(add_window, text="Student ID:").pack()
        id_entry = tk.Entry(add_window, width=30)
        id_entry.pack(pady=5)

        # Name
        tk.Label(add_window, text="Name:").pack()
        name_entry = tk.Entry(add_window, width=30)
        name_entry.pack(pady=5)

        # Roll Number
        tk.Label(add_window, text="Roll Number:").pack()
        roll_entry = tk.Entry(add_window, width=30)
        roll_entry.pack(pady=5)

        # Class
        tk.Label(add_window, text="Class:").pack()
        class_entry = tk.Entry(add_window, width=30)
        class_entry.pack(pady=5)

        # Submit button
        tk.Button(add_window, text="Add Student", command=submit_student,
                 bg="green", fg="white", font=("Arial", 12)).pack(pady=20)

    def capture_faces_gui(self):
        """GUI for capturing face samples"""
        def start_capture():
            student_id = id_entry.get().strip()
            name = name_entry.get().strip()

            if not student_id or not name:
                messagebox.showerror("Error", "Student ID and Name are required!")
                return

            try:
                student_id = int(student_id)
            except ValueError:
                messagebox.showerror("Error", "Student ID must be a number!")
                return

            # Start capture in separate thread
            capture_thread = threading.Thread(
                target=self.capture_faces,
                args=(student_id, name, 100)
            )
            capture_thread.daemon = True
            capture_thread.start()

            messagebox.showinfo("Info", f"Starting face capture for {name}.\nPress 'q' to stop capturing.")

        capture_window = tk.Toplevel()
        capture_window.title("Capture Face Samples")
        capture_window.geometry("400x250")

        tk.Label(capture_window, text="Capture Face Samples", font=("Arial", 16, "bold")).pack(pady=10)

        # Student ID
        tk.Label(capture_window, text="Student ID:").pack()
        id_entry = tk.Entry(capture_window, width=30)
        id_entry.pack(pady=5)

        # Name
        tk.Label(capture_window, text="Name:").pack()
        name_entry = tk.Entry(capture_window, width=30)
        name_entry.pack(pady=5)

        # Start button
        tk.Button(capture_window, text="Start Capture", command=start_capture,
                 bg="blue", fg="white", font=("Arial", 12)).pack(pady=20)

    def create_training_gui(self):
        """Create the main training GUI"""
        root = tk.Tk()
        root.title("Face Recognition Training System")
        root.geometry("500x400")

        # Title
        title_label = tk.Label(root, text="Face Recognition Training",
                              font=("Arial", 18, "bold"))
        title_label.pack(pady=20)

        # Buttons
        button_frame = tk.Frame(root)
        button_frame.pack(pady=20)

        # Add Student button
        add_student_btn = tk.Button(button_frame, text="Add Student",
                                   command=self.add_student_gui,
                                   bg="#4CAF50", fg="white", font=("Arial", 12),
                                   width=20, height=2)
        add_student_btn.pack(pady=10)

        # Capture Faces button
        capture_btn = tk.Button(button_frame, text="Capture Face Samples",
                               command=self.capture_faces_gui,
                               bg="#2196F3", fg="white", font=("Arial", 12),
                               width=20, height=2)
        capture_btn.pack(pady=10)

        # Train Model button
        train_btn = tk.Button(button_frame, text="Train Recognition Model",
                             command=self.train_model,
                             bg="#FF9800", fg="white", font=("Arial", 12),
                             width=20, height=2)
        train_btn.pack(pady=10)

        # Status label
        status_label = tk.Label(root, text="Ready to train face recognition model",
                               font=("Arial", 10))
        status_label.pack(pady=20)

        root.mainloop()

def train_model():
    """Function to be called from main application"""
    trainer = FaceTrainer()
    return trainer.train_model()

if __name__ == "__main__":
    trainer = FaceTrainer()
    trainer.create_training_gui()