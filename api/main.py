from pathlib import Path
from datetime import datetime
import re
import sqlite3

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "logistics_qa.db"

app = FastAPI(title="Logistics QA Validation API")


ALLOWED_INBOUND_STATUS = {"입고대기", "입고완료", "입고취소"}
ALLOWED_OUTBOUND_STATUS = {"출고대기", "출고완료", "출고취소"}
ALLOWED_RETURN_STATUS = {"접수완료", "처리중", "처리완료", "반품취소"}


class InboundRequest(BaseModel):
    item_code: str
    item_name: str
    warehouse_name: str
    quantity: int
    inbound_date: str
    inbound_status: str | None = None


class OutboundRequest(BaseModel):
    item_code: str
    warehouse_name: str
    quantity: int
    carrier_name: str | None = None
    tracking_number: str | None = None
    outbound_date: str
    outbound_status: str | None = None


class ReturnRequest(BaseModel):
    outbound_id: int
    item_code: str
    return_quantity: int
    return_reason: str | None = None
    return_date: str
    process_status: str | None = None


def get_connection():
    if not DB_PATH.exists():
        raise FileNotFoundError(
            "DB 파일이 없습니다. 먼저 python scripts/setup_database.py 를 실행하세요."
        )

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def is_valid_date(date_text: str) -> bool:
    try:
        datetime.strptime(date_text, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def get_next_id(cursor: sqlite3.Cursor, table_name: str, id_column: str) -> int:
    cursor.execute(f"SELECT IFNULL(MAX({id_column}), 0) + 1 AS next_id FROM {table_name}")
    return cursor.fetchone()["next_id"]


def warehouse_exists(cursor: sqlite3.Cursor, warehouse_name: str) -> bool:
    cursor.execute(
        "SELECT 1 FROM warehouses WHERE warehouse_name = ?",
        (warehouse_name,),
    )
    return cursor.fetchone() is not None


def carrier_exists(cursor: sqlite3.Cursor, carrier_name: str) -> bool:
    cursor.execute(
        "SELECT 1 FROM carriers WHERE carrier_name = ?",
        (carrier_name,),
    )
    return cursor.fetchone() is not None


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.get("/inventory")
def get_inventory():
    connection = get_connection()

    try:
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM inventory ORDER BY item_code")
        rows = cursor.fetchall()

        return {
            "result": "success",
            "count": len(rows),
            "data": [dict(row) for row in rows],
        }

    finally:
        connection.close()


@app.post("/inbound")
def create_inbound(payload: InboundRequest):
    errors = []

    connection = get_connection()

    try:
        cursor = connection.cursor()

        if not is_valid_date(payload.inbound_date):
            errors.append("입고일자는 YYYY-MM-DD 형식이어야 합니다.")

        if not warehouse_exists(cursor, payload.warehouse_name):
            errors.append("등록되지 않은 창고명입니다.")

        if payload.quantity <= 0:
            errors.append("입고수량은 1 이상의 정수여야 합니다.")

        if re.search(r"[@#$%^&*]", payload.item_name):
            errors.append("품목명에 허용되지 않은 특수문자가 포함되어 있습니다.")

        if payload.inbound_status is None or payload.inbound_status == "":
            errors.append("입고상태는 필수값입니다.")
        elif payload.inbound_status not in ALLOWED_INBOUND_STATUS:
            errors.append("허용되지 않은 입고상태입니다.")

        if errors:
            raise HTTPException(status_code=400, detail=errors)

        inbound_id = get_next_id(cursor, "inbound", "inbound_id")

        cursor.execute(
            """
            INSERT INTO inbound (
                inbound_id,
                item_code,
                item_name,
                warehouse_name,
                quantity,
                inbound_date,
                inbound_status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                inbound_id,
                payload.item_code,
                payload.item_name,
                payload.warehouse_name,
                payload.quantity,
                payload.inbound_date,
                payload.inbound_status,
            ),
        )

        cursor.execute(
            """
            SELECT *
            FROM inventory
            WHERE item_code = ?
              AND warehouse_name = ?
            """,
            (payload.item_code, payload.warehouse_name),
        )
        inventory_row = cursor.fetchone()

        if inventory_row:
            cursor.execute(
                """
                UPDATE inventory
                SET quantity = quantity + ?
                WHERE item_code = ?
                  AND warehouse_name = ?
                """,
                (payload.quantity, payload.item_code, payload.warehouse_name),
            )
        else:
            cursor.execute(
                """
                INSERT INTO inventory (
                    item_code,
                    item_name,
                    warehouse_name,
                    quantity
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    payload.item_code,
                    payload.item_name,
                    payload.warehouse_name,
                    payload.quantity,
                ),
            )

        connection.commit()

        return {
            "result": "success",
            "message": "입고 등록 성공",
            "inbound_id": inbound_id,
        }

    except HTTPException:
        raise

    except sqlite3.Error as error:
        connection.rollback()
        raise HTTPException(status_code=500, detail=str(error))

    finally:
        connection.close()


@app.post("/outbound")
def create_outbound(payload: OutboundRequest):
    errors = []

    connection = get_connection()

    try:
        cursor = connection.cursor()

        if not is_valid_date(payload.outbound_date):
            errors.append("출고일자는 YYYY-MM-DD 형식이어야 합니다.")

        if not warehouse_exists(cursor, payload.warehouse_name):
            errors.append("등록되지 않은 창고명입니다.")

        if payload.quantity <= 0:
            errors.append("출고수량은 1 이상의 정수여야 합니다.")

        if payload.carrier_name is None or payload.carrier_name == "":
            errors.append("배송사는 필수값입니다.")
        elif not carrier_exists(cursor, payload.carrier_name):
            errors.append("등록되지 않은 배송사입니다.")

        if payload.tracking_number is None or payload.tracking_number == "":
            errors.append("송장번호는 필수값입니다.")

        if payload.outbound_status is None or payload.outbound_status == "":
            errors.append("출고상태는 필수값입니다.")
        elif payload.outbound_status not in ALLOWED_OUTBOUND_STATUS:
            errors.append("허용되지 않은 출고상태입니다.")

        cursor.execute(
            """
            SELECT quantity
            FROM inventory
            WHERE item_code = ?
              AND warehouse_name = ?
            """,
            (payload.item_code, payload.warehouse_name),
        )
        inventory_row = cursor.fetchone()

        if inventory_row is None:
            errors.append("해당 품목의 재고가 존재하지 않습니다.")
        elif payload.quantity > inventory_row["quantity"]:
            errors.append("현재 재고보다 많은 수량을 출고할 수 없습니다.")

        if errors:
            raise HTTPException(status_code=400, detail=errors)

        outbound_id = get_next_id(cursor, "outbound", "outbound_id")

        cursor.execute(
            """
            INSERT INTO outbound (
                outbound_id,
                item_code,
                warehouse_name,
                quantity,
                carrier_name,
                tracking_number,
                outbound_date,
                outbound_status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                outbound_id,
                payload.item_code,
                payload.warehouse_name,
                payload.quantity,
                payload.carrier_name,
                payload.tracking_number,
                payload.outbound_date,
                payload.outbound_status,
            ),
        )

        cursor.execute(
            """
            UPDATE inventory
            SET quantity = quantity - ?
            WHERE item_code = ?
              AND warehouse_name = ?
            """,
            (payload.quantity, payload.item_code, payload.warehouse_name),
        )

        connection.commit()

        return {
            "result": "success",
            "message": "출고 등록 성공",
            "outbound_id": outbound_id,
        }

    except HTTPException:
        raise

    except sqlite3.Error as error:
        connection.rollback()
        raise HTTPException(status_code=500, detail=str(error))

    finally:
        connection.close()


@app.post("/returns")
def create_return(payload: ReturnRequest):
    errors = []

    connection = get_connection()

    try:
        cursor = connection.cursor()

        if not is_valid_date(payload.return_date):
            errors.append("반품일자는 YYYY-MM-DD 형식이어야 합니다.")

        if payload.return_quantity <= 0:
            errors.append("반품수량은 1 이상의 정수여야 합니다.")

        if payload.return_reason is None or payload.return_reason == "":
            errors.append("반품사유는 필수값입니다.")

        if payload.process_status is None or payload.process_status == "":
            errors.append("처리상태는 필수값입니다.")
        elif payload.process_status not in ALLOWED_RETURN_STATUS:
            errors.append("허용되지 않은 처리상태입니다.")

        if not re.fullmatch(r"ITEM-[0-9]{3}", payload.item_code):
            errors.append("품목코드 형식이 올바르지 않습니다.")

        cursor.execute(
            """
            SELECT *
            FROM outbound
            WHERE outbound_id = ?
            """,
            (payload.outbound_id,),
        )
        outbound_row = cursor.fetchone()

        if outbound_row is None:
            errors.append("대상 출고 데이터가 존재하지 않습니다.")
        else:
            if payload.item_code != outbound_row["item_code"]:
                errors.append("반품 품목코드가 출고 품목코드와 일치하지 않습니다.")

            if payload.return_quantity > outbound_row["quantity"]:
                errors.append("반품수량은 출고수량을 초과할 수 없습니다.")

        if errors:
            raise HTTPException(status_code=400, detail=errors)

        return_id = get_next_id(cursor, "returns", "return_id")

        cursor.execute(
            """
            INSERT INTO returns (
                return_id,
                outbound_id,
                item_code,
                return_quantity,
                return_reason,
                return_date,
                process_status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                return_id,
                payload.outbound_id,
                payload.item_code,
                payload.return_quantity,
                payload.return_reason,
                payload.return_date,
                payload.process_status,
            ),
        )

        cursor.execute(
            """
            UPDATE inventory
            SET quantity = quantity + ?
            WHERE item_code = ?
              AND warehouse_name = ?
            """,
            (
                payload.return_quantity,
                outbound_row["item_code"],
                outbound_row["warehouse_name"],
            ),
        )

        connection.commit()

        return {
            "result": "success",
            "message": "반품 등록 성공",
            "return_id": return_id,
        }

    except HTTPException:
        raise

    except sqlite3.Error as error:
        connection.rollback()
        raise HTTPException(status_code=500, detail=str(error))

    finally:
        connection.close()