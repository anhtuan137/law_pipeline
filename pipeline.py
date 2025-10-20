# pipeline.py
from crawlers.pdf_crawler import crawl_and_save_pdfs
from crawlers.qa_crawler import crawl_qa_data, save_qa_to_mongo

if __name__ == "__main__":
    print("🚀 Bắt đầu pipeline crawl dữ liệu luật...")

    # 1. Crawl và lưu PDF vào MongoDB (GridFS)
    crawl_and_save_pdfs()

    # 2. Crawl Q&A
    crawl_qa_data()

    # 3. Lưu Q&A vào MongoDB
    save_qa_to_mongo()

    print("✅ Pipeline hoàn tất!")
