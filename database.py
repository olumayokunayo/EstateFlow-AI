
import psycopg

DATABASE_URL = "postgresql://olumayokunogunfowora@localhost:5432/estateflow_ai"


def get_connection():
    return psycopg.connect(DATABASE_URL)
