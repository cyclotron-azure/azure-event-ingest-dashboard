"""
Flask API for event ingestion and retrieval.

This API provides:
- POST /ingest: Insert a new event
- GET /events: Retrieve paginated events
- CORS enabled for React frontend
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from flasgger import Swagger
from db import get_connection, close_connection
import models
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Swagger/OpenAPI configuration
swagger_template = {
    "swagger": "2.0",
    "info": {
        "title": "Event Ingest API",
        "version": "1.0.0",
        "description": "API for ingesting and retrieving events",
    },
    "basePath": "/",
    "schemes": ["http"],
}

# Serve Swagger UI at /docs
swagger = Swagger(
    app,
    template=swagger_template,
    config={
        "headers": [],
        "specs": [
            {
                "endpoint": "apispec_1",
                "route": "/apispec_1.json",
                "rule_filter": lambda rule: True,
                "model_filter": lambda tag: True,
            }
        ],
        "static_url_path": "/flasgger_static",
        "swagger_ui": True,
        "specs_route": "/docs",
    },
)


@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint
    ---
    tags:
      - Health
    responses:
      200:
        description: Service is healthy
        schema:
          type: object
          properties:
            status:
              type: string
              example: ok
    """
    return jsonify({"status": "ok"}), 200


@app.route("/ingest", methods=["POST"])
def ingest_event():
    """Ingest a new event
    ---
    tags:
      - Events
    consumes:
      - application/json
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - source
            - event_type
          properties:
            source:
              type: string
              description: Event source identifier
              example: web
            event_type:
              type: string
              description: Type of event
              example: click
            payload:
              type: object
              description: Arbitrary JSON payload for the event
    responses:
      201:
        description: Event successfully created
        schema:
          type: object
          properties:
            id:
              type: integer
            source:
              type: string
            event_type:
              type: string
            payload:
              type: object
            created_at:
              type: string
              format: date-time
      400:
        description: Bad request - missing or invalid fields
        schema:
          type: object
          properties:
            error:
              type: string
      500:
        description: Server error
        schema:
          type: object
          properties:
            error:
              type: string
    """
    try:
        data = request.get_json()

        # Validate required fields
        if not data or "source" not in data or "event_type" not in data:
            return jsonify(
                {"error": "Missing required fields: source, event_type"}
            ), 400

        source = data.get("source", "").strip()
        event_type = data.get("event_type", "").strip()
        payload = data.get("payload", {})

        if not source or not event_type:
            return jsonify({"error": "source and event_type cannot be empty"}), 400

        # Get database connection
        conn = get_connection()
        if not conn:
            logger.error("Failed to get database connection")
            return jsonify({"error": "Database connection failed"}), 500

        try:
            # Insert the event
            result = models.insert_event(conn, source, event_type, payload)

            if result:
                logger.info(f"Event ingested: {result}")
                return jsonify(result), 201
            else:
                return jsonify({"error": "Failed to insert event"}), 500
        finally:
            close_connection(conn)

    except Exception as e:
        logger.error(f"Error in /ingest: {str(e)}")
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500


@app.route("/events", methods=["GET"])
def get_events():
    """Get paginated events
    ---
    tags:
      - Events
    parameters:
      - in: query
        name: page
        type: integer
        required: false
        default: 1
        description: Page number (1-indexed)
      - in: query
        name: size
        type: integer
        required: false
        default: 10
        description: Page size (1-100)
    responses:
      200:
        description: Paginated events retrieved successfully
        schema:
          type: object
          properties:
            items:
              type: array
              items:
                type: object
                properties:
                  id:
                    type: integer
                  source:
                    type: string
                  event_type:
                    type: string
                  payload:
                    type: object
                  created_at:
                    type: string
                    format: date-time
            page:
              type: integer
            size:
              type: integer
            total:
              type: integer
      500:
        description: Server error
        schema:
          type: object
          properties:
            error:
              type: string
    """
    try:
        page = request.args.get("page", 1, type=int)
        size = request.args.get("size", 10, type=int)

        # Validate pagination parameters
        if page < 1:
            page = 1
        if size < 1 or size > 100:
            size = 10

        # Get database connection
        conn = get_connection()
        if not conn:
            logger.error("Failed to get database connection")
            return jsonify({"error": "Database connection failed"}), 500

        try:
            # Get total count
            total = models.get_events_count(conn)

            # Get paginated events
            events = models.get_events(conn, page, size)

            response = {
                "items": events,
                "page": page,
                "size": size,
                "total": total,
            }

            logger.info(f"Retrieved {len(events)} events (page {page}, size {size})")
            return jsonify(response), 200

        finally:
            close_connection(conn)

    except Exception as e:
        logger.error(f"Error in /events: {str(e)}")
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500


@app.errorhandler(404)
def not_found(e):
    """Handle 404 errors"""
    return jsonify({"error": "Endpoint not found"}), 404


@app.errorhandler(500)
def internal_error(e):
    """Handle 500 errors"""
    logger.error(f"Internal server error: {str(e)}")
    return jsonify({"error": "Internal server error"}), 500


if __name__ == "__main__":
    logger.info("Starting Flask API server...")
    app.run(host="0.0.0.0", port=5000, debug=True)
