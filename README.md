# Logistics QA Validation System

## 프로젝트 소개

물류 WMS/RMA 환경에서 발생할 수 있는 입고, 출고, 반품 데이터 오류를 검증하는 QA 포트폴리오 프로젝트입니다.

실제 물류 업무에서 발생할 수 있는 데이터 오류를 테스트 케이스로 설계하고, SQL 검증 쿼리와 FastAPI 기반 Mock API, pytest 자동화 테스트를 통해 데이터 정합성과 비즈니스 룰 위반 여부를 검증하는 것을 목표로 했습니다.

## 제작 목적

두핸즈 Middle QA Engineer 포지션에서 요구하는 아래 역량을 보여주기 위해 제작했습니다.

- 테스트 케이스 설계
- API 기반 QA 테스트
- SQL/쿼리 기반 데이터 검증
- 물류/커머스 도메인 이해
- QA 프로세스 문서화
- 오류 재현 및 버그 리포트 작성

## 주요 기능

- 입고/출고/반품 요구사항 정의
- 입고/출고/반품 테스트 케이스 작성
- SQLite 기반 테스트 DB 생성
- 정상 데이터 및 오류 데이터 샘플 입력
- SQL 기반 오류 데이터 검증
- SQL 검증 결과 Markdown 리포트 생성
- FastAPI 기반 물류 Mock API 구현
- pytest 기반 API 자동화 테스트
- 버그 리포트 샘플 작성

## 검증한 주요 오류 유형

### 입고 오류

- 입고일자 형식 오류
- 존재하지 않는 창고명
- 입고수량 0 이하
- 품목명 특수문자 포함
- 입고상태 NULL

### 출고 오류

- 출고일자 형식 오류
- 송장번호 누락
- 출고수량 음수
- 존재하지 않는 배송사
- 허용되지 않은 출고상태
- 현재 재고보다 많은 수량 출고

### 반품 오류

- 반품일자 형식 오류
- 반품수량이 출고수량 초과
- 반품사유 누락
- 처리상태 NULL
- 품목코드 형식 오류

## 사용 기술

- Python
- FastAPI
- SQLite
- SQL
- pytest
- FastAPI TestClient
- Markdown

## 프로젝트 구조

```text
logistics-qa-validation/
│
├─ README.md
├─ requirements.md
├─ test_cases.md
├─ bug_reports.md
├─ requirements.txt
│
├─ api/
│  ├─ __init__.py
│  └─ main.py
│
├─ database/
│  ├─ schema.sql
│  ├─ insert_sample_data.sql
│  ├─ validation_queries.sql
│  └─ logistics_qa.db
│
├─ scripts/
│  ├─ __init__.py
│  ├─ setup_database.py
│  └─ run_validation_queries.py
│
├─ tests/
│  └─ test_api_validation.py
│
├─ reports/
│  ├─ sql_validation_result.md
│  └─ api_test_result.md
│
└─ data/
```

## 실행 방법

### 1. 패키지 설치

```bash
python -m pip install -r requirements.txt
```

### 2. 테스트 DB 생성

```bash
python scripts/setup_database.py
```

### 3. SQL 검증 쿼리 실행

```bash
python scripts/run_validation_queries.py
```

실행 후 아래 파일에 SQL 검증 결과가 생성됩니다.

```text
reports/sql_validation_result.md
```

### 4. API 서버 실행

```bash
python -m uvicorn api.main:app --reload
```

API 문서는 아래 주소에서 확인할 수 있습니다.

```text
http://127.0.0.1:8000/docs
```

### 5. API 자동화 테스트 실행

```bash
python -m pytest
```

테스트 결과:

```text
10 passed, 1 warning
```

## 주요 API

### Health Check

```http
GET /health
```

### 재고 조회

```http
GET /inventory
```

### 입고 등록

```http
POST /inbound
```

### 출고 등록

```http
POST /outbound
```

### 반품 등록

```http
POST /returns
```

## 주요 SQL 검증 예시

### 존재하지 않는 창고명 검증

```sql
SELECT i.*
FROM inbound i
LEFT JOIN warehouses w
ON i.warehouse_name = w.warehouse_name
WHERE w.warehouse_name IS NULL;
```

### 존재하지 않는 배송사 검증

```sql
SELECT o.*
FROM outbound o
LEFT JOIN carriers c
ON o.carrier_name = c.carrier_name
WHERE c.carrier_name IS NULL;
```

### 반품수량이 출고수량보다 큰 데이터 검증

```sql
SELECT r.*, o.quantity AS outbound_quantity
FROM returns r
JOIN outbound o
ON r.outbound_id = o.outbound_id
WHERE r.return_quantity > o.quantity;
```

## QA 관점 정리

이 프로젝트는 단순히 API가 동작하는지 확인하는 것이 아니라, 실제 물류 업무에서 발생할 수 있는 데이터 오류를 기준으로 테스트 케이스를 설계하고 검증하는 데 초점을 두었습니다.

입고, 출고, 반품 프로세스별로 정상 케이스와 오류 케이스를 나누었고, SQL 검증과 API 자동화 테스트를 통해 데이터 정합성, 마스터 데이터 유효성, 재고 수량 오류 가능성을 확인했습니다.

또한 검출된 오류 상황을 버그 리포트 형식으로 정리하여, 문제 재현 절차와 영향 범위, 개선 제안까지 문서화했습니다.

## 프로젝트를 통해 보여주고자 한 역량

- 물류 현장 프로세스 이해
- WMS/RMA 데이터 흐름 이해
- 테스트 케이스 설계 능력
- SQL을 활용한 데이터 검증 능력
- API 요청/응답 검증 능력
- pytest 기반 자동화 테스트 경험
- 버그 리포트 작성 및 개선 제안 능력
- QA 프로세스 문서화 능력

## AI 활용 관련 메모

본 프로젝트는 물류/RMA 업무 경험을 QA 포트폴리오로 확장하기 위해 제작했습니다.  
프로젝트 구조 설계와 코드 작성 과정에서 AI 도구를 학습 및 검토 보조 도구로 활용했으며, 최종 코드는 직접 실행하고 테스트 결과를 확인했습니다.