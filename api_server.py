# api_server.py
from flask import Flask, jsonify, send_file
from pymongo import MongoClient
import gridfs
import io
from datetime import datetime
import logging

# --- Cấu hình logging ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("api_server.log"),
        logging.StreamHandler()
    ]
)

# --- Kết nối MongoDB ---
from config.settings import MONGO_URI, DB_NAME

client = MongoClient(MONGO_URI)
db = client[DB_NAME]
fs = gridfs.GridFS(db)

app = Flask(__name__)

# --- ROUTE: Danh sách PDF ---
@app.route("/api/pdfs", methods=["GET"])
def list_pdfs():
    try:
        files = list(db.fs.files.find({}, {"_id": 0, "filename": 1, "length": 1, "uploadDate": 1}))
        return jsonify({"count": len(files), "files": files})
    except Exception as e:
        logging.error(f"Error listing PDFs: {e}")
        return jsonify({"error": str(e)}), 500


# --- ROUTE: Lấy PDF cụ thể ---
@app.route("/api/pdf/<filename>", methods=["GET"])
def get_pdf(filename):
    try:
        file = fs.find_one({"filename": filename})
        if not file:
            return jsonify({"error": "File not found"}), 404
        return send_file(io.BytesIO(file.read()), download_name=filename, mimetype="application/pdf")
    except Exception as e:
        logging.error(f"Error retrieving PDF '{filename}': {e}")
        return jsonify({"error": str(e)}), 500


# --- ROUTE: Danh sách Q&A ---
@app.route("/api/qa", methods=["GET"])
def list_qa():
    try:
        qa_list = list(db.law_qa.find({}, {"_id": 0}))
        return jsonify({"count": len(qa_list), "qa": qa_list})
    except Exception as e:
        logging.error(f"Error retrieving QA: {e}")
        return jsonify({"error": str(e)}), 500


# --- Route kiểm tra server ---
@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Law Data API is running!",
        "timestamp": datetime.now().isoformat(),
        "routes": ["/api/pdfs", "/api/pdf/<filename>", "/api/qa"]
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
