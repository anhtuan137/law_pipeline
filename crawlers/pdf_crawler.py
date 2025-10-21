# crawlers/pdf_crawler.py
import os
import re
import pandas as pd
import requests
from db.gridfs_handler import save_pdf_to_gridfs
from config.settings import PDF_LINKS_FILE, DOWNLOAD_FOLDER


def sanitize_filename(name: str) -> str:
    """Làm sạch tên file, giữ nguyên khoảng trắng."""
    # Loại bỏ ký tự đặc biệt không hợp lệ trong tên file
    name = re.sub(r'[<>:"/\\|?*]', '', name)
    # Loại bỏ khoảng trắng dư ở đầu/cuối và chuẩn hóa nhiều khoảng trắng liên tiếp
    name = re.sub(r'\s+', ' ', name.strip())
    return name

def crawl_and_save_pdfs():
    os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

    # Đọc file CSV với dấu phân cách ;
    df = pd.read_csv(PDF_LINKS_FILE, sep=';')

    # Kiểm tra cột cần thiết
    if not {'File PDF/DOC', 'Trích yếu'}.issubset(df.columns):
        raise ValueError("⚠️ File CSV phải có 2 cột: 'Trích yếu' và 'File PDF/DOC'")

    # Duyệt từng dòng để tải
    for _, row in df.iterrows():
        url = str(row['File PDF/DOC']).strip()
        title = str(row['Trích yếu']).strip()

        if not url.startswith("http"):
            print(f"⏩ Bỏ qua dòng không hợp lệ: {url}")
            continue

        try:
            response = requests.get(url, timeout=15)
            response.raise_for_status()

            # Tạo tên file dựa theo Trích yếu
            ext = ".pdf" if url.lower().endswith(".pdf") else ".doc"
            filename = sanitize_filename(title) + ext
            filename1 = sanitize_filename(title)

            # Lưu file tạm cục bộ
            local_path = os.path.join(DOWNLOAD_FOLDER, filename)
            with open(local_path, "wb") as f:
                f.write(response.content)

            # Lưu nội dung file vào MongoDB GridFS
            save_pdf_to_gridfs(response.content, filename1, url)

            print(f"✅ Đã tải và lưu: {filename}")

        except Exception as e:
            print(f"❌ Lỗi tải {title}: {e}")

    print("🎉 Hoàn thành crawl PDF.")
