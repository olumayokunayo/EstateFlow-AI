from database import get_connection

try:
    with get_connection() as connection:
        print("Successfully connected to EstateFlow AI database!")

except Exception as error:
    print("Database connection failed:")
    print(error)