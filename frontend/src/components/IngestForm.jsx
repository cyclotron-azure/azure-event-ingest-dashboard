import React, { useState } from 'react';
import { ingestEvent } from '../api';
import './IngestForm.css';

function IngestForm({ onSuccess }) {
  const [formData, setFormData] = useState({
    source: '',
    event_type: '',
    payload: '{}',
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(false);

  // Handle input changes
  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: value,
    }));
  };

  // Handle form submission
  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setSuccess(false);

    try {
      // Parse and validate JSON payload
      const parsedPayload = JSON.parse(formData.payload);

      // Validate required fields
      if (!formData.source.trim()) {
        throw new Error('Source is required');
      }
      if (!formData.event_type.trim()) {
        throw new Error('Event Type is required');
      }

      // Submit to API
      const result = await ingestEvent({
        source: formData.source,
        event_type: formData.event_type,
        payload: parsedPayload,
      });

      // Show success
      setSuccess(true);
      console.log('Event ingested:', result);

      // Clear form
      setFormData({
        source: '',
        event_type: '',
        payload: '{}',
      });

      // Notify parent to refresh events list
      if (onSuccess) {
        onSuccess();
      }

      // Auto-hide success message after 3 seconds
      setTimeout(() => setSuccess(false), 3000);
    } catch (err) {
      setError(err.message);
      console.error('Error ingesting event:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="ingest-form">
      <div className="form-group">
        <label htmlFor="source">Source *</label>
        <input
          id="source"
          type="text"
          name="source"
          value={formData.source}
          onChange={handleChange}
          placeholder="e.g., mobile_app, web_app, api_client"
          disabled={loading}
          required
        />
      </div>

      <div className="form-group">
        <label htmlFor="event_type">Event Type *</label>
        <input
          id="event_type"
          type="text"
          name="event_type"
          value={formData.event_type}
          onChange={handleChange}
          placeholder="e.g., user_login, page_view, purchase"
          disabled={loading}
          required
        />
      </div>

      <div className="form-group">
        <label htmlFor="payload">Payload (JSON)</label>
        <textarea
          id="payload"
          name="payload"
          value={formData.payload}
          onChange={handleChange}
          placeholder='{"key": "value"}'
          disabled={loading}
          rows="4"
        />
      </div>

      {error && <div className="error-message">{error}</div>}
      {success && (
        <div className="success-message">✓ Event ingested successfully!</div>
      )}

      <button
        type="submit"
        disabled={loading}
        className="submit-button"
      >
        {loading ? 'Submitting...' : 'Submit Event'}
      </button>
    </form>
  );
}

export default IngestForm;
