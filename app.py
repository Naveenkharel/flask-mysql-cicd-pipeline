import os
from flask import Flask,jsonify
import pymysql
import time


app=Flask(__name__)

db_host = os.environ.get('DB_HOST', 'localhost')
db_user = os.environ.get('DB_USER', 'root')
db_password = os.environ.get('DB_PASSWORD', 'password')         
db_name = os.environ.get('DB_NAME', 'mydatabase')

def get_db_connection(retries: int = 5, delay: float = 2.0):
    retries=5
    while retries>0:
        try:
            connection=pymysql.connect(host=db_host,user=db_user,password=db_password,database=db_name)
            return connection
        except pymysql.MySQLError as exc:
            attempt += 1
            app.logger.warning(
                "MySQL connection attempt %d/%d failed: %s",
                attempt,
                retries,
                exc,
            )
            if attempt < retries:
                time.sleep(delay)

    return None

@app.route("/health")
def health():
    connection = get_db_connection(retries=3, delay=1.0)
    if connection:
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
            return jsonify({"status": "ok", "db": "reachable"}), 200
        finally:
            connection.close()

    return jsonify({"status": "error", "db": "unreachable"}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)
