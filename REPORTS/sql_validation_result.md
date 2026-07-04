# SQL Validation Result

- Generated At: 2026-07-05 00:27:56
- Database: `logistics_qa.db`
- Query File: `validation_queries.sql`

## 1. 1-1. 입고수량이 0 이하인 데이터 조회

- 검출 건수: **2건**

```sql
SELECT *
FROM inbound
WHERE quantity <= 0
```

| inbound_id | item_code | item_name | warehouse_name | quantity | inbound_date | inbound_status |
| --- | --- | --- | --- | --- | --- | --- |
| 4 | ITEM-004 | 노트북거치대 | Icheon-A | 0 | 2026-07-04 | 입고완료 |
| 6 | ITEM-006 | 웹캠 | Eumseong-A | -3 | 2026-07-04 | NULL |


## 2. 1-2. 존재하지 않는 창고명 조회

- 검출 건수: **1건**

```sql
SELECT i.*
FROM inbound i
LEFT JOIN warehouses w
ON i.warehouse_name = w.warehouse_name
WHERE w.warehouse_name IS NULL
```

| inbound_id | item_code | item_name | warehouse_name | quantity | inbound_date | inbound_status |
| --- | --- | --- | --- | --- | --- | --- |
| 3 | ITEM-003 | USB허브 | Fake-Warehouse | 15 | 2026-07-04 | 입고완료 |


## 3. 1-3. 입고상태가 NULL인 데이터 조회

- 검출 건수: **1건**

```sql
SELECT *
FROM inbound
WHERE inbound_status IS NULL
```

| inbound_id | item_code | item_name | warehouse_name | quantity | inbound_date | inbound_status |
| --- | --- | --- | --- | --- | --- | --- |
| 6 | ITEM-006 | 웹캠 | Eumseong-A | -3 | 2026-07-04 | NULL |


## 4. 1-4. 품목명에 특수문자 @가 포함된 데이터 조회

- 검출 건수: **1건**

```sql
SELECT *
FROM inbound
WHERE item_name LIKE '%@%'
```

| inbound_id | item_code | item_name | warehouse_name | quantity | inbound_date | inbound_status |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | ITEM-005 | 이어폰@@@ | Ansan-B | 5 | 2026-99-99 | 입고완료 |


## 5. 1-5. 입고일자 형식 오류 조회

- 검출 건수: **1건**

```sql
SELECT *
FROM inbound
WHERE LENGTH(inbound_date) != 10
   OR inbound_date NOT GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'
   OR CAST(SUBSTR(inbound_date, 6, 2) AS INTEGER) NOT BETWEEN 1 AND 12
   OR CAST(SUBSTR(inbound_date, 9, 2) AS INTEGER) NOT BETWEEN 1 AND 31
```

| inbound_id | item_code | item_name | warehouse_name | quantity | inbound_date | inbound_status |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | ITEM-005 | 이어폰@@@ | Ansan-B | 5 | 2026-99-99 | 입고완료 |


## 6. 2-1. 출고수량이 0 이하인 데이터 조회

- 검출 건수: **1건**

```sql
SELECT *
FROM outbound
WHERE quantity <= 0
```

| outbound_id | item_code | warehouse_name | quantity | carrier_name | tracking_number | outbound_date | outbound_status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 3 | ITEM-003 | Eumseong-A | -5 | CJ대한통운 | CJ999999999 | 2026-07-05 | 출고완료 |


## 7. 2-2. 송장번호가 NULL이거나 빈 값인 데이터 조회

- 검출 건수: **1건**

```sql
SELECT *
FROM outbound
WHERE tracking_number IS NULL
   OR tracking_number = ''
```

| outbound_id | item_code | warehouse_name | quantity | carrier_name | tracking_number | outbound_date | outbound_status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | ITEM-001 | Ansan-A | 10 | 롯데택배 |  | 2026-07-05 | 출고완료 |


## 8. 2-3. 존재하지 않는 배송사 조회

- 검출 건수: **1건**

