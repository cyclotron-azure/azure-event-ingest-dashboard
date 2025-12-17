// API helper functions for communicating with the Flask backend

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:5000';

/**
 * Ingest a new event into the system
 * @param {object} eventData - { source, event_type, payload }
 * @returns {Promise<object>} - { id, created_at, ... }
 */
export const ingestEvent = async (eventData) => {
  const response = await fetch(`${API_URL}/ingest`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(eventData),
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.error || `Ingest failed: ${response.status}`);
  }

  return response.json();
};

/**
 * Fetch paginated list of events
 * @param {number} page - Page number (1-indexed)
 * @param {number} size - Number of items per page
 * @returns {Promise<object>} - { items, page, size, total }
 */
export const fetchEvents = async (page = 1, size = 10) => {
  const response = await fetch(
    `${API_URL}/events?page=${page}&size=${size}`,
    {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
      },
    }
  );

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.error || `Fetch failed: ${response.status}`);
  }

  return response.json();
};
