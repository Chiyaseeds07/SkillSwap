import mysql.connector

def get_db_connection():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Riya@6022",
        database="skillswap_db"
    )

    return connection