```sql
SELECT o.*
FROM outbound o
LEFT JOIN carriers c
ON o.carrier_name = c.carrier_name
WHERE c.carrier_name IS NULL
```

| outbound_id | item_code | warehouse_name | quantity | carrier_name | tracking_number | outbound_date | outbound_status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 4 | ITEM-004 | Icheon-A | 2 | 가짜택배 | FAKE12345 | 2026-07-05 | 출고완료 |


## 9. 2-4. 허용되지 않은 출고상태 조회

- 검출 건수: **1건**

```sql
SELECT *
FROM outbound
WHERE outbound_status NOT IN ('출고대기', '출고완료', '출고취소')
```

| outbound_id | item_code | warehouse_name | quantity | carrier_name | tracking_number | outbound_date | outbound_status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 6 | ITEM-002 | Ansan-A | 2 | 로젠택배 | RZ123456789 | 2026-13-40 | 완료완료 |


## 10. 2-5. 출고일자 형식 오류 조회

- 검출 건수: **1건**

```sql
SELECT *
FROM outbound
WHERE LENGTH(outbound_date) != 10
   OR outbound_date NOT GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'
   OR CAST(SUBSTR(outbound_date, 6, 2) AS INTEGER) NOT BETWEEN 1 AND 12
   OR CAST(SUBSTR(outbound_date, 9, 2) AS INTEGER) NOT BETWEEN 1 AND 31
```

| outbound_id | item_code | warehouse_name | quantity | carrier_name | tracking_number | outbound_date | outbound_status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 6 | ITEM-002 | Ansan-A | 2 | 로젠택배 | RZ123456789 | 2026-13-40 | 완료완료 |


## 11. 2-6. 현재 재고보다 많은 수량을 출고하려는 데이터 조회

- 검출 건수: **0건**

```sql
SELECT o.*, inv.quantity AS current_stock
FROM outbound o
JOIN inventory inv
ON o.item_code = inv.item_code
AND o.warehouse_name = inv.warehouse_name
WHERE o.quantity > inv.quantity
```

검출된 데이터가 없습니다.


## 12. 3-1. 반품수량이 출고수량보다 큰 데이터 조회

- 검출 건수: **2건**

```sql
SELECT r.*, o.quantity AS outbound_quantity
FROM returns r
JOIN outbound o
ON r.outbound_id = o.outbound_id
WHERE r.return_quantity > o.quantity
```

| return_id | outbound_id | item_code | return_quantity | return_reason | return_date | process_status | outbound_quantity |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 3 | 1 | ITEM-001 | 10 | 단순변심 | 2026-07-06 | 처리완료 | 5 |
| 5 | 3 | ITEM-### | 1 | 상품불량 | 20260735 | 처리완료 | -5 |


## 13. 3-2. 반품사유가 NULL이거나 빈 값인 데이터 조회

- 검출 건수: **1건**

```sql
SELECT *
FROM returns
WHERE return_reason IS NULL
   OR return_reason = ''
```

| return_id | outbound_id | item_code | return_quantity | return_reason | return_date | process_status |
| --- | --- | --- | --- | --- | --- | --- |
| 4 | 2 | ITEM-002 | 1 |  | 2026-07-06 | 처리완료 |


## 14. 3-3. 처리상태가 NULL인 데이터 조회

- 검출 건수: **1건**

```sql
SELECT *
FROM returns
WHERE process_status IS NULL
```

| return_id | outbound_id | item_code | return_quantity | return_reason | return_date | process_status |
| --- | --- | --- | --- | --- | --- | --- |
| 6 | 4 | ITEM-004 | 1 | 오배송 | 2026-07-06 | NULL |


## 15. 3-4. 품목코드 형식이 깨진 데이터 조회

- 검출 건수: **1건**

```sql
SELECT *
FROM returns
WHERE item_code NOT GLOB 'ITEM-[0-9][0-9][0-9]'
```

| return_id | outbound_id | item_code | return_quantity | return_reason | return_date | process_status |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | 3 | ITEM-### | 1 | 상품불량 | 20260735 | 처리완료 |


## 16. 3-5. 반품일자 형식 오류 조회

- 검출 건수: **1건**

```sql
SELECT *
FROM returns
WHERE LENGTH(return_date) != 10
   OR return_date NOT GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'
   OR CAST(SUBSTR(return_date, 6, 2) AS INTEGER) NOT BETWEEN 1 AND 12
   OR CAST(SUBSTR(return_date, 9, 2) AS INTEGER) NOT BETWEEN 1 AND 31
```

| return_id | outbound_id | item_code | return_quantity | return_reason | return_date | process_status |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | 3 | ITEM-### | 1 | 상품불량 | 20260735 | 처리완료 |


## 17. 4-1. 품목별 총 입고수량 조회

- 검출 건수: **4건**

```sql
SELECT item_code, SUM(quantity) AS total_inbound_quantity
FROM inbound
WHERE quantity > 0
GROUP BY item_code
```

| item_code | total_inbound_quantity |
| --- | --- |
| ITEM-001 | 20 |
| ITEM-002 | 10 |
| ITEM-003 | 15 |
| ITEM-005 | 5 |


## 18. 4-2. 품목별 총 출고수량 조회

- 검출 건수: **3건**

```sql
SELECT item_code, SUM(quantity) AS total_outbound_quantity
FROM outbound
WHERE quantity > 0
GROUP BY item_code
```

| item_code | total_outbound_quantity |
| --- | --- |
| ITEM-001 | 15 |
| ITEM-002 | 5 |
| ITEM-004 | 2 |


## 19. 4-3. 품목별 총 반품수량 조회

- 검출 건수: **4건**

```sql
SELECT item_code, SUM(return_quantity) AS total_return_quantity
FROM returns
WHERE return_quantity > 0
GROUP BY item_code
```

| item_code | total_return_quantity |
| --- | --- |
| ITEM-### | 1 |
| ITEM-001 | 12 |
| ITEM-002 | 2 |
| ITEM-004 | 1 |


## 20. 4-4. 품목별 입고/출고/반품 흐름 요약

- 검출 건수: **4건**

```sql
SELECT
    inv.item_code,
    inv.item_name,
    inv.warehouse_name,
    inv.quantity AS current_stock,
    IFNULL(in_sum.total_inbound_quantity, 0) AS total_inbound_quantity,
    IFNULL(out_sum.total_outbound_quantity, 0) AS total_outbound_quantity,
    IFNULL(ret_sum.total_return_quantity, 0) AS total_return_quantity
FROM inventory inv
LEFT JOIN (
    SELECT item_code, warehouse_name, SUM(quantity) AS total_inbound_quantity
    FROM inbound
    WHERE quantity > 0
    GROUP BY item_code, warehouse_name
) in_sum
ON inv.item_code = in_sum.item_code
AND inv.warehouse_name = in_sum.warehouse_name
LEFT JOIN (
    SELECT item_code, warehouse_name, SUM(quantity) AS total_outbound_quantity
    FROM outbound
    WHERE quantity > 0
    GROUP BY item_code, warehouse_name
) out_sum
ON inv.item_code = out_sum.item_code
AND inv.warehouse_name = out_sum.warehouse_name
LEFT JOIN (
    SELECT item_code, SUM(return_quantity) AS total_return_quantity
    FROM returns
    WHERE return_quantity > 0
    GROUP BY item_code
) ret_sum
ON inv.item_code = ret_sum.item_code
```

| item_code | item_name | warehouse_name | current_stock | total_inbound_quantity | total_outbound_quantity | total_return_quantity |
| --- | --- | --- | --- | --- | --- | --- |
| ITEM-001 | 무선마우스 | Ansan-A | 100 | 20 | 15 | 12 |
| ITEM-002 | 블루투스키보드 | Ansan-A | 50 | 10 | 5 | 2 |
| ITEM-003 | USB허브 | Eumseong-A | 80 | 0 | 0 | 0 |
| ITEM-004 | 노트북거치대 | Icheon-A | 30 | 0 | 2 | 1 |

