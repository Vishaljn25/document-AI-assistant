

import os
import psycopg

from dotenv import load_dotenv
from pgvector.psycopg import register_vector

# Load database credentials
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")


# Connect to PostgreSQL
def get_connection():

    if not DATABASE_URL:
        raise ValueError("DATABASE_URL is missing from .env")

    conn = psycopg.connect(DATABASE_URL)

    # Register pgvector support
    register_vector(conn)

    return conn
