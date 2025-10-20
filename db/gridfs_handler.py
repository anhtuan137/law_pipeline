# db/gridfs_handler.py
import gridfs
from db.mongo_connection import get_database

db = get_database()
fs = gridfs.GridFS(db)

def save_pdf_to_gridfs(file_content, filename, url):
    """
    Lưu file PDF vào GridFS.
    """
    try:
        file_id = fs.put(file_content, filename=filename, url=url)
        print(f"✅ Lưu thành công {filename} vào GridFS, _id = {file_id}")
        return file_id
    except Exception as e:
        print(f"❌ Lỗi lưu {filename} vào GridFS: {e}")
        return None

def get_pdf_from_gridfs(filename):
    """
    Lấy file PDF ra từ GridFS (theo tên).
    """
    file = fs.find_one({"filename": filename})
    if file:
        return file.read()
    return None
