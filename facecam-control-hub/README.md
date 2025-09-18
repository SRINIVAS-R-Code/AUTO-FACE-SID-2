# Face Recognition Attendance System

A comprehensive face recognition-based attendance management system built with Python, OpenCV, and MySQL.

## Features

- ✅ **Real-time Face Detection** using OpenCV and Haar cascades
- ✅ **Face Recognition** with LBPH (Local Binary Patterns Histograms) algorithm
- ✅ **Automatic Attendance Marking** with check-in/check-out tracking
- ✅ **MySQL Database Integration** for student and attendance data
- ✅ **Tkinter GUI** for easy operation
- ✅ **Model Training** system for new students
- ✅ **Attendance Reports** and analytics
- ✅ **Multi-threading** for smooth performance

## Installation

### Prerequisites
- Python 3.8+
- MySQL Server
- Webcam/Camera

### Dependencies
```bash
pip install opencv-python
pip install numpy
pip install pillow
pip install mysql-connector-python
```

Or install from requirements.txt:
```bash
pip install -r requirements.txt
```

### Database Setup
1. Install MySQL Server
2. Create database: `face_recognition_db`
3. The system will automatically create required tables

## Usage

### 1. Run the Main Application
```bash
python face_recognization.py
```

### 2. Training New Students
```bash
python train.py
```

### 3. View Attendance Records
```bash
python attendance.py
```

## Project Structure

```
facecam-control-hub/
├── face_recognization.py      # Main application with GUI
├── attendance.py              # Attendance management system
├── train.py                   # Model training interface
├── models/                    # ML models and cascades
│   ├── haarcascade_frontalface_default.xml
│   └── classifier.xml
├── dataset/                   # Face training data
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## How It Works

1. **Face Detection**: Uses Haar cascades to detect faces in real-time
2. **Face Recognition**: Compares detected faces with trained model
3. **Attendance Marking**: Automatically marks attendance when face is recognized
4. **Database Storage**: Stores all attendance records in MySQL database
5. **Reporting**: Generates attendance reports and statistics

## Training Process

1. **Add Student**: Add student details to database
2. **Capture Faces**: Capture 100+ face samples for each student
3. **Train Model**: Train the recognition model with captured data
4. **Test Recognition**: Test the system with live recognition

## Database Schema

### Students Table
```sql
CREATE TABLE students (
    id INT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    roll_no VARCHAR(20) UNIQUE,
    class VARCHAR(50),
    face_data LONGBLOB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Attendance Table
```sql
CREATE TABLE attendance (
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
);
```

## Configuration

### Database Configuration
Edit the database connection settings in the respective files:
```python
self.db_connection = mysql.connector.connect(
    host="localhost",
    user="root",
    password="your_password",
    database="face_recognition_db"
)
```

### Camera Configuration
The system uses default camera (index 0). To use different camera:
```python
cap = cv2.VideoCapture(1)  # For second camera
```

## Troubleshooting

### Common Issues

1. **Camera not working**
   - Check camera permissions
   - Try different camera index
   - Ensure camera is not used by other applications

2. **Database connection failed**
   - Verify MySQL server is running
   - Check database credentials
   - Ensure database exists

3. **Face recognition not accurate**
   - Capture more face samples (200+ recommended)
   - Ensure good lighting conditions
   - Train model with diverse angles

4. **OpenCV errors**
   - Install opencv-contrib-python
   - Check Haar cascade file exists
   - Verify numpy version compatibility

## API Endpoints (Flask Backend)

If using the Flask backend:
- `GET /api/users` - Get all users
- `GET /api/attendance` - Get attendance records
- `POST /api/face-recognition/recognize` - Recognize faces
- `GET /api/statistics` - Get system statistics

## Contributing

1. Fork the repository
2. Create feature branch
3. Commit changes
4. Push to branch
5. Create Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions:
- Check the troubleshooting section
- Review the code comments
- Test with sample data first

## Future Enhancements

- [ ] Web-based interface
- [ ] Mobile app integration
- [ ] Advanced analytics dashboard
- [ ] Multi-camera support
- [ ] Cloud storage integration
- [ ] Real-time notifications
- [ ] Advanced reporting features