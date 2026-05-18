import pymysql
from datetime import datetime
from dotenv import load_dotenv
import os

load_dotenv()

LOCAL_DB = {
    "host": os.getenv("LOCAL_HOST"),
    "port": int(os.getenv("LOCAL_PORT")),
    "user": os.getenv("LOCAL_USER"),
    "password": os.getenv("LOCAL_PASSWORD"),
    "db": os.getenv("LOCAL_DB")
}

CLOUD_DB = {
    "host": os.getenv("CLOUD_HOST"),
    "port": int(os.getenv("CLOUD_PORT")),
    "user": os.getenv("CLOUD_USER"),
    "password": os.getenv("CLOUD_PASSWORD"),
    "db": os.getenv("CLOUD_DB")
}

def etl_to_cloud():
    # 로컬 DB 연결
    local_conn = pymysql.connect(**LOCAL_DB, charset="utf8mb4")
    local_cursor = local_conn.cursor(pymysql.cursors.DictCursor)

    # 클라우드 DB 연결
    cloud_conn = pymysql.connect(**CLOUD_DB, charset="utf8mb4")
    cloud_cursor = cloud_conn.cursor()

    etl_start = datetime.now()
    total_count = 0

    try:
        # 1. TB_HOSPITAL 이관
        local_cursor.execute("SELECT * FROM TB_HOSPITAL")
        hospitals = local_cursor.fetchall()
        for h in hospitals:
            cloud_cursor.execute("""
                INSERT IGNORE INTO TB_HOSPITAL
                (HPID, DUTYNAME, DUTYDIVNAM, DUTYTEL1, DUTYADDR, SIDO, SIGUNGU, WGS84LAT, WGS84LON, CREATED_AT)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                h["HPID"], h["DUTYNAME"], h["DUTYDIVNAM"],
                h["DUTYTEL1"], h["DUTYADDR"], h["SIDO"],
                h["SIGUNGU"], h["WGS84LAT"], h["WGS84LON"], h["CREATED_AT"]
            ))
        print(f"TB_HOSPITAL 이관 완료: {len(hospitals)}건")

        # 2. TB_BED_STATUS 이관 (변환된 데이터 포함)
        local_cursor.execute("SELECT * FROM TB_BED_STATUS")
        beds = local_cursor.fetchall()
        for b in beds:
            cloud_cursor.execute("""
                INSERT INTO TB_BED_STATUS
                (HPID, HVEC, HVICC, HVGC, CONGESTION_GRADE, CONGESTION_RATE, COLLECTED_AT, CREATED_AT)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                b["HPID"], b["HVEC"], b["HVICC"], b["HVGC"],
                b["CONGESTION_GRADE"], b["CONGESTION_RATE"],
                b["COLLECTED_AT"], b["CREATED_AT"]
            ))
        print(f"TB_BED_STATUS 이관 완료: {len(beds)}건")

        # 3. TB_DISEASE 이관
        local_cursor.execute("SELECT * FROM TB_DISEASE")
        diseases = local_cursor.fetchall()
        for d in diseases:
            cloud_cursor.execute("""
                INSERT INTO TB_DISEASE
                (HPID, MKI_STROKE, MKI_CARDIAC, MKI_TRAUMA, COLLECTED_AT, CREATED_AT)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                d["HPID"], d["MKI_STROKE"], d["MKI_CARDIAC"],
                d["MKI_TRAUMA"], d["COLLECTED_AT"], d["CREATED_AT"]
            ))
        print(f"TB_DISEASE 이관 완료: {len(diseases)}건")

        total_count = len(hospitals) + len(beds) + len(diseases)
        cloud_conn.commit()

        # ETL 로그 저장
        cloud_cursor.execute("""
            INSERT INTO TB_ETL_LOG
            (ETL_START, ETL_END, STATUS, ROW_COUNT)
            VALUES (%s, %s, %s, %s)
        """, (etl_start, datetime.now(), "SUCCESS", total_count))
        cloud_conn.commit()
        print(f"ETL 완료! 총 {total_count}건 이관")

    except Exception as e:
        cloud_cursor.execute("""
            INSERT INTO TB_ETL_LOG
            (ETL_START, ETL_END, STATUS, ERROR_MSG)
            VALUES (%s, %s, %s, %s)
        """, (etl_start, datetime.now(), "FAIL", str(e)))
        cloud_conn.commit()
        print(f"ETL 실패: {e}")

    finally:
        local_cursor.close()
        local_conn.close()
        cloud_cursor.close()
        cloud_conn.close()

if __name__ == "__main__":
    print("=== 클라우드 ETL 이관 시작 ===")
    etl_to_cloud()
    print("=== 완료 ===")