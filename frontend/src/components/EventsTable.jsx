import React from 'react';
import './EventsTable.css';

function EventsTable({ events, page, pageSize, total, onPageChange, loading }) {
  const totalPages = Math.ceil(total / pageSize) || 1;
  const hasNextPage = page < totalPages;
  const hasPrevPage = page > 1;

  const handlePrevPage = () => {
    if (hasPrevPage) {
      onPageChange(page - 1);
    }
  };

  const handleNextPage = () => {
    if (hasNextPage) {
      onPageChange(page + 1);
    }
  };

  // Format timestamp to readable string
  const formatDate = (timestamp) => {
    if (!timestamp) return '—';
    const date = new Date(timestamp);
    return date.toLocaleString();
  };

  if (loading && events.length === 0) {
    return <div className="loading-placeholder">Loading events...</div>;
  }

  return (
    <div className="events-table-container">
      {events.length === 0 ? (
        <div className="empty-state">
          <p>No events yet. Submit one using the form on the left!</p>
        </div>
      ) : (
        <>
          <table className="events-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Source</th>
                <th>Event Type</th>
                <th>Created At</th>
              </tr>
            </thead>
            <tbody>
              {events.map((event) => (
                <tr key={event.id}>
                  <td>{event.id}</td>
                  <td>{event.source}</td>
                  <td>{event.event_type}</td>
                  <td>{formatDate(event.created_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>

          <div className="pagination-container">
            <div className="pagination-info">
              Showing {(page - 1) * pageSize + 1} to{' '}
              {Math.min(page * pageSize, total)} of {total} events
            </div>
            <div className="pagination-controls">
              <button
                onClick={handlePrevPage}
                disabled={!hasPrevPage}
                className="pagination-button"
              >
                ← Previous
              </button>
              <span className="page-indicator">
                Page {page} of {totalPages}
              </span>
              <button
                onClick={handleNextPage}
                disabled={!hasNextPage}
                className="pagination-button"
              >
                Next →
              </button>
            </div>
          </div>
        </>
      )}
    </div>
  );
}

export default EventsTable;
