# crawlers/qa_crawler.py
import os
import requests
import csv
import time
from bs4 import BeautifulSoup
from pymongo import MongoClient
from config.settings import MONGO_URI, DB_NAME, QA_OUTPUT_FILE

def crawl_qa_data():
    base_url = "https://chinhsachonline.chinhphu.vn"
    list_url = base_url + "/danh-sach-cau-hoi"

    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/120.0.0.0 Safari/537.36"
    }

    file_exists = os.path.exists(QA_OUTPUT_FILE)
    if not file_exists:
        with open(QA_OUTPUT_FILE, mode="w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow([
                "STT", "Tên lĩnh vực", "Câu hỏi", "Câu hỏi tóm tắt",
                "Câu hỏi chi tiết", "Câu trả lời chi tiết", "Ngày đăng", "Link"
            ])

    if file_exists:
        with open(QA_OUTPUT_FILE, encoding="utf-8-sig") as f:
            stt = sum(1 for _ in f)
            stt = stt
    else:
        stt = 1

    for page in range(1001, 1300):
        url = f"{list_url}/trang-{page}.htm" if page > 1 else f"{list_url}.htm"
        print(f"📄 Đang crawl trang {page}: {url}")

        try:
            resp = requests.get(url, headers=headers, timeout=10)
            resp.raise_for_status()
        except Exception as e:
            print(f"❌ Lỗi khi truy cập {url}: {e}")
            continue

        soup = BeautifulSoup(resp.text, "html.parser")
        items = soup.find_all("div", class_="box-item")

        if not items:
            print(f"⚠️ Không có dữ liệu ở {url}")
            continue

        for item in items:
            field = item.find("a", class_="box-item-category")
            field_text = field.get_text(strip=True) if field else ""

            title = item.find("a", class_="question-title")
            title_text = title.get_text(strip=True) if title else ""

            summary = item.find("div", class_="question-sapo")
            summary_text = summary.get_text(" ", strip=True) if summary else ""

            detail_link = item.find("a", class_="box-viewmore")
            detail_url = base_url + detail_link["href"] if detail_link else ""

            detail_question = ""
            detail_answer = ""
            date_posted = ""

            if detail_url:
                try:
                    detail_resp = requests.get(detail_url, headers=headers, timeout=10)
                    detail_resp.raise_for_status()
                    detail_soup = BeautifulSoup(detail_resp.text, "html.parser")

                    dq = detail_soup.find("div", class_="detail-content")
                    if dq:
                        detail_question = dq.get_text(" ", strip=True)

                    da = detail_soup.find("div", class_="detail__reply")
                    if da:
                        detail_answer = da.get_text(" ", strip=True)

                    date_div = detail_soup.find("div", class_="detail-info")
                    if date_div:
                        date_posted = date_div.get_text(" ", strip=True)
                except Exception as e:
                    print(f"⚠️ Lỗi crawl chi tiết {detail_url}: {e}")

            with open(QA_OUTPUT_FILE, mode="a", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f)
                writer.writerow([
                    stt, field_text, title_text, summary_text,
                    detail_question, detail_answer, date_posted, detail_url
                ])
            print(f"✅ Đã lưu STT {stt}: {title_text}")
            stt += 1

        time.sleep(1)

    print("🎉 Crawl xong Q&A!")

def save_qa_to_mongo():
    import pandas as pd
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    collection = db["law_qa"]

    df = pd.read_csv(QA_OUTPUT_FILE)
    records = df.to_dict(orient="records")
    collection.insert_many(records)
    print(f"✅ Đã lưu {len(records)} bản ghi Q&A vào MongoDB.")
