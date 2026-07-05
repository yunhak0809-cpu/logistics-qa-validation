import pytest
from fastapi.testclient import TestClient

from api.main import app
from scripts.setup_database import setup_database


client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_database():
    """
    각 테스트 실행 전에 DB를 초기화한다.
    테스트 간 데이터 영향이 생기지 않도록 한다.
    """
    setup_database()


def test_health_check():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_get_inventory_success():
    response = client.get("/inventory")

    assert response.status_code == 200

    data = response.json()

    assert data["result"] == "success"
    assert data["count"] > 0
    assert isinstance(data["data"], list)


def test_create_inbound_success():
    payload = {
        "item_code": "ITEM-007",
        "item_name": "무선충전기",
        "warehouse_name": "Ansan-A",
        "quantity": 10,
        "inbound_date": "2026-07-07",
        "inbound_status": "입고완료"
    }

    response = client.post("/inbound", json=payload)

    assert response.status_code == 200

    data = response.json()

    assert data["result"] == "success"
    assert data["message"] == "입고 등록 성공"


def test_create_inbound_invalid_warehouse_fail():
    payload = {
        "item_code": "ITEM-007",
        "item_name": "무선충전기",
        "warehouse_name": "Fake-Warehouse",
        "quantity": 10,
        "inbound_date": "2026-07-07",
        "inbound_status": "입고완료"
    }

    response = client.post("/inbound", json=payload)

    assert response.status_code == 400
    assert "등록되지 않은 창고명입니다." in response.text


def test_create_outbound_negative_quantity_fail():
    payload = {
        "item_code": "ITEM-001",
        "warehouse_name": "Ansan-A",
        "quantity": -5,
        "carrier_name": "CJ대한통운",
        "tracking_number": "CJ123456789",
        "outbound_date": "2026-07-07",
        "outbound_status": "출고완료"
    }

    response = client.post("/outbound", json=payload)

    assert response.status_code == 400
    assert "출고수량은 1 이상의 정수여야 합니다." in response.text


def test_create_outbound_invalid_carrier_fail():
    payload = {
        "item_code": "ITEM-001",
        "warehouse_name": "Ansan-A",
        "quantity": 5,
        "carrier_name": "가짜택배",
        "tracking_number": "FAKE123456",
        "outbound_date": "2026-07-07",
        "outbound_status": "출고완료"
    }

    response = client.post("/outbound", json=payload)

    assert response.status_code == 400
    assert "등록되지 않은 배송사입니다." in response.text


def test_create_outbound_over_stock_fail():
    payload = {
        "item_code": "ITEM-001",
        "warehouse_name": "Ansan-A",
        "quantity": 9999,
        "carrier_name": "CJ대한통운",
        "tracking_number": "CJ123456789",
        "outbound_date": "2026-07-07",
        "outbound_status": "출고완료"
    }

    response = client.post("/outbound", json=payload)

    assert response.status_code == 400
    assert "현재 재고보다 많은 수량을 출고할 수 없습니다." in response.text


def test_create_return_success():
    payload = {
        "outbound_id": 1,
        "item_code": "ITEM-001",
        "return_quantity": 1,
        "return_reason": "단순변심",
        "return_date": "2026-07-07",
        "process_status": "처리완료"
    }

    response = client.post("/returns", json=payload)

    assert response.status_code == 200

    data = response.json()

    assert data["result"] == "success"
    assert data["message"] == "반품 등록 성공"


def test_create_return_over_quantity_fail():
    payload = {
        "outbound_id": 1,
        "item_code": "ITEM-001",
        "return_quantity": 999,
        "return_reason": "단순변심",
        "return_date": "2026-07-07",
        "process_status": "처리완료"
    }

    response = client.post("/returns", json=payload)

    assert response.status_code == 400
    assert "반품수량은 출고수량을 초과할 수 없습니다." in response.text


def test_create_return_invalid_item_code_fail():
    payload = {
        "outbound_id": 1,
        "item_code": "ITEM-###",
        "return_quantity": 1,
        "return_reason": "상품불량",
        "return_date": "2026-07-07",
        "process_status": "처리완료"
    }

    response = client.post("/returns", json=payload)

    assert response.status_code == 400
    assert "품목코드 형식이 올바르지 않습니다." in response.text