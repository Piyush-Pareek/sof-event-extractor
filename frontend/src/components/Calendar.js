// frontend/src/components/Calendar.js
import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { useAuth } from '../AuthContext';
import { Calendar, momentLocalizer } from 'react-big-calendar';
import moment from 'moment';
import 'react-big-calendar/lib/css/react-big-calendar.css'; // Import calendar styles

const localizer = momentLocalizer(moment);

function EventCalendar() {
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const { token, isAuthenticated } = useAuth();

  useEffect(() => {
    const fetchEvents = async () => {
      if (!isAuthenticated || !token) {
        setLoading(false);
        return;
      }
      try {
        const response = await axios.get('http://127.0.0.1:8000/events/', {
          headers: { Authorization: `Bearer ${token}` },
        });

        // Format the events for react-big-calendar
        const formattedEvents = response.data.map(event => ({
          title: event.description,
          start: new Date(event.start_time),
          end: event.end_time ? new Date(event.end_time) : new Date(event.start_time),
          allDay: false, // Assuming events have specific times, not all day
        }));
        
        setEvents(formattedEvents);
      } catch (err) {
        setError('Failed to fetch events for calendar.');
        console.error('Calendar error:', err);
      } finally {
        setLoading(false);
      }
    };
    fetchEvents();
  }, [isAuthenticated, token]); // Re-fetch when auth state or token changes

  if (loading) {
    return <div className="loading">Loading calendar...</div>;
  }

  if (error) {
    return <div className="error">{error}</div>;
  }

  return (
    <div className="calendar-container">
      <h2>Event Calendar</h2>
      <Calendar
        localizer={localizer}
        events={events}
        startAccessor="start"
        endAccessor="end"
        style={{ height: 500 }} // Set a fixed height for the calendar
      />
    </div>
  );
}

export default EventCalendar;