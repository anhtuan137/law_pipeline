# config/settings.py

MONGO_URI = "mongodb://localhost:27017/"
DB_NAME = "law_database"


# Folder tạm để tải PDF (trước khi đẩy vào GridFS)
DOWNLOAD_FOLDER = "/Users/doanhtuan137/Desktop/NEU/Kì 7/NLP/LAW_CRAWLED/PDF_TEMP"

# File chứa link PDF và file CSV Q&A
PDF_LINKS_FILE = "/Users/doanhtuan137/Desktop/NEU/Kì 7/NLP/pdf_links.csv"
QA_OUTPUT_FILE = "/Users/doanhtuan137/Desktop/NEU/Kì 7/NLP/Q&A_CRAWLED/q&a.csv"
