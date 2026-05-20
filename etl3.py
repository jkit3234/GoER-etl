import oracledb
import pymysql
from datetime import datetime
from dotenv import load_dotenv
import os

load_dotenv()

ORACLE_DB = {
    "host": os.getenv("ORACLE_HOST", "localhost"),
    "port": int(os.getenv("ORACLE_PORT", "1521")),
    "user": os.getenv("ORACLE_USER", "etl_user"),
    "password": os.getenv("ORACLE_PASSWORD", "1234"),
    "service_name": os.getenv("ORACLE_SERVICE", "XEPDB1")
}

CLOUD_DB = {
    "host": os.getenv("CLOUD_HOST"),
    "port": int(os.getenv("CLOUD_PORT", "3306")),
    "user": os.getenv("CLOUD_USER"),
    "password": os.getenv("CLOUD_PASSWORD"),
    "db": os.getenv("CLOUD_DB")
}

def etl_to_cloud():
    # Oracle 연결
    dsn = f"{ORACLE_DB['host']}:{ORACLE_DB['port']}/{ORACLE_DB['service_name']}"
    oracle_conn = oracledb.connect(
        user=ORACLE_DB["user"],
        password=ORACLE_DB["password"],
        dsn=dsn
    )
    oracle_cursor = oracle_conn.cursor()

    # GCP Cloud SQL(MySQL) 연결
    cloud_conn = pymysql.connect(
        host=CLOUD_DB["host"],
        port=CLOUD_DB["port"],
        user=CLOUD_DB["user"],
        password=CLOUD_DB["password"],
        db=CLOUD_DB["db"],
        charset="utf8mb4"
    )
    cloud_cursor = cloud_conn.cursor()

    etl_start = datetime.now()
    total_count = 0

    try:
        # 1. TB_HOSPITAL 이관
        oracle_cursor.execute("SELECT HPID, DUTYNAME, DUTYDIVNAM, DUTYTEL1, DUTYADDR, SIDO, SIGUNGU, WGS84LAT, WGS84LON, CREATED_AT FROM TB_HOSPITAL")
        hospitals = oracle_cursor.fetchall()
        for h in hospitals:
            cloud_cursor.execute("""
                INSERT IGNORE INTO TB_HOSPITAL
                (HPID, DUTYNAME, DUTYDIVNAM, DUTYTEL1, DUTYADDR, SIDO, SIGUNGU, WGS84LAT, WGS84LON, CREATED_AT)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, h)
        print(f"TB_HOSPITAL 이관 완료: {len(hospitals)}건")

        # 2. TB_BED_STATUS 이관
        oracle_cursor.execute("SELECT HPID, HVEC, HVICC, HVGC, CONGESTION_GRADE, CONGESTION_RATE, COLLECTED_AT, CREATED_AT FROM TB_BED_STATUS")
        beds = oracle_cursor.fetchall()
        for b in beds:
            cloud_cursor.execute("""
                INSERT INTO TB_BED_STATUS
                (HPID, HVEC, HVICC, HVGC, CONGESTION_GRADE, CONGESTION_RATE, COLLECTED_AT, CREATED_AT)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, b)
        print(f"TB_BED_STATUS 이관 완료: {len(beds)}건")

        # 3. TB_DISEASE 이관
        oracle_cursor.execute("SELECT HPID, MKI_STROKE, MKI_CARDIAC, MKI_TRAUMA, COLLECTED_AT, CREATED_AT FROM TB_DISEASE")
        diseases = oracle_cursor.fetchall()
        for d in diseases:
            cloud_cursor.execute("""
                INSERT INTO TB_DISEASE
                (HPID, MKI_STROKE, MKI_CARDIAC, MKI_TRAUMA, COLLECTED_AT, CREATED_AT)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, d)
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
        oracle_cursor.close()
        oracle_conn.close()
        cloud_cursor.close()
        cloud_conn.close()

if __name__ == "__main__":
    print("=== Oracle → GCP Cloud SQL 이관 시작 ===")
    etl_to_cloud()
    print("=== 완료 ===")
