from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
import os
from werkzeug.utils import secure_filename
from flask import Flask, send_from_directory



app = Flask(__name__)
CORS(app)
UPLOAD_FOLDER = os.path.join(os.getcwd(), 'uploads')

# Upload configuration
UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# MySQL connection
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="admin",
    database="employee_db"
)
cursor = db.cursor(dictionary=True)

@app.route("/employ", methods=["POST"])
def add_employee():
    name = request.form.get('name')
    email = request.form.get('email')
    department = request.form.get('department')
    photo = request.files.get('photo')
    salary = request.form.get('salary')
    dob = request.form.get('dob')
    phone = request.form.get('phone')


    photo_filename = None
    if photo:
        photo_filename = secure_filename(photo.filename)
        photo.save(os.path.join(app.config['UPLOAD_FOLDER'], photo_filename))

    sql = "INSERT INTO employ (name, email, department, photo, dob , salary, phone) VALUES (%s, %s, %s ,%s ,%s ,%s ,%s)"
    cursor.execute(sql, (name, email, department, photo_filename,dob,salary,phone))
    db.commit()

    return jsonify({"message": "Employee added successfully"})

@app.route("/employ", methods=["GET"])
def get_employee():
    cursor.execute("SELECT * FROM employ")
    result = cursor.fetchall()
    return jsonify(result)
@app.route("/uploads/<filename>")
def uploads(filename):
    return send_from_directory(os.path.join(os.getcwd(), "uploads"), filename)

@app.route('/uploads/<filename>')
def uploaded_file(filename):
 return send_from_directory(UPLOAD_FOLDER, filename)

@app.route("/employ/<int:emp_id>", methods=["PUT"])
def update_employee(emp_id):
    data = request.get_json()
    try:
        query = """
            UPDATE employ SET name=%s, email=%s, department=%s, salary=%s, dob=%s, phone=%s
            WHERE id=%s
        """
        values = (
            data.get("name"),
            data.get("email"),
            data.get("department"),
            data.get("salary"),
            data.get("dob"),
            data.get("phone"),
            emp_id
        )
        cursor.execute(query, values)
        db.commit()
        return jsonify({"message": "Employee updated successfully"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

#

if __name__ == "__main__":
    app.run(debug=True, port=5000)
