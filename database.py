import os

import psycopg
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://olumayokunogunfowora@localhost:5432/estateflow_ai",
)


def get_connection():
    return psycopg.connect(DATABASE_URL)