import mysql.connector

def get_db_connection():
    connection = mysql.connector.connect(
        host="localhost",       # change if needed
        user="root",
        password="",            # your MySQL password
        database="restaurant_db"
    )
    return connection
