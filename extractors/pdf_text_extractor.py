import fitz
from PIL import Image
import pytesseract
from pymongo import MongoClient
import gridfs
from config.settings import MONGO_URI, DB_NAME


def extract_text_from_pdf(file_bytes):
    """Trích xuất text từ PDF, ưu tiên text layer, fallback OCR nếu không có text"""
    text = ""
    with fitz.open(stream=file_bytes, filetype="pdf") as doc:
        for page_index, page in enumerate(doc):
            page_text = page.get_text("text")
            if page_text.strip():
                text += page_text
            else:
                print(f"⚠️ Trang {page_index+1} không có text, dùng OCR...")
                pix = page.get_pixmap(dpi=300)
                img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                img_text = pytesseract.image_to_string(img, lang="vie+eng")
                text += img_text
    return text


def process_and_save_pdf_text():
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    fs = gridfs.GridFS(db)
    text_collection = db["pdf_texts"]

    files = db["fs.files"].find()

    for file_doc in files:
        filename = file_doc["filename"]
        if text_collection.find_one({"filename": filename}):
            print(f"⚠️ Bỏ qua {filename} (đã có text)")
            continue

        try:
            pdf_binary = fs.get(file_doc["_id"]).read()
            pdf_text = extract_text_from_pdf(pdf_binary)

            text_collection.insert_one({
                "filename": filename,
                "file_id": file_doc["_id"],
                "text": pdf_text,
                "length": len(pdf_text)
            })

            print(f"✅ Đã trích xuất text từ {filename} ({len(pdf_text)} ký tự)")

        except Exception as e:
            print(f"❌ Lỗi khi xử lý {filename}: {e}")

    print("🎉 Hoàn tất trích xuất text (kể cả OCR).")
