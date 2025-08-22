// frontend/src/components/Uploader.js

import React, { useState, useEffect } from 'react';
import axios from 'axios';
import '../App.css';
import { useAuth } from '../AuthContext'; // Import the useAuth hook

function Uploader() {
  const [selectedFile, setSelectedFile] = useState(null);
  const [uploadStatus, setUploadStatus] = useState('');
  const [events, setEvents] = useState([]);
  const [taskId, setTaskId] = useState(null);
  const { token } = useAuth(); // Get the token from our AuthContext

  useEffect(() => {
    if (taskId) {
      const interval = setInterval(async () => {
        try {
          // This part remains the same
          const response = await axios.get(`http://127.0.0.1:8000/tasks/${taskId}`);
          const status = response.data.status;
          
          if (status === "SUCCESS") {
            clearInterval(interval);
            setTaskId(null);
            setUploadStatus(`Success! Found ${response.data.result.events.length} events.`);
            setEvents(response.data.result.events);
          } else if (status === "FAILURE") {
            clearInterval(interval);
            setTaskId(null);
            setUploadStatus("Task failed. Please try again.");
          } else {
            setUploadStatus("Processing... checking status...");
          }
        } catch (error) {
          clearInterval(interval);
          setTaskId(null);
          setUploadStatus("Error checking task status.");
          console.error("Error polling task status", error);
        }
      }, 2000);

      return () => clearInterval(interval);
    }
  }, [taskId]);

  const handleFileChange = (event) => {
    setSelectedFile(event.target.files[0]);
    setUploadStatus('');
    setEvents([]);
    setTaskId(null);
  };

  const handleUpload = async () => {
    if (!selectedFile) {
      alert("Please select a file first!");
      return;
    }

    setUploadStatus('Uploading file...');
    const formData = new FormData();
    formData.append('file', selectedFile);

    try {
      // --- THIS IS THE KEY CHANGE ---
      // We now send the Authorization header with our token
      const response = await axios.post("http://127.0.0.1:8000/upload", formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
          'Authorization': `Bearer ${token}` // Add the token here
        },
      });
      // -----------------------------

      setUploadStatus(`Upload successful! Task ID: ${response.data.task_id}`);
      setTaskId(response.data.task_id);

    } catch (error) {
      console.error("Error uploading the file!", error);
      if (error.response && error.response.status === 401) {
        setUploadStatus('Error: You are not authorized. Please log in again.');
      } else {
        setUploadStatus('Error: Could not upload file.');
      }
    }
  };

  return (
    <div className="uploader-container">
      <header className="App-header">
        <h1>SoF Event Extractor</h1>
        <p>Select a PDF or Word document to upload.</p>
        
        <div className="upload-controls">
          <input type="file" onChange={handleFileChange} disabled={taskId !== null} />
          <button onClick={handleUpload} disabled={taskId !== null}>
            {taskId ? 'Processing...' : 'Upload and Extract Events'}
          </button>
        </div>

        {uploadStatus && <p className="status-message">{uploadStatus}</p>}
      </header>

      {events.length > 0 && (
        <div className="results-container">
          <h2>Extracted Events</h2>
          <table className="events-table">
            <thead>
              <tr>
                <th>Event Description</th>
                <th>Start Time</th>
                <th>End Time</th>
              </tr>
            </thead>
            <tbody>
              {events.map((event, index) => (
                <tr key={index}>
                  <td>{event.event}</td>
                  <td>{event.start_time}</td>
                  <td>{event.end_time}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

export default Uploader;
