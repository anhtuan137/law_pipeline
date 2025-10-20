# config/settings.py

import os

MONGO_URI = os.getenv("MONGO_URI", "mongodb+srv://tuan13072004_db_user:law_db_137@cluster0.c8snani.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0")
DB_NAME = os.getenv("DB_NAME", "law_database")


# Folder tạm để tải PDF (trước khi đẩy vào GridFS)
DOWNLOAD_FOLDER = "/Users/doanhtuan137/Desktop/NEU/Kì 7/NLP/LAW_CRAWLED/PDF_TEMP"

# File chứa link PDF và file CSV Q&A
PDF_LINKS_FILE = "/Users/doanhtuan137/Desktop/NEU/Kì 7/NLP/LAW_CRAWLED/law_pdf_links.csv"
QA_OUTPUT_FILE = "/Users/doanhtuan137/Desktop/NEU/Kì 7/NLP/Q&A_CRAWLED/q&a.csv"
