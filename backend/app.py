from flask import Flask,jsonify,request
from flask_cors import CORS
from db_config import get_db_connection
from dotenv import load_dotenv
import os

load_dotenv()

app=Flask(__name__)
CORS(app)

#--------Home route-------------
@app.route("/")
def home():
    return "F1 Racing Management Backend Running"

#-----------Teams API------------
@app.route("/teams",methods=["GET"])
def get_teams():
    conn=get_db_connection()
    cur=conn.cursor(dictionary=True)

    cur.execute("Select * from Team")
    teams=cur.fetchall()

    cur.close()
    conn.close()

    return jsonify(teams)

#----------Drivers API------------
'''@app.route("/drivers", methods=["GET"])
def get_drivers():
    conn=get_db_connection()
    cur=conn.cursor(dictionary=True)
    query="""
    Select d.driver_id,
    d.driver_name,
    d.nationality,
    t.team_name
    from Driver d
    LEFT JOIN Team t
    ON d.team_id=t.team_id
    """
    cur.execute(query)
    drivers=cur.fetchall()
    cur.close()
    conn.close()
    return jsonify(drivers)'''

#----------Add Driver------------
@app.route("/add_driver", methods=["POST"])
def add_driver():
    data=request.json

    driver_name=data["driver_name"]
    nationality=data["nationality"]
    date_of_birth=data["date_of_birth"]
    team_id=data["team_id"]

    conn=get_db_connection()
    cur=conn.cursor()

    query="""Insert into driver
    (driver_name, nationality, dob, team_id)
    VALUES(%s, %s, %s, %s)"""

    cur.execute(query, (driver_name, nationality, date_of_birth, team_id))
    conn.commit()

    cur.close()
    conn.close()
    return jsonify({"message": "Driver added successfully"})

# ---------------- GET CIRCUITS ----------------
@app.route("/circuits", methods=["GET"])
def get_circuits():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM Circuit")
    circuits = cursor.fetchall()

    cursor.close()
    conn.close()

    return jsonify(circuits)

# ---------------- GET SEASONS ----------------
@app.route("/seasons", methods=["GET"])
def get_seasons():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM Season")
    seasons = cursor.fetchall()

    cursor.close()
    conn.close()

    return jsonify(seasons)

@app.route("/add_circuit", methods=["POST"])
def add_circuit():
    data = request.json

    name = data["circuit_name"]
    location = data["location"]
    country = data["country"]
    length = data["length_km"]

    conn = get_db_connection()
    cursor = conn.cursor()

    query = """
    INSERT INTO Circuit (circuit_name, location, country, length_km)
    VALUES (%s, %s, %s, %s)
    """

    cursor.execute(query, (name, location, country, length))
    conn.commit()

    cursor.close()
    conn.close()

    return jsonify({"message": "Circuit added successfully"})

@app.route("/add_season", methods=["POST"])
def add_season():
    data = request.json

    year = data["year"]
    total = data["total_races"]

    conn = get_db_connection()
    cursor = conn.cursor()

    query = """
    INSERT INTO Season (year, total_races)
    VALUES (%s, %s)
    """

    cursor.execute(query, (year, total))
    conn.commit()

    cursor.close()
    conn.close()

    return jsonify({"message": "Season added successfully"})

# ---------------- ADD RACE ----------------
@app.route("/add_race", methods=["POST"])
def add_race():
    data = request.json

    race_name = data["race_name"]
    race_date = data["race_date"]
    season_id = data["season_id"]
    circuit_id = data["circuit_id"]

    conn = get_db_connection()
    cursor = conn.cursor()

    query = """
    INSERT INTO Race (race_name, race_date, season_id, circuit_id)
    VALUES (%s, %s, %s, %s)
    """

    cursor.execute(query, (race_name, race_date, season_id, circuit_id))
    conn.commit()

    cursor.close()
    conn.close()

    return jsonify({"message": "Race added successfully"})

# ---------------- GET DRIVERS ----------------
@app.route("/drivers", methods=["GET"])
def get_drivers():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT driver_id, driver_name FROM Driver")
    drivers = cursor.fetchall()

    cursor.close()
    conn.close()

    return jsonify(drivers)


# ---------------- GET RACES ----------------
@app.route("/races", methods=["GET"])
def get_races():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT race_id, race_name FROM Race")
    races = cursor.fetchall()

    cursor.close()
    conn.close()

    return jsonify(races)


# ---------------- ADD RACE RESULT ----------------
@app.route("/add_result", methods=["POST"])
def add_result():
    data = request.json

    race_id = data["race_id"]
    driver_id = data["driver_id"]
    position = data["position"]
    points = data["points"]

    conn = get_db_connection()
    cursor = conn.cursor()

    query = """
    INSERT INTO Race_Result (race_id, driver_id, position, points)
    VALUES (%s, %s, %s, %s)
    """

    cursor.execute(query, (race_id, driver_id, position, points))
    conn.commit()

    cursor.close()
    conn.close()

    return jsonify({"message": "Race result added successfully"})

# ---------------- LEADERBOARD ----------------
@app.route("/leaderboard", methods=["GET"])
def leaderboard():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    query = """
    SELECT d.driver_name, SUM(r.points) AS total_points
    FROM Driver d
    JOIN Race_Result r ON d.driver_id = r.driver_id
    GROUP BY d.driver_name
    ORDER BY total_points DESC
    """

    cursor.execute(query)
    data = cursor.fetchall()

    cursor.close()
    conn.close()

    return jsonify(data)

# (Transaction API)
@app.route("/transaction_test", methods=["GET","POST"])
def transaction_test():
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        conn.start_transaction()

        cursor.execute("""
        INSERT INTO Driver (driver_name, nationality, dob, team_id)
        VALUES ('Test Driver 1', 'Test', '2000-01-01', 1)
        """)

        cursor.execute("SAVEPOINT before_second_insert")

        cursor.execute("""
        INSERT INTO Driver (driver_name, nationality, dob, team_id)
        VALUES ('Test Driver 2', 'Test', '2001-01-01', 1)
        """)

        cursor.execute("ROLLBACK TO before_second_insert")

        conn.commit()

        return jsonify({"message": "Transaction executed successfully"})

    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)})

    finally:
        cursor.close()
        conn.close()


# (Concurrency API)
@app.route("/lock_driver/<int:id>", methods=["GET"])
def lock_driver(id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        conn.start_transaction()

        cursor.execute(f"""
        SELECT * FROM Driver
        WHERE driver_id = {id}
        FOR UPDATE
        """)

        driver = cursor.fetchone()

        return jsonify({
            "message": "Row locked successfully",
            "driver": driver
        })

    except Exception as e:
        return jsonify({"error": str(e)})

    finally:
        conn.commit()
        cursor.close()
        conn.close()


if __name__=="__main__":
    app.run(debug=True)

