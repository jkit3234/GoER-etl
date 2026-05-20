from fastapi import FastAPI
from pydantic import BaseModel
import pymysql
import math
from dotenv import load_dotenv
import os

load_dotenv()

app = FastAPI()

CLOUD_DB = {
    "host": os.getenv("CLOUD_HOST"),
    "port": int(os.getenv("CLOUD_PORT", "3306")),
    "user": os.getenv("CLOUD_USER"),
    "password": os.getenv("CLOUD_PASSWORD"),
    "db": os.getenv("CLOUD_DB")
}

# 사고 위치 입력 모델
class AccidentLocation(BaseModel):
    lat: float  # 위도
    lon: float  # 경도

# Haversine 공식 - 두 좌표 간 직선거리 계산 (km)
def haversine(lat1, lon1, lat2, lon2):
    R = 6371  # 지구 반지름 (km)
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    return round(R * c, 2)

def get_db_connection():
    return pymysql.connect(
        host=CLOUD_DB["host"],
        port=CLOUD_DB["port"],
        user=CLOUD_DB["user"],
        password=CLOUD_DB["password"],
        db=CLOUD_DB["db"],
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor
    )

@app.get("/")
def root():
    return {"message": "응급실 추천 API 서버 실행 중"}

@app.post("/recommend")
def recommend_hospital(location: AccidentLocation):
    conn = get_db_connection()
    cursor = conn.cursor()

    # 병원 정보 + 혼잡도 JOIN
    cursor.execute("""
        SELECT h.HPID, h.DUTYNAME, h.DUTYADDR, h.DUTYTEL1,
               h.WGS84LAT, h.WGS84LON,
               b.CONGESTION_GRADE, b.CONGESTION_RATE,
               b.HVEC, b.HVICC, b.HVGC
        FROM TB_HOSPITAL h
        LEFT JOIN TB_BED_STATUS b ON h.HPID = b.HPID
        WHERE h.WGS84LAT IS NOT NULL AND h.WGS84LON IS NOT NULL
          AND h.WGS84LAT != 0 AND h.WGS84LON != 0
    """)
    hospitals = list(cursor.fetchall())
    cursor.close()
    conn.close()

    # 거리 계산 후 정렬
    for h in hospitals:
        h["distance_km"] = haversine(
            location.lat, location.lon,
            float(h["WGS84LAT"]), float(h["WGS84LON"])
        )

    hospitals.sort(key=lambda x: x["distance_km"])

    # 포화 아닌 곳 중 가장 가까운 곳 추천
    recommended = None
    alternatives = []

    for h in hospitals:
        grade = h.get("CONGESTION_GRADE", "")
        if grade != "포화":
            if recommended is None:
                recommended = h
            else:
                alternatives.append(h)
            if len(alternatives) >= 4:
                break

    # 포화 병원 목록 (가까운 순 3개)
    saturated = [h for h in hospitals[:10] if h.get("CONGESTION_GRADE") == "포화"][:3]

    return {
        "사고위치": {"위도": location.lat, "경도": location.lon},
        "추천병원": {
            "병원명": recommended["DUTYNAME"],
            "주소": recommended["DUTYADDR"],
            "전화번호": recommended["DUTYTEL1"],
            "거리": f"{recommended['distance_km']}km",
            "혼잡도": recommended["CONGESTION_GRADE"],
        } if recommended else None,
        "대안병원": [
            {
                "병원명": h["DUTYNAME"],
                "주소": h["DUTYADDR"],
                "거리": f"{h['distance_km']}km",
                "혼잡도": h["CONGESTION_GRADE"],
            } for h in alternatives
        ],
        "포화병원": [
            {
                "병원명": h["DUTYNAME"],
                "거리": f"{h['distance_km']}km",
            } for h in saturated
        ]
    }

@app.get("/hospitals")
def get_all_hospitals():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT h.HPID, h.DUTYNAME, h.DUTYADDR, h.WGS84LAT, h.WGS84LON,
               b.CONGESTION_GRADE, b.CONGESTION_RATE
        FROM TB_HOSPITAL h
        LEFT JOIN TB_BED_STATUS b ON h.HPID = b.HPID
    """)
    result = cursor.fetchall()
    cursor.close()
    conn.close()
    return {"total": len(result), "hospitals": result}
