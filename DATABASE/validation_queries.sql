-- =========================================================
-- validation_queries.sql
-- 물류 WMS/RMA 데이터 오류 검증 SQL
-- =========================================================


-- =========================================================
-- 1. 입고 데이터 검증
-- =========================================================

-- 1-1. 입고수량이 0 이하인 데이터 조회
SELECT *
FROM inbound
WHERE quantity <= 0;


-- 1-2. 존재하지 않는 창고명 조회
SELECT i.*
FROM inbound i
LEFT JOIN warehouses w
ON i.warehouse_name = w.warehouse_name
WHERE w.warehouse_name IS NULL;


-- 1-3. 입고상태가 NULL인 데이터 조회
SELECT *
FROM inbound
WHERE inbound_status IS NULL;


-- 1-4. 품목명에 특수문자 @가 포함된 데이터 조회
SELECT *
FROM inbound
WHERE item_name LIKE '%@%';


-- 1-5. 입고일자 형식 오류 조회
SELECT *
FROM inbound
WHERE LENGTH(inbound_date) != 10
   OR inbound_date NOT GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'
   OR CAST(SUBSTR(inbound_date, 6, 2) AS INTEGER) NOT BETWEEN 1 AND 12
   OR CAST(SUBSTR(inbound_date, 9, 2) AS INTEGER) NOT BETWEEN 1 AND 31;



-- =========================================================
-- 2. 출고 데이터 검증
-- =========================================================

-- 2-1. 출고수량이 0 이하인 데이터 조회
SELECT *
FROM outbound
WHERE quantity <= 0;


-- 2-2. 송장번호가 NULL이거나 빈 값인 데이터 조회
SELECT *
FROM outbound
WHERE tracking_number IS NULL
   OR tracking_number = '';


-- 2-3. 존재하지 않는 배송사 조회
SELECT o.*
FROM outbound o
LEFT JOIN carriers c
ON o.carrier_name = c.carrier_name
WHERE c.carrier_name IS NULL;


-- 2-4. 허용되지 않은 출고상태 조회
SELECT *
FROM outbound
WHERE outbound_status NOT IN ('출고대기', '출고완료', '출고취소');


-- 2-5. 출고일자 형식 오류 조회
SELECT *
FROM outbound
WHERE LENGTH(outbound_date) != 10
   OR outbound_date NOT GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'
   OR CAST(SUBSTR(outbound_date, 6, 2) AS INTEGER) NOT BETWEEN 1 AND 12
   OR CAST(SUBSTR(outbound_date, 9, 2) AS INTEGER) NOT BETWEEN 1 AND 31;


-- 2-6. 현재 재고보다 많은 수량을 출고하려는 데이터 조회
SELECT o.*, inv.quantity AS current_stock
FROM outbound o
JOIN inventory inv
ON o.item_code = inv.item_code
AND o.warehouse_name = inv.warehouse_name
WHERE o.quantity > inv.quantity;



-- =========================================================
-- 3. 반품 데이터 검증
-- =========================================================

-- 3-1. 반품수량이 출고수량보다 큰 데이터 조회
SELECT r.*, o.quantity AS outbound_quantity
FROM returns r
JOIN outbound o
ON r.outbound_id = o.outbound_id
WHERE r.return_quantity > o.quantity;


-- 3-2. 반품사유가 NULL이거나 빈 값인 데이터 조회
SELECT *
FROM returns
WHERE return_reason IS NULL
   OR return_reason = '';


-- 3-3. 처리상태가 NULL인 데이터 조회
SELECT *
FROM returns
WHERE process_status IS NULL;


-- 3-4. 품목코드 형식이 깨진 데이터 조회
SELECT *
FROM returns
WHERE item_code NOT GLOB 'ITEM-[0-9][0-9][0-9]';


-- 3-5. 반품일자 형식 오류 조회
SELECT *
FROM returns
WHERE LENGTH(return_date) != 10
   OR return_date NOT GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'
   OR CAST(SUBSTR(return_date, 6, 2) AS INTEGER) NOT BETWEEN 1 AND 12
   OR CAST(SUBSTR(return_date, 9, 2) AS INTEGER) NOT BETWEEN 1 AND 31;



-- =========================================================
-- 4. 재고 정합성 검증
-- =========================================================

-- 4-1. 품목별 총 입고수량 조회
SELECT item_code, SUM(quantity) AS total_inbound_quantity
FROM inbound
WHERE quantity > 0
GROUP BY item_code;


-- 4-2. 품목별 총 출고수량 조회
SELECT item_code, SUM(quantity) AS total_outbound_quantity
FROM outbound
WHERE quantity > 0
GROUP BY item_code;


-- 4-3. 품목별 총 반품수량 조회
SELECT item_code, SUM(return_quantity) AS total_return_quantity
FROM returns
WHERE return_quantity > 0
GROUP BY item_code;


-- 4-4. 품목별 입고/출고/반품 흐름 요약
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
ON inv.item_code = ret_sum.item_code;