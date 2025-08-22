// frontend/src/components/EditDocument.js
import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import axios from 'axios';
import { useAuth } from '../AuthContext';

function EditDocument() {
  const { documentId } = useParams(); // Get documentId from the URL
  const navigate = useNavigate();
  const { token, isAuthenticated } = useAuth();
  const [document, setDocument] = useState(null);
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [saving, setSaving] = useState(false); // State to manage saving status

  useEffect(() => {
    const fetchDocument = async () => {
      if (!isAuthenticated || !token) {
        setLoading(false);
        return;
      }
      try {
        const response = await axios.get(`http://127.0.0.1:8000/documents/${documentId}`, {
          headers: { Authorization: `Bearer ${token}` },
        });
        setDocument(response.data);
        setEvents(response.data.events); // Set events to be editable
      } catch (err) {
        setError('Failed to fetch document details.');
        console.error('EditDocument error:', err);
      } finally {
        setLoading(false);
      }
    };
    fetchDocument();
  }, [documentId, isAuthenticated, token]); // Re-fetch if documentId or auth state changes

  // Handler for input changes in the table
  const handleEventChange = (index, field, value) => {
    const updatedEvents = [...events];
    updatedEvents[index][field] = value;
    setEvents(updatedEvents);
  };

  // Handler for saving changes to the backend
  const handleSave = async () => {
    setSaving(true); // Indicate that saving is in progress
    try {
      // Loop through each event and send a PUT request to update it
      for (const event of events) {
        await axios.put(`http://127.0.0.1:8000/events/${event.id}`, event, {
          headers: { Authorization: `Bearer ${token}` },
        });
      }
      alert('Changes saved successfully!');
      navigate('/dashboard'); // Navigate back to dashboard after saving
    } catch (err) {
      alert('Failed to save changes. Please try again.');
      console.error('Save error:', err);
    } finally {
      setSaving(false); // Reset saving status
    }
  };

  // Handler for canceling changes and navigating back
  const handleCancel = () => {
    navigate('/dashboard');
  };

  if (loading) {
    return <div className="loading">Loading document...</div>;
  }

  if (error) {
    return <div className="error">{error}</div>;
  }

  // Render the editable table
  return (
    <div className="edit-container">
      <h2>Editing: {document.filename}</h2>
      <table className="edit-table">
        <thead>
          <tr>
            <th>Description</th>
            <th>Start Time</th>
            <th>End Time</th>
          </tr>
        </thead>
        <tbody>
          {events.map((event, index) => (
            <tr key={event.id}> {/* Use event.id as key for unique rows */}
              <td>
                <input
                  type="text"
                  value={event.description}
                  onChange={(e) => handleEventChange(index, 'description', e.target.value)}
                />
              </td>
              <td>
                <input
                  type="text"
                  value={event.start_time}
                  onChange={(e) => handleEventChange(index, 'start_time', e.target.value)}
                />
              </td>
              <td>
                <input
                  type="text"
                  value={event.end_time}
                  onChange={(e) => handleEventChange(index, 'end_time', e.target.value)}
                />
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <div className="edit-buttons">
        <button className="save-button" onClick={handleSave} disabled={saving}>
          {saving ? 'Saving...' : 'Save'}
        </button>
        <button className="cancel-button" onClick={handleCancel} disabled={saving}>Cancel</button>
      </div>
    </div>
  );
}

export default EditDocument;