"""
Database models for events table.

Provides functions to insert and retrieve events.
"""

import json
import logging
from datetime import datetime
from db import execute_query

logger = logging.getLogger(__name__)


def insert_event(conn, source, event_type, payload):
    """
    Insert a new event into the events table.
    
    Args:
        conn: Database connection
        source: Event source (string)
        event_type: Event type (string)
        payload: Event payload (dict)
    
    Returns:
        Dict with inserted event data including id and created_at
    """
    try:
        # Convert payload to JSON string
        payload_json = json.dumps(payload) if payload else '{}'

        query = """
            INSERT INTO events (source, event_type, payload)
            VALUES (%s, %s, %s)
            RETURNING id, source, event_type, payload, created_at
        """

        result = execute_query(
            conn,
            query,
            (source, event_type, payload_json),
            fetch='one'
        )

        if result:
            event_id, src, evt_type, evt_payload, created_at = result
            return {
                'id': event_id,
                'source': src,
                'event_type': evt_type,
                'payload': json.loads(evt_payload) if evt_payload else {},
                'created_at': created_at.isoformat() if created_at else None,
            }
        else:
            logger.warning('Insert returned no result')
            return None

    except Exception as e:
        logger.error(f'Error inserting event: {str(e)}')
        raise


def get_events(conn, page=1, size=10):
    """
    Get paginated events from the events table.
    
    Args:
        conn: Database connection
        page: Page number (1-indexed)
        size: Number of items per page
    
    Returns:
        List of event dicts
    """
    try:
        offset = (page - 1) * size

        query = """
            SELECT id, source, event_type, payload, created_at
            FROM events
            ORDER BY created_at DESC
            LIMIT %s OFFSET %s
        """

        results = execute_query(
            conn,
            query,
            (size, offset),
            fetch=True
        )

        events = []
        for row in results:
            event_id, source, event_type, payload, created_at = row
            events.append({
                'id': event_id,
                'source': source,
                'event_type': event_type,
                'payload': json.loads(payload) if payload else {},
                'created_at': created_at.isoformat() if created_at else None,
            })

        return events

    except Exception as e:
        logger.error(f'Error retrieving events: {str(e)}')
        raise


def get_events_count(conn):
    """
    Get total count of events in the events table.
    
    Args:
        conn: Database connection
    
    Returns:
        Total number of events
    """
    try:
        query = "SELECT COUNT(*) FROM events"
        result = execute_query(conn, query, fetch='one')
        return result[0] if result else 0

    except Exception as e:
        logger.error(f'Error counting events: {str(e)}')
        raise
