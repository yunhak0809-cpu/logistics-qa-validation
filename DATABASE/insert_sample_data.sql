-- 창고 마스터 데이터
INSERT INTO warehouses (warehouse_id, warehouse_name) VALUES
(1, 'Ansan-A'),
(2, 'Ansan-B'),
(3, 'Eumseong-A'),
(4, 'Icheon-A');

-- 배송사 마스터 데이터
INSERT INTO carriers (carrier_id, carrier_name) VALUES
(1, 'CJ대한통운'),
(2, '한진택배'),
(3, '롯데택배'),
(4, '로젠택배');

-- 초기 재고 데이터
INSERT INTO inventory (item_code, item_name, warehouse_name, quantity) VALUES
('ITEM-001', '무선마우스', 'Ansan-A', 100),
('ITEM-002', '블루투스키보드', 'Ansan-A', 50),
('ITEM-003', 'USB허브', 'Eumseong-A', 80),
('ITEM-004', '노트북거치대', 'Icheon-A', 30);

-- 입고 데이터: 정상 + 오류
INSERT INTO inbound (
    inbound_id,
    item_code,
    item_name,
    warehouse_name,
    quantity,
    inbound_date,
    inbound_status
) VALUES
(1, 'ITEM-001', '무선마우스', 'Ansan-A', 20, '2026-07-04', '입고완료'),
(2, 'ITEM-002', '블루투스키보드', 'Ansan-A', 10, '2026-07-04', '입고완료'),

-- 오류 케이스
(3, 'ITEM-003', 'USB허브', 'Fake-Warehouse', 15, '2026-07-04', '입고완료'),
(4, 'ITEM-004', '노트북거치대', 'Icheon-A', 0, '2026-07-04', '입고완료'),
(5, 'ITEM-005', '이어폰@@@', 'Ansan-B', 5, '2026-99-99', '입고완료'),
(6, 'ITEM-006', '웹캠', 'Eumseong-A', -3, '2026-07-04', NULL);

-- 출고 데이터: 정상 + 오류
INSERT INTO outbound (
    outbound_id,
    item_code,
    warehouse_name,
    quantity,
    carrier_name,
    tracking_number,
    outbound_date,
    outbound_status
) VALUES
(1, 'ITEM-001', 'Ansan-A', 5, 'CJ대한통운', 'CJ123456789', '2026-07-05', '출고완료'),
(2, 'ITEM-002', 'Ansan-A', 3, '한진택배', 'HJ123456789', '2026-07-05', '출고완료'),

-- 오류 케이스
(3, 'ITEM-003', 'Eumseong-A', -5, 'CJ대한통운', 'CJ999999999', '2026-07-05', '출고완료'),
(4, 'ITEM-004', 'Icheon-A', 2, '가짜택배', 'FAKE12345', '2026-07-05', '출고완료'),
(5, 'ITEM-001', 'Ansan-A', 10, '롯데택배', '', '2026-07-05', '출고완료'),
(6, 'ITEM-002', 'Ansan-A', 2, '로젠택배', 'RZ123456789', '2026-13-40', '완료완료');

-- 반품 데이터: 정상 + 오류
INSERT INTO returns (
    return_id,
    outbound_id,
    item_code,
    return_quantity,
    return_reason,
    return_date,
    process_status
) VALUES
(1, 1, 'ITEM-001', 2, '단순변심', '2026-07-06', '처리완료'),
(2, 2, 'ITEM-002', 1, '상품불량', '2026-07-06', '처리완료'),

-- 오류 케이스
(3, 1, 'ITEM-001', 10, '단순변심', '2026-07-06', '처리완료'),
(4, 2, 'ITEM-002', 1, '', '2026-07-06', '처리완료'),
(5, 3, 'ITEM-###', 1, '상품불량', '20260735', '처리완료'),
(6, 4, 'ITEM-004', 1, '오배송', '2026-07-06', NULL);