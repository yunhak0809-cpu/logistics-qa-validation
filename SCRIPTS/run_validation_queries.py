from pathlib import Path
from datetime import datetime
import sqlite3


BASE_DIR = Path(__file__).resolve().parent.parent

DATABASE_DIR = BASE_DIR / "database"
REPORTS_DIR = BASE_DIR / "reports"

DB_PATH = DATABASE_DIR / "logistics_qa.db"
QUERIES_PATH = DATABASE_DIR / "validation_queries.sql"
REPORT_PATH = REPORTS_DIR / "sql_validation_result.md"


def parse_sql_queries(sql_file_path: Path) -> list[dict]:
    """
    validation_queries.sql 파일을 읽고,
    주석 제목과 SELECT 쿼리를 분리한다.
    """
    if not sql_file_path.exists():
        raise FileNotFoundError(f"SQL 파일을 찾을 수 없습니다: {sql_file_path}")

    queries = []
    pending_comments = []
    sql_lines = []

    lines = sql_file_path.read_text(encoding="utf-8").splitlines()

    for line in lines:
        stripped = line.strip()

        if not stripped:
            continue

        if stripped.startswith("--"):
            comment = stripped.replace("--", "", 1).strip()

            # 구분선 주석은 제외
            if comment and not comment.startswith("="):
                pending_comments.append(comment)

            continue

        sql_lines.append(line)

        if stripped.endswith(";"):
            sql = "\n".join(sql_lines).strip().rstrip(";")

            title = pending_comments[-1] if pending_comments else "Untitled Query"

            queries.append(
                {
                    "title": title,
                    "sql": sql,
                }
            )

            sql_lines = []
            pending_comments = []

    return queries


def rows_to_markdown_table(rows: list[sqlite3.Row]) -> str:
    """
    SQLite 조회 결과를 Markdown 테이블 문자열로 변환한다.
    """
    if not rows:
        return "검출된 데이터가 없습니다.\n"

    columns = rows[0].keys()

    header = "| " + " | ".join(columns) + " |"
    separator = "| " + " | ".join(["---"] * len(columns)) + " |"

    table_rows = []

    for row in rows:
        values = []
        for column in columns:
            value = row[column]

            if value is None:
                value = "NULL"

            value = str(value).replace("|", "\\|")
            values.append(value)

        table_rows.append("| " + " | ".join(values) + " |")

    return "\n".join([header, separator] + table_rows) + "\n"


def run_validation_queries() -> None:
    """
    SQL 검증 쿼리를 실행하고 결과를 Markdown 리포트로 저장한다.
    """
    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"DB 파일을 찾을 수 없습니다: {DB_PATH}\n"
            "먼저 python scripts/setup_database.py 를 실행하세요."
        )

    REPORTS_DIR.mkdir(exist_ok=True)

    queries = parse_sql_queries(QUERIES_PATH)

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    report_lines = []
    report_lines.append("# SQL Validation Result")
    report_lines.append("")
    report_lines.append(f"- Generated At: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report_lines.append(f"- Database: `{DB_PATH.name}`")
    report_lines.append(f"- Query File: `{QUERIES_PATH.name}`")
    report_lines.append("")

    print("SQL 검증 쿼리 실행 시작")

    try:
        cursor = connection.cursor()

        for index, query_info in enumerate(queries, start=1):
            title = query_info["title"]
            sql = query_info["sql"]

            cursor.execute(sql)
            rows = cursor.fetchall()

            print(f"[{index}] {title} - 검출 {len(rows)}건")

            report_lines.append(f"## {index}. {title}")
            report_lines.append("")
            report_lines.append(f"- 검출 건수: **{len(rows)}건**")
            report_lines.append("")
            report_lines.append("```sql")
            report_lines.append(sql)
            report_lines.append("```")
            report_lines.append("")
            report_lines.append(rows_to_markdown_table(rows))
            report_lines.append("")

        REPORT_PATH.write_text("\n".join(report_lines), encoding="utf-8")

        print("")
        print(f"SQL 검증 완료: {REPORT_PATH}")

    finally:
        connection.close()


if __name__ == "__main__":
    run_validation_queries()