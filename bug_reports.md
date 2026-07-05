# Bug Reports

## Bug Report 001

### 제목
출고수량에 음수 입력 시 출고 등록이 허용될 수 있는 문제

### 심각도
High

### 관련 기능
출고 등록 API

### 재현 절차
1. `POST /outbound` API를 호출한다.
2. `quantity` 값에 `-5`를 입력한다.
3. 정상 창고명, 정상 배송사, 정상 송장번호를 입력한다.
4. 요청을 전송한다.

### 입력 데이터 예시

```json
{
  "item_code": "ITEM-001",
  "warehouse_name": "Ansan-A",
  "quantity": -5,
  "carrier_name": "CJ대한통운",
  "tracking_number": "CJ123456789",
  "outbound_date": "2026-07-07",
  "outbound_status": "출고완료"
}


---

## Bug Report 002

### 제목
존재하지 않는 배송사로 출고 등록이 가능한 문제

### 심각도
Medium

### 관련 기능
출고 등록 API

### 재현 절차
1. `POST /outbound` API를 호출한다.
2. `carrier_name` 값에 등록되지 않은 배송사명을 입력한다.
3. 정상 품목코드, 창고명, 수량, 송장번호를 입력한다.
4. 요청을 전송한다.

### 입력 데이터 예시

```json
{
  "item_code": "ITEM-001",
  "warehouse_name": "Ansan-A",
  "quantity": 5,
  "carrier_name": "가짜택배",
  "tracking_number": "FAKE123456",
  "outbound_date": "2026-07-07",
  "outbound_status": "출고완료"
}
```

### 실제 결과
배송사 마스터 검증이 없다면 존재하지 않는 배송사로 출고 데이터가 등록될 수 있다.

### 기대 결과
등록된 배송사만 허용되어야 하며, 존재하지 않는 배송사 입력 시 `400 Bad Request`가 반환되어야 한다.

### 영향 범위
- 실제 송장 추적이 불가능할 수 있음
- 배송사별 출고 통계가 왜곡될 수 있음
- CS 및 클레임 대응이 어려워질 수 있음
- 물류센터와 배송사 간 데이터 정합성이 깨질 수 있음

### 개선 제안
출고 등록 시 배송사 마스터 테이블과 비교하여 유효성 검증을 수행한다.

예상 검증 방식:

```sql
SELECT o.*
FROM outbound o
LEFT JOIN carriers c
ON o.carrier_name = c.carrier_name
WHERE c.carrier_name IS NULL;
```

---

## Bug Report 003

### 제목
반품수량이 기존 출고수량보다 큰 경우에도 반품 등록이 가능한 문제

### 심각도
High

### 관련 기능
반품 등록 API

### 재현 절차
1. 기존 출고 데이터가 있는 `outbound_id`를 선택한다.
2. `POST /returns` API를 호출한다.
3. `return_quantity` 값을 기존 출고수량보다 크게 입력한다.
4. 요청을 전송한다.

### 입력 데이터 예시

```json
{
  "outbound_id": 1,
  "item_code": "ITEM-001",
  "return_quantity": 999,
  "return_reason": "단순변심",
  "return_date": "2026-07-07",
  "process_status": "처리완료"
}
```

### 실제 결과
반품수량 검증이 없다면 출고수량보다 많은 수량이 반품 처리될 수 있다.

### 기대 결과
반품수량은 기존 출고수량을 초과할 수 없으며, 초과 입력 시 `400 Bad Request`가 반환되어야 한다.

### 영향 범위
- 재고가 실제보다 과다하게 증가할 수 있음
- 반품 데이터와 출고 데이터의 정합성이 깨질 수 있음
- 정산, 재고, CS 프로세스에 오류가 발생할 수 있음
- 실제 회수 수량보다 많은 수량이 시스템상 반품 처리될 수 있음

### 개선 제안
반품 등록 시 `returns.return_quantity`와 `outbound.quantity`를 비교하는 검증 로직을 추가한다.

예상 검증 방식:

```sql
SELECT r.*, o.quantity AS outbound_quantity
FROM returns r
JOIN outbound o
ON r.outbound_id = o.outbound_id
WHERE r.return_quantity > o.quantity;
```

---

## Bug Report 004

### 제목
입고 데이터에 존재하지 않는 창고명이 등록될 수 있는 문제

### 심각도
Medium

### 관련 기능
입고 등록 API

### 재현 절차
1. `POST /inbound` API를 호출한다.
2. `warehouse_name` 값에 등록되지 않은 창고명을 입력한다.
3. 정상 품목코드, 품목명, 수량, 입고일자, 상태값을 입력한다.
4. 요청을 전송한다.

### 입력 데이터 예시

```json
{
  "item_code": "ITEM-007",
  "item_name": "무선충전기",
  "warehouse_name": "Fake-Warehouse",
  "quantity": 10,
  "inbound_date": "2026-07-07",
  "inbound_status": "입고완료"
}
```

### 실제 결과
창고명 검증이 없다면 존재하지 않는 창고로 입고 데이터가 등록될 수 있다.

### 기대 결과
등록된 창고명만 허용되어야 하며, 존재하지 않는 창고명 입력 시 `400 Bad Request`가 반환되어야 한다.

### 영향 범위
- 재고가 잘못된 창고에 반영될 수 있음
- 창고별 재고 조회 결과가 왜곡될 수 있음
- 현장 작업자가 실제 재고 위치를 찾기 어려워질 수 있음
- 입고 데이터와 창고 마스터 데이터 간 정합성이 깨질 수 있음

### 개선 제안
입고 등록 시 창고 마스터 테이블과 비교하여 유효성 검증을 수행한다.

예상 검증 방식:

```sql
SELECT i.*
FROM inbound i
LEFT JOIN warehouses w
ON i.warehouse_name = w.warehouse_name
WHERE w.warehouse_name IS NULL;
```