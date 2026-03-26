from flask import Flask, render_template, request, jsonify
import requests, os, csv, time
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)

# API CONFIG
FETCH_URL = "https://deb.ugc.ac.in/api/DebUniqueID/GetStudentDetails"
SUBMIT_URL = "https://deb.ugc.ac.in/api/DebUniqueID/GetAdmissionDetails"

FETCH_API_KEY = os.getenv("FETCH_API_KEY")
FETCH_CLIENT_ID = os.getenv("FETCH_CLIENT_ID")

SUBMIT_API_KEY = os.getenv("SUBMIT_API_KEY")
SUBMIT_CLIENT_ID = os.getenv("SUBMIT_CLIENT_ID")


# 🔍 Validate DEB
def validate_deb(deb_id):
    headers = {"APIKey": FETCH_API_KEY, "ClientID": FETCH_CLIENT_ID}
    res = requests.post(FETCH_URL, params={"DEBuniqueID": deb_id}, headers=headers, verify=False)
    return res.json()


# 🚀 Submit Admission
def submit_admission(data):
    headers = {"APIKey": SUBMIT_API_KEY, "ClientID": SUBMIT_CLIENT_ID}
    res = requests.post(SUBMIT_URL, params=data, headers=headers, verify=False)
    return res.json()


# 🌐 UI
@app.route("/", methods=["GET", "POST"])
def index():
    result = None

    if request.method == "POST":
        data = request.form.to_dict()
        deb_id = data.get("DEBuniqueID")

        val = validate_deb(deb_id)

        if val.get("status") == "success" or val.get("Status") == "Process Success":
            result = submit_admission(data)
        else:
            result = {"Status": "Rejected", "Message": "Invalid DEB ID"}

    return render_template("index.html", result=result)


# 🔍 Fetch Student
@app.route("/fetch_student", methods=["POST"])
def fetch_student():
    deb_id = request.json.get("deb_id")
    return jsonify(validate_deb(deb_id))


# 📂 Bulk Upload
@app.route("/bulk_upload", methods=["POST"])
def bulk_upload():
    file = request.files["file"]
    reader = csv.DictReader(file.read().decode("utf-8").splitlines())

    results = []

    for i, row in enumerate(reader):
        deb_id = row.get("DEBuniqueID", "").strip()

        val = validate_deb(deb_id)

        if val.get("Status") != "Process Success":
            results.append({"row": i+1, "status": "Rejected", "message": "Invalid DEB"})
            continue

        res = submit_admission(row)

        results.append({
            "row": i+1,
            "status": res.get("Status"),
            "message": res.get("Message", "")
        })

        time.sleep(0.3)

    return jsonify(results)


if __name__ == "__main__":
    app.run(debug=True)
