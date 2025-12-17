import React, { useState, useEffect } from 'react';
import './App.css';
import IngestForm from './components/IngestForm';
import EventsTable from './components/EventsTable';
import { fetchEvents as fetchEventsApi } from './api';

function App() {
  const [events, setEvents] = useState([]);
  const [page, setPage] = useState(1);
  const [pageSize] = useState(10);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Fetch events whenever page changes
  useEffect(() => {
    loadEvents(page);
  }, [page]);

  // Fetch events from the API
  const loadEvents = async (pageNum) => {
    setLoading(true);
    setError(null);
    try {
      const data = await fetchEventsApi(pageNum, pageSize);
      setEvents(data.items || []);
      setTotal(data.total || 0);
    } catch (err) {
      setError(err.message);
      console.error('Error fetching events:', err);
    } finally {
      setLoading(false);
    }
  };

  // Handle successful form submission
  const handleFormSubmit = () => {
    setPage(1); // Reset to first page
    loadEvents(1);
  };

  return (
    <div className="app-container">
      <header className="app-header">
        <h1>Event Ingestion Dashboard</h1>
        <p>Submit events and view them in real-time</p>
      </header>

      <main className="app-main">
        <section className="form-section">
          <h2>Ingest Event</h2>
          <IngestForm onSuccess={handleFormSubmit} />
        </section>

        <section className="table-section">
          <h2>Events</h2>
          {error && (
            <div className="error-message">
              ⚠️ Error: {error}
            </div>
          )}
          {loading && (
            <div className="loading-message">
              Loading events...
            </div>
          )}
          <EventsTable
            events={events}
            page={page}
            pageSize={pageSize}
            total={total}
            onPageChange={setPage}
            loading={loading}
          />
        </section>
      </main>
    </div>
  );
}

export default App;
