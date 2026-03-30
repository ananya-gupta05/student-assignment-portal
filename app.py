from flask import Flask, request, render_template
import boto3
import pymysql
import os

app = Flask(__name__)

s3 = boto3.client('s3')
BUCKET_NAME = os.getenv("S3_BUCKET")

db = pymysql.connect(
    host=os.getenv("DB_HOST"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME")
)

@app.route("/")
def home():
    return render_template("upload.html", message="")

@app.route("/upload", methods=["POST"])
def upload():
    student_name = request.form["student_name"]
    assignment_name = request.form["assignment_name"]
    file = request.files["file"]

    filename = file.filename

    s3.upload_fileobj(file, BUCKET_NAME, filename)

    with db.cursor() as cursor:
        sql = "INSERT INTO assignments (student_name, assignment_name, file_name) VALUES (%s,%s,%s)"
        cursor.execute(sql, (student_name, assignment_name, filename))
        db.commit()

    return render_template("upload.html", message="Assignment uploaded successfully!")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=80)
