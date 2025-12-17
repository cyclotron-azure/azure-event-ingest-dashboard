"""
Database connection management and utilities.

INTENTIONAL BUG: This file uses POSTGRES_HOST instead of PGHOST to read
the database host from environment variables. The docker-compose.yml provides
PGHOST, causing a connection failure. This is the bug candidates must find.
"""

import os
import psycopg2
from psycopg2 import pool
import logging
from contextlib import contextmanager

logger = logging.getLogger(__name__)

# Database connection parameters
DB_HOST = os.getenv('POSTGRES_HOST', 'localhost')  # BUG: Should be 'PGHOST'
DB_PORT = os.getenv('POSTGRES_PORT', '5432')  # or 'PGPORT'
DB_USER = os.getenv('POSTGRES_USER', 'postgres')  # or 'PGUSER'
DB_PASSWORD = os.getenv('POSTGRES_PASSWORD', 'postgres')  # or 'PGPASSWORD'
DB_NAME = os.getenv('POSTGRES_DB', 'events_db')  # or 'PGDATABASE'

logger.info(f'Database config: host={DB_HOST}, port={DB_PORT}, user={DB_USER}, db={DB_NAME}')

# Create connection pool
try:
    connection_pool = pool.SimpleConnectionPool(
        1,  # minconn
        10,  # maxconn
        host=DB_HOST,
        port=int(DB_PORT),
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
    )
    logger.info('Connection pool created successfully')
except Exception as e:
    logger.error(f'Failed to create connection pool: {str(e)}')
    connection_pool = None


def get_connection():
    """Get a connection from the pool"""
    try:
        if connection_pool:
            conn = connection_pool.getconn()
            logger.debug('Connection obtained from pool')
            return conn
        else:
            logger.error('Connection pool is None')
            return None
    except Exception as e:
        logger.error(f'Error getting connection: {str(e)}')
        return None


def close_connection(conn):
    """Return a connection to the pool"""
    try:
        if conn and connection_pool:
            connection_pool.putconn(conn)
            logger.debug('Connection returned to pool')
    except Exception as e:
        logger.error(f'Error closing connection: {str(e)}')


def execute_query(conn, query, params=None, fetch=False):
    """
    Execute a query and optionally fetch results.
    
    Args:
        conn: Database connection
        query: SQL query string
        params: Query parameters (tuple or list)
        fetch: If True, return all results; if 'one', return single row
    
    Returns:
        Query results or row count
    """
    try:
        cursor = conn.cursor()
        cursor.execute(query, params)

        if fetch == 'one':
            result = cursor.fetchone()
        elif fetch:
            result = cursor.fetchall()
        else:
            result = cursor.rowcount

        cursor.close()
        conn.commit()
        return result

    except Exception as e:
        conn.rollback()
        logger.error(f'Query execution failed: {str(e)}')
        raise
