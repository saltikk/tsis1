import psycopg2

def connect():
    conn = psycopg2.connect(
        database="postgres",
        user="postgres",
        password="260213",
        host="localhost",
        port="5432"
    )
    return conn