import urllib.request
import pymysql
from datetime import datetime
import xml.etree.ElementTree as ET
from dotenv import load_dotenv
import os

load_dotenv()

API_KEY = os.getenv("API_KEY")

LOCAL_DB = {
    "host": os.getenv("LOCAL_HOST"),
    "port": int(os.getenv("LOCAL_PORT")),
    "user": os.getenv("LOCAL_USER"),
    "password": os.getenv("LOCAL_PASSWORD"),
    "db": os.getenv("LOCAL_DB")
}

def get_api_data():
    url = f"https://apis.data.go.kr/B552657/ErmctInfoInqireService/getEmrrmRltmUsefulSckbdInfoInqire?serviceKey={API_KEY}&STAGE1=%EC%84%9C%EC%9A%B8&pageNo=1&numOfRows=10"
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req) as response:
        result = response.read().decode("utf-8")
    return result

def parse_xml(response_text):
    root = ET.fromstring(response_text)
    items = root.findall(".//item")
    result = []
    for item in items:
        d = {}
        for child in item:
            d[child.tag] = child.text
        result.append(d)
    return result

def save_to_local_db(data):
    conn = pymysql.connect(
        host=LOCAL_DB["host"],
        port=LOCAL_DB["port"],
        user=LOCAL_DB["user"],
        password=LOCAL_DB["password"],
        db=LOCAL_DB["db"],
        charset="utf8mb4"
    )
    cursor = conn.cursor()

    for item in data:
        hpid = item.get("hpid", "")

        # TB_HOSPITAL 저장
        cursor.execute("""
            INSERT IGNORE INTO TB_HOSPITAL 
            (HPID, DUTYNAME, DUTYADDR, SIDO, SIGUNGU, WGS84LAT, WGS84LON)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (
            hpid,
            item.get("dutyName", ""),
            item.get("dutyAddr", ""),
            item.get("dutyAddr", "")[:2] if item.get("dutyAddr") else "",
            "",
            item.get("wgs84Lat", 0) or 0,
            item.get("wgs84Lon", 0) or 0
        ))

        # 병상 가용률 계산 (변환 로직!)
        hvec = int(item.get("hvec", 0) or 0)
        hvicc = int(item.get("hvicc", 0) or 0)
        hvgc = int(item.get("hvgc", 0) or 0)
        total = hvec + hvicc + hvgc

        if total > 0:
            rate = round((hvec / total) * 100, 2)
        else:
            rate = 0

        if rate >= 70:
            grade = "여유"
        elif rate >= 30:
            grade = "보통"
        elif rate > 0:
            grade = "혼잡"
        else:
            grade = "만석"

        # TB_BED_STATUS 저장
        cursor.execute("""
            INSERT INTO TB_BED_STATUS 
            (HPID, HVEC, HVICC, HVGC, CONGESTION_GRADE, CONGESTION_RATE, COLLECTED_AT)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (
            hpid, hvec, hvicc, hvgc, grade, rate, datetime.now()
        ))

        # TB_DISEASE 저장
        cursor.execute("""
            INSERT INTO TB_DISEASE
            (HPID, MKI_STROKE, MKI_CARDIAC, MKI_TRAUMA, COLLECTED_AT)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            hpid,
            item.get("mkioskTy1", "N"),
            item.get("mkioskTy2", "N"),
            item.get("mkioskTy3", "N"),
            datetime.now()
        ))

    conn.commit()
    cursor.close()
    conn.close()
    print(f"로컬 DB 저장 완료: {len(data)}건")

if __name__ == "__main__":
    print("=== ETL 시작 ===")

    # 1. API 데이터 수집
    print("1. API 데이터 수집 중...")
    xml_data = get_api_data()

    # 2. XML 파싱
    print("2. 데이터 파싱 중...")
    data = parse_xml(xml_data)
    print(f"수집된 데이터: {len(data)}건")

    # 3. 로컬 DB 저장
    if data:
        print("3. 로컬 DB 저장 중...")
        save_to_local_db(data)
    else:
        print("데이터 없음")

    print("=== ETL 완료 ===")