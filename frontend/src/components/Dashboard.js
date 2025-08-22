// frontend/src/components/Dashboard.js
import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { useAuth } from '../AuthContext';
import { Link } from 'react-router-dom'; // Import Link

function Dashboard() {
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const { token, isAuthenticated } = useAuth();

  useEffect(() => {
    const fetchDocuments = async () => {
      if (!isAuthenticated || !token) {
        setLoading(false);
        return;
      }
      try {
        const response = await axios.get('http://127.0.0.1:8000/documents/', {
          headers: { Authorization: `Bearer ${token}` },
        });
        setDocuments(response.data);
      } catch (err) {
        setError('Failed to fetch documents.');
        console.error('Dashboard error:', err);
      } finally {
        setLoading(false);
      }
    };
    fetchDocuments();
  }, [isAuthenticated, token]);

  const handleExport = () => {
    if (documents.length === 0) {
      alert("No data to export.");
      return;
    }

    const headers = ["Filename", "Upload Date", "Event Description", "Start Time", "End Time"];
    let csv = headers.join(',') + '\n';

    documents.forEach(doc => {
      doc.events.forEach(event => {
        const row = [
          `"${doc.filename}"`,
          `"${new Date(doc.upload_time).toLocaleString()}"`,
          `"${event.description}"`,
          `"${event.start_time}"`,
          `"${event.end_time}"`
        ];
        csv += row.join(',') + '\n';
      });
    });

    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement("a");
    if (link.download !== undefined) {
      const url = URL.createObjectURL(blob);
      link.setAttribute("href", url);
      link.setAttribute("download", "sof_events_export.csv");
      link.style.visibility = 'hidden';
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    }
  };

  if (loading) {
    return <div className="loading">Loading dashboard...</div>;
  }

  if (error) {
    return <div className="error">{error}</div>;
  }

  return (
    <div className="dashboard-container">
      <h2>Your Document History</h2>
      {documents.length === 0 ? (
        <p>You have not uploaded any documents yet.</p>
      ) : (
        <>
          <button onClick={handleExport} className="export-button">
            Export to CSV
          </button>
          <table className="documents-table">
            <thead>
              <tr>
                <th>Filename</th>
                <th>Upload Date</th>
                <th>Extracted Events</th>
                <th>Actions</th> {/* New column for the edit button */}
              </tr>
            </thead>
            <tbody>
              {documents.map((doc) => (
                <tr key={doc.id}>
                  <td>{doc.filename}</td>
                  <td>{new Date(doc.upload_time).toLocaleString()}</td>
                  <td>
                    <ul>
                      {doc.events.map((event, index) => (
                        <li key={index}>
                          <strong>{event.description}</strong> at {event.start_time}
                        </li>
                      ))}
                    </ul>
                  </td>
                  <td>
                    {/* Link to the edit page */}
                    <Link to={`/documents/${doc.id}/edit`}>Edit</Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </>
      )}
    </div>
  );
}

export default Dashboard;