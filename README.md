# 🚑 GoER - 응급실 추천 ETL 시스템

> **Go to Emergency Room** - 사고 발생 위치 기반 응급실 추천 시스템

## 📌 프로젝트 개요

공공데이터 API를 활용하여 전국 응급실 데이터를 수집하고, 사고 발생 위치에서 가장 가깝고 여유 있는 응급실을 추천하는 ETL 기반 웹 서비스입니다.

## 🏗️ 시스템 아키텍처

```
공공데이터 API
      ↓ etl2.py (데이터 수집)
Oracle DB (로컬)
      ↓ etl3.py (데이터 이관)
GCP Cloud SQL (MySQL)
      ↓
FastAPI (추천 로직 - Haversine 거리 계산)
      ↓
Spring MVC (화면 표시)
```

## 🛠️ 기술 스택

| 구분 | 기술 |
|------|------|
| **ETL** | Python, oracledb, pymysql |
| **로컬 DB** | Oracle 21c XE |
| **클라우드 DB** | GCP Cloud SQL (MySQL) |
| **API 서버** | FastAPI, Uvicorn |
| **백엔드** | Spring MVC (Java) |
| **프론트엔드** | JSP, HTML/CSS |
| **데이터 출처** | 공공데이터포털 응급의료기관 API |

## 📊 데이터베이스 구조

### TB_HOSPITAL (병원 기본정보)
| 컬럼 | 설명 |
|------|------|
| HPID | 병원 ID (PK) |
| DUTYNAME | 병원명 |
| DUTYADDR | 주소 |
| WGS84LAT | 위도 |
| WGS84LON | 경도 |

### TB_BED_STATUS (병상 현황)
| 컬럼 | 설명 |
|------|------|
| HPID | 병원 ID |
| HVEC | 응급실 가용 병상 |
| CONGESTION_GRADE | 혼잡도 (여유/보통/혼잡/포화) |

### TB_DISEASE (중증질환 수용 여부)
| 컬럼 | 설명 |
|------|------|
| MKI_STROKE | 뇌졸중 수용 여부 |
| MKI_CARDIAC | 심장질환 수용 여부 |
| MKI_TRAUMA | 외상 수용 여부 |

### TB_ETL_LOG (ETL 실행 로그)
| 컬럼 | 설명 |
|------|------|
| ETL_START | 시작 시간 |
| ETL_END | 종료 시간 |
| STATUS | 성공/실패 |
| ROW_COUNT | 이관 건수 |

## 🔄 ETL 파이프라인

### etl2.py - 데이터 수집
- 공공데이터 API → Oracle DB (로컬)
- 전국 응급실 500건 수집
- 혼잡도 자동 계산 (여유/보통/혼잡/포화)

### etl3.py - 데이터 이관
- Oracle DB (로컬) → GCP Cloud SQL (MySQL)
- 3개 테이블 총 1,254건 이관
- ETL 로그 자동 기록

## 🎯 핵심 기능

### 위치 기반 응급실 추천
1. 사고 위치 입력 (GPS 자동 입력 또는 수동 입력)
2. Haversine 공식으로 전국 응급실 직선거리 계산
3. 가장 가까운 응급실 추천
4. 포화 상태일 경우 다음 가까운 응급실 자동 대안 제시

## 🚀 실행 방법

### 1. ETL 실행
```bash
# 데이터 수집 (공공API → Oracle)
python etl2.py

# 데이터 이관 (Oracle → GCP)
python etl3.py
```

### 2. FastAPI 서버 실행
```bash
python -m uvicorn main:app --reload --port 8000
```

### 3. Spring 서버 실행
- STS에서 jkitcode 프로젝트 Run on Server
- 접속: `http://localhost:8181/jkitcode/emergency`

## 📁 프로젝트 구조

```
GoER-etl/
├── etl2.py              # 공공API → Oracle ETL
├── etl3.py              # Oracle → GCP ETL
├── main.py              # FastAPI 추천 서버
├── .env                 # 환경변수 (DB 접속정보)
├── .gitignore
└── README.md
```

## 🔮 향후 개선 사항
- 실시간 교통상황 반영 (T맵/카카오 API 연동)
- 주소 검색 기능 추가
- 응급실 지도 시각화
- 중증질환별 수용 가능 응급실 필터링

## 👨‍💻 개발자
- **김정연** | 한국폴리텍대학 스마트금융과
