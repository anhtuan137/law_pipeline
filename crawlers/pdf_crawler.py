# crawlers/pdf_crawler.py
import os
import pandas as pd
import requests
from db.gridfs_handler import save_pdf_to_gridfs
from config.settings import PDF_LINKS_FILE, DOWNLOAD_FOLDER

def crawl_and_save_pdfs():
    os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)
    df = pd.read_csv(PDF_LINKS_FILE, header=None)
    links = df[0].tolist()

    for url in links:
        try:
            response = requests.get(url, timeout=15)
            response.raise_for_status()
            filename = url.split("/")[-1]

            # Lưu file PDF tạm (tùy chọn)
            local_path = os.path.join(DOWNLOAD_FOLDER, filename)
            with open(local_path, "wb") as f:
                f.write(response.content)

            # Lưu vào GridFS
            save_pdf_to_gridfs(response.content, filename, url)

        except Exception as e:
            print(f"❌ Lỗi tải {url}: {e}")

    print("🎉 Hoàn thành crawl PDF.")
