from fastmcp import FastMCP
import psycopg2

DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "studentdb",
    "user": "admin",
    "password": "admin123",
}

def get_connection():
    return psycopg2.connect(**DB_CONFIG)

mcp = FastMCP("Student Database MCP Server")

@mcp.tool()
def get_all_students() -> list[dict]:
    """Fetch all students from the database."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, name, age, grade, marks, subject FROM students ORDER BY id;")
    rows = cur.fetchall()
    conn.close()
    columns = ["id", "name", "age", "grade", "marks", "subject"]
    return [dict(zip(columns, row)) for row in rows]

@mcp.tool()
def search_student_by_name(name: str) -> list[dict]:
    """Search students by name (partial match)."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT id, name, age, grade, marks, subject FROM students WHERE LOWER(name) LIKE LOWER(%s);",
        (f"%{name}%",)
    )
    rows = cur.fetchall()
    conn.close()
    columns = ["id", "name", "age", "grade", "marks", "subject"]
    return [dict(zip(columns, row)) for row in rows]

@mcp.tool()
def get_student_marks(name: str) -> list[dict]:
    """Get marks and grade of a student by name."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT name, subject, marks, grade FROM students WHERE LOWER(name) LIKE LOWER(%s);",
        (f"%{name}%",)
    )
    rows = cur.fetchall()
    conn.close()
    columns = ["name", "subject", "marks", "grade"]
    return [dict(zip(columns, row)) for row in rows]

@mcp.tool()
def get_top_students(limit: int = 3) -> list[dict]:
    """Return top N students by marks."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT id, name, age, grade, marks, subject FROM students ORDER BY marks DESC LIMIT %s;",
        (limit,)
    )
    rows = cur.fetchall()
    conn.close()
    columns = ["id", "name", "age", "grade", "marks", "subject"]
    return [dict(zip(columns, row)) for row in rows]

if __name__ == "__main__":
    print("Starting Student MCP Server on http://localhost:8000 ...")
    mcp.run(transport="streamable-http", host="0.0.0.0", port=8000)