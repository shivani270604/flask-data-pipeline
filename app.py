from flask import Flask, request, jsonify, render_template
import pandas as pd
import mysql.connector

app = Flask(__name__)

# MySQL Connection
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="YOUR_MYSQL_PASSWORD", # Replace with your MySQL password
    database="student_db" # Replace with your MySQL database name
)

cursor = conn.cursor()

# Home page
@app.route('/')
def home():
    return render_template('index.html')
    # or use: return "Flask app is running successfully"


@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files['file']

    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400

    if not file.filename.endswith('.csv'):
        return jsonify({"error": "Only CSV files are allowed"}), 400

    try:
        # Read CSV
        df = pd.read_csv(file)

        # Clean column names
        df.columns = df.columns.str.strip().str.lower()

        # Remove duplicate ids
        df = df.drop_duplicates(subset=['id'])

        # Fill missing values
        df = df.fillna("Unknown")

        print("Rows after cleaning:", len(df))

        # Insert into MySQL
        for _, row in df.iterrows():
            print("Inserting:", row['name'])

            cursor.execute(
                "INSERT IGNORE INTO students (id, name, age, course, cgpa) VALUES (%s, %s, %s, %s, %s)",
                (
                    int(row['id']),
                    row['name'] if row['name'] != "Unknown" else None,
                    int(row['age']) if row['age'] != "Unknown" else None,
                    row['course'] if row['course'] != "Unknown" else None,
                    float(row['cgpa']) if row['cgpa'] != "Unknown" else None
                )
            )

        conn.commit()

        return jsonify({
            "message": "Data inserted into MySQL successfully"
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/total_students', methods=['GET'])
def total_students():
    try:
        cursor.execute("SELECT COUNT(*) FROM students")
        result = cursor.fetchone()

        return jsonify({
            "total_students": result[0]
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/average_age', methods=['GET'])
def average_age():
    try:
        cursor.execute("SELECT AVG(age) FROM students")
        result = cursor.fetchone()

        return jsonify({
            "average_age": result[0] if result[0] is not None else 0
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/students_per_course', methods=['GET'])
def students_per_course():
    try:
        cursor.execute("SELECT course, COUNT(*) FROM students GROUP BY course")
        result = cursor.fetchall()

        data = []
        for course, count in result:
            data.append({
                "course": course,
                "count": count
            })

        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/high_scorers', methods=['GET'])
def high_scorers():
    try:
        cursor.execute("SELECT id, name, age, course, cgpa FROM students WHERE cgpa > 8.0")
        result = cursor.fetchall()

        data = []
        for row in result:
            data.append({
                "id": row[0],
                "name": row[1],
                "age": row[2],
                "course": row[3],
                "cgpa": row[4]
            })

        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)