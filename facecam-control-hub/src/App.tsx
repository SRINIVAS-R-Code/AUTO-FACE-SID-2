import React, { useState, useEffect } from 'react'
import './App.css'

// Type definitions
interface User {
  id: number
  name: string
  role: string
  department: string
  status: string
}

interface AttendanceRecord {
  user_id: number
  name: string
  date: string
  check_in: string
  check_out: string
  status: string
  work_hours: string
}

function App() {
  const [currentView, setCurrentView] = useState('dashboard')
  const [attendanceData, setAttendanceData] = useState<AttendanceRecord[]>([])
  const [users, setUsers] = useState<User[]>([])
  const [isCameraActive, setIsCameraActive] = useState(false)
  const [currentTime, setCurrentTime] = useState(new Date())

  // Update current time every second
  useEffect(() => {
    const timer = setInterval(() => {
      setCurrentTime(new Date())
    }, 1000)
    return () => clearInterval(timer)
  }, [])

  // Fetch attendance data
  useEffect(() => {
    fetchAttendanceData()
    fetchUsers()
  }, [])

  const fetchAttendanceData = async () => {
    try {
      const response = await fetch('http://localhost:5000/api/attendance')
      const data = await response.json()
      setAttendanceData(data)
    } catch (error) {
      console.error('Error fetching attendance:', error)
    }
  }

  const fetchUsers = async () => {
    try {
      const response = await fetch('http://localhost:5000/api/users')
      const data = await response.json()
      setUsers(data)
    } catch (error) {
      console.error('Error fetching users:', error)
    }
  }

  const startFaceRecognition = async () => {
    try {
      const response = await fetch('http://localhost:5000/api/face-recognition/start', {
        method: 'POST'
      })
      const result = await response.json()
      if (result.success) {
        setIsCameraActive(true)
        alert('Face recognition started successfully!')
      }
    } catch (error) {
      console.error('Error starting face recognition:', error)
    }
  }

  const stopFaceRecognition = async () => {
    try {
      const response = await fetch('http://localhost:5000/api/face-recognition/stop', {
        method: 'POST'
      })
      const result = await response.json()
      if (result.success) {
        setIsCameraActive(false)
        alert('Face recognition stopped!')
      }
    } catch (error) {
      console.error('Error stopping face recognition:', error)
    }
  }

  const renderDashboard = () => (
    <div className="dashboard">
      <div className="dashboard-header">
        <h1>Face Recognition Attendance System</h1>
        <div className="current-time">
          {currentTime.toLocaleString()}
        </div>
      </div>

      <div className="stats-grid">
        <div className="stat-card">
          <h3>Total Users</h3>
          <div className="stat-number">{users.length}</div>
        </div>
        <div className="stat-card">
          <h3>Today's Attendance</h3>
          <div className="stat-number">{attendanceData.length}</div>
        </div>
        <div className="stat-card">
          <h3>Present Today</h3>
          <div className="stat-number">
            {attendanceData.filter(a => a.status === 'Present').length}
          </div>
        </div>
        <div className="stat-card">
          <h3>Camera Status</h3>
          <div className={`stat-status ${isCameraActive ? 'active' : 'inactive'}`}>
            {isCameraActive ? 'Active' : 'Inactive'}
          </div>
        </div>
      </div>

      <div className="control-panel">
        <h2>Face Recognition Controls</h2>
        <div className="control-buttons">
          <button
            className={`control-btn ${isCameraActive ? 'stop' : 'start'}`}
            onClick={isCameraActive ? stopFaceRecognition : startFaceRecognition}
          >
            {isCameraActive ? 'Stop Recognition' : 'Start Recognition'}
          </button>
          <button className="control-btn refresh" onClick={fetchAttendanceData}>
            Refresh Data
          </button>
        </div>
      </div>

      <div className="recent-attendance">
        <h2>Recent Attendance</h2>
        <div className="attendance-table">
          <table>
            <thead>
              <tr>
                <th>Name</th>
                <th>Check-in Time</th>
                <th>Status</th>
                <th>Work Hours</th>
              </tr>
            </thead>
            <tbody>
              {attendanceData.slice(0, 5).map((record, index) => (
                <tr key={index}>
                  <td>{record.name}</td>
                  <td>{record.check_in}</td>
                  <td className={`status-${record.status.toLowerCase()}`}>
                    {record.status}
                  </td>
                  <td>{record.work_hours}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )

  const renderUsers = () => (
    <div className="users-view">
      <h1>User Management</h1>
      <div className="users-grid">
        {users.map(user => (
          <div key={user.id} className="user-card">
            <h3>{user.name}</h3>
            <p><strong>Role:</strong> {user.role}</p>
            <p><strong>Department:</strong> {user.department}</p>
            <p><strong>Status:</strong>
              <span className={`status-${user.status.toLowerCase()}`}>
                {user.status}
              </span>
            </p>
          </div>
        ))}
      </div>
    </div>
  )

  return (
    <div className="app">
      <nav className="navbar">
        <div className="nav-brand">
          <h2>Face Recognition System</h2>
        </div>
        <div className="nav-links">
          <button
            className={currentView === 'dashboard' ? 'active' : ''}
            onClick={() => setCurrentView('dashboard')}
          >
            Dashboard
          </button>
          <button
            className={currentView === 'users' ? 'active' : ''}
            onClick={() => setCurrentView('users')}
          >
            Users
          </button>
          <button
            className={currentView === 'attendance' ? 'active' : ''}
            onClick={() => setCurrentView('attendance')}
          >
            Attendance
          </button>
        </div>
      </nav>

      <main className="main-content">
        {currentView === 'dashboard' && renderDashboard()}
        {currentView === 'users' && renderUsers()}
        {currentView === 'attendance' && (
          <div className="attendance-view">
            <h1>Attendance Records</h1>
            <div className="attendance-table">
              <table>
                <thead>
                  <tr>
                    <th>Name</th>
                    <th>Date</th>
                    <th>Check-in</th>
                    <th>Check-out</th>
                    <th>Status</th>
                    <th>Work Hours</th>
                  </tr>
                </thead>
                <tbody>
                  {attendanceData.map((record, index) => (
                    <tr key={index}>
                      <td>{record.name}</td>
                      <td>{record.date}</td>
                      <td>{record.check_in}</td>
                      <td>{record.check_out}</td>
                      <td className={`status-${record.status.toLowerCase()}`}>
                        {record.status}
                      </td>
                      <td>{record.work_hours}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </main>
    </div>
  )
}

export default App