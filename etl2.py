import urllib.request
import oracledb
from datetime import datetime
import xml.etree.ElementTree as ET
from dotenv import load_dotenv
import os

load_dotenv()

API_KEY = os.getenv("API_KEY")

ORACLE_DB = {
    "host": os.getenv("ORACLE_HOST", "localhost"),
    "port": int(os.getenv("ORACLE_PORT", "1521")),
    "user": os.getenv("ORACLE_USER", "etl_user"),
    "password": os.getenv("ORACLE_PASSWORD", "1234"),
    "service_name": os.getenv("ORACLE_SERVICE", "XEPDB1")
}

def get_api_data():
    url = f"https://apis.data.go.kr/B552657/ErmctInfoInqireService/getEgytBassInfoInqire?serviceKey={API_KEY}&pageNo=1&numOfRows=500"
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

def save_to_oracle(data):
    dsn = f"{ORACLE_DB['host']}:{ORACLE_DB['port']}/{ORACLE_DB['service_name']}"
    conn = oracledb.connect(
        user=ORACLE_DB["user"],
        password=ORACLE_DB["password"],
        dsn=dsn
    )
    cursor = conn.cursor()

    for item in data:
        hpid = item.get("hpid", "")

        # TB_HOSPITAL - MERGE INTO (INSERT IGNORE 대신)
        cursor.execute("""
            MERGE INTO TB_HOSPITAL h
            USING (SELECT :hpid AS HPID FROM DUAL) src
            ON (h.HPID = src.HPID)
            WHEN NOT MATCHED THEN
                INSERT (HPID, DUTYNAME, DUTYDIVNAM, DUTYTEL1, DUTYADDR, SIDO, SIGUNGU, WGS84LAT, WGS84LON)
                VALUES (:hpid, :dutyname, :dutydivnam, :dutytel1, :dutyaddr, :sido, :sigungu, :lat, :lon)
        """, {
            "hpid": hpid,
            "dutyname": item.get("dutyName", ""),
            "dutydivnam": item.get("dutyDivNam", ""),
            "dutytel1": item.get("dutyTel1", ""),
            "dutyaddr": item.get("dutyAddr", ""),
            "sido": item.get("dutyAddr", "")[:2] if item.get("dutyAddr") else "",
            "sigungu": "",
            "lat": float(item.get("wgs84Lat", 0) or 0),
            "lon": float(item.get("wgs84Lon", 0) or 0)
        })

        # 혼잡도 계산
        hvec  = int(item.get("hvec",  0) or 0)
        hvicc = int(item.get("hvicc", 0) or 0)
        hvgc  = int(item.get("hvgc",  0) or 0)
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
            grade = "포화"

        # TB_BED_STATUS
        cursor.execute("""
            INSERT INTO TB_BED_STATUS 
            (HPID, HVEC, HVICC, HVGC, CONGESTION_GRADE, CONGESTION_RATE, COLLECTED_AT)
            VALUES (:hpid, :hvec, :hvicc, :hvgc, :grade, :rate, :collected_at)
        """, {
            "hpid": hpid,
            "hvec": hvec,
            "hvicc": hvicc,
            "hvgc": hvgc,
            "grade": grade,
            "rate": rate,
            "collected_at": datetime.now()
        })

        # TB_DISEASE
        cursor.execute("""
            INSERT INTO TB_DISEASE
            (HPID, MKI_STROKE, MKI_CARDIAC, MKI_TRAUMA, COLLECTED_AT)
            VALUES (:hpid, :stroke, :cardiac, :trauma, :collected_at)
        """, {
            "hpid": hpid,
            "stroke": item.get("mkioskTy1", "N"),
            "cardiac": item.get("mkioskTy2", "N"),
            "trauma": item.get("mkioskTy3", "N"),
            "collected_at": datetime.now()
        })

    conn.commit()
    cursor.close()
    conn.close()
    print(f"Oracle DB 저장 완료: {len(data)}건")

if __name__ == "__main__":
    print("=== ETL 시작 ===")
    print("1. API 데이터 수집 중...")
    xml_data = get_api_data()
    print("2. 데이터 파싱 중...")
    data = parse_xml(xml_data)
    print(f"수집된 데이터: {len(data)}건")
    if data:
        print("3. Oracle DB 저장 중...")
        save_to_oracle(data)
    else:
        print("데이터 없음")
    print("=== ETL 완료 ===")
