from pathlib import Path
import sqlite3


BASE_DIR = Path(__file__).resolve().parent.parent

DATABASE_DIR = BASE_DIR / "database"
DB_PATH = DATABASE_DIR / "logistics_qa.db"

SCHEMA_PATH = DATABASE_DIR / "schema.sql"
SAMPLE_DATA_PATH = DATABASE_DIR / "insert_sample_data.sql"


def read_sql_file(file_path: Path) -> str:
    """SQL 파일 내용을 읽어서 문자열로 반환한다."""
    if not file_path.exists():
        raise FileNotFoundError(f"SQL 파일을 찾을 수 없습니다: {file_path}")

    return file_path.read_text(encoding="utf-8")


def setup_database() -> None:
    """SQLite DB 파일을 생성하고 테이블 및 샘플 데이터를 구성한다."""

    # 기존 DB가 있으면 삭제 후 새로 생성
    if DB_PATH.exists():
        DB_PATH.unlink()
        print(f"기존 DB 삭제: {DB_PATH}")

    schema_sql = read_sql_file(SCHEMA_PATH)
    sample_data_sql = read_sql_file(SAMPLE_DATA_PATH)

    connection = sqlite3.connect(DB_PATH)

    try:
        cursor = connection.cursor()

        print("테이블 생성 중...")
        cursor.executescript(schema_sql)

        print("샘플 데이터 입력 중...")
        cursor.executescript(sample_data_sql)

        connection.commit()
        print(f"DB 생성 완료: {DB_PATH}")

    except sqlite3.Error as error:
        connection.rollback()
        print("DB 생성 중 오류가 발생했습니다.")
        print(error)

    finally:
        connection.close()


if __name__ == "__main__":
    setup_database()