# 🎓 Student Management AI Chatbot
### Built with Docker · PostgreSQL · FastMCP · Google Gemini · Flask · HTML/CSS

---

## 📌 What We Built

A full-stack AI-powered student management chatbot where:
- A **PostgreSQL database** running inside **Docker** stores student records
- **FastMCP** exposes database operations as AI-callable tools
- **Google Gemini AI** understands natural language and decides which tool to call
- A **Flask API** connects the AI backend to the browser
- A clean **HTML/CSS frontend** lets you chat from the browser

This project demonstrates a real **AI Agent architecture** — the LLM doesn't just answer questions, it actively calls external tools and retrieves live data from a database.

---

## 🏗️ Project Architecture

```
Browser (index.html)
        ↓  HTTP
Flask API (app.py · port 5000)
        ↓  Gemini Function Calling
Google Gemini AI (gemini-2.5-flash)
        ↓  FastMCP Client
FastMCP Server (mcp_server.py · port 8000)
        ↓  SQL via psycopg2
PostgreSQL Database (Docker · port 5432)
```

### How a query flows through the system

1. User types "Get marks of Rahul" in the browser
2. Browser sends it to Flask API (`app.py`)
3. Flask passes it to Gemini AI
4. Gemini decides to call the `get_student_marks` MCP tool
5. Flask calls FastMCP server with that tool name
6. FastMCP runs a SELECT query on PostgreSQL
7. Result flows back up to Gemini
8. Gemini writes a friendly natural-language answer
9. Browser displays the answer

---

## 📁 Project Structure

```
student-mcp-chatbot/
├── mcp_server.py     # FastMCP server — exposes DB as AI tools
├── app.py            # Flask API — bridge between browser and AI
├── chatbot.py        # Terminal chatbot (alternative to browser)
├── index.html        # Browser frontend
└── README.md         # This file
```

---

## 🗄️ Database Schema

```sql
CREATE TABLE students (
    id      SERIAL PRIMARY KEY,
    name    VARCHAR(100),
    age     INT,
    grade   VARCHAR(10),
    marks   INT,
    subject VARCHAR(100)
);
```

### Sample Data

| Name   | Age | Grade | Marks | Subject          |
|--------|-----|-------|-------|------------------|
| Pranav | 20  | A     | 92    | Mathematics      |
| Rahul  | 21  | B     | 75    | Physics          |
| Sneha  | 19  | A+    | 97    | Computer Science |
| Amit   | 22  | C     | 60    | Chemistry        |
| Priya  | 20  | A     | 88    | Biology          |
| Rohan  | 21  | B+    | 81    | Mathematics      |
| Anjali | 19  | A     | 90    | English          |
| Karan  | 22  | B     | 74    | Physics          |

---

## 🔧 MCP Tools Created

| Tool Name | Description |
|---|---|
| `get_all_students` | Fetches all student records |
| `search_student_by_name` | Searches by partial name match |
| `get_student_marks` | Returns marks and grade of a student |
| `get_top_students` | Returns top N students by marks |

---

## 🚀 How to Run (Every Time)

### Step 1 — Start Docker container (required for both cases)
Open PowerShell:
```bash
docker start student-db
```

### Step 2 — Start MCP Server (required for both cases)
Open Terminal 1:
```bash
cd Desktop\student-mcp-chatbot
python mcp_server.py
```
Wait for:
```
Application startup complete.
```
Keep this terminal open.

---

### ▶ Case 1 — Chat in the Terminal

Open Terminal 2:
```bash
cd Desktop\student-mcp-chatbot
python chatbot.py
```
You will see:
```
=======================================================
  Student Management Chatbot  (type 'exit' to quit)
=======================================================
You:
```
Type your questions directly in the terminal. Type `exit` to quit.

---

### ▶ Case 2 — Chat in the Browser (HTML Frontend)

Open Terminal 2:
```bash
cd Desktop\student-mcp-chatbot
python app.py
```
Wait for:
```
Starting Flask API on http://localhost:5000 ...
```

Then double-click `index.html` in your project folder — it opens in the browser automatically. Use the chat interface from there.

---

## 💬 Example Queries to Try

```
Show all students
Search student Pranav
Get marks of Rahul
Who are the top 3 students?
What is machine learning?
```

---

## 🛑 How to Shut Down

Close the browser tab, then in PowerShell:
```bash
docker stop student-db
```
Close both terminals.

---

## 🧰 Tech Stack

| Technology | Purpose |
|---|---|
| Docker | Runs PostgreSQL in an isolated container |
| PostgreSQL | Stores student data |
| psycopg2 | Python driver to connect to PostgreSQL |
| FastMCP | Creates MCP tools from Python functions |
| Google Gemini API | AI model with function-calling capability |
| Flask | Python web server / REST API |
| Flask-CORS | Allows browser to talk to Flask |
| HTML + CSS + JS | Browser frontend / chat UI |

---

## 📦 Installation (First Time Only)

### 1. Pull and run PostgreSQL in Docker
```bash
docker run --name student-db -e POSTGRES_USER=admin -e POSTGRES_PASSWORD=admin123 -e POSTGRES_DB=studentdb -p 5432:5432 -d postgres
```

### 2. Create the table and insert data
```bash
docker exec -it student-db psql -U admin -d studentdb
```
Then run the SQL:
```sql
CREATE TABLE students (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100),
    age INT,
    grade VARCHAR(10),
    marks INT,
    subject VARCHAR(100)
);

INSERT INTO students (name, age, grade, marks, subject) VALUES
('Pranav', 20, 'A',  92, 'Mathematics'),
('Rahul',  21, 'B',  75, 'Physics'),
('Sneha',  19, 'A+', 97, 'Computer Science'),
('Amit',   22, 'C',  60, 'Chemistry'),
('Priya',  20, 'A',  88, 'Biology'),
('Rohan',  21, 'B+', 81, 'Mathematics'),
('Anjali', 19, 'A',  90, 'English'),
('Karan',  22, 'B',  74, 'Physics');
```
Type `\q` to exit.

### 3. Install Python dependencies
```bash
pip install fastmcp psycopg2-binary google-generativeai requests flask flask-cors
```

### 4. Add your Gemini API key
Open `app.py` and replace:
```python
GEMINI_API_KEY = "your_api_key_here"
```
Get a free key from: https://aistudio.google.com/app/apikey

---

## 🔑 Key Concepts Demonstrated

**Docker** — PostgreSQL runs in a container, isolated from the host system. Any machine with Docker can run this project identically.

**MCP (Model Context Protocol)** — A standard protocol for AI models to call external tools. FastMCP makes it easy to define tools as simple Python functions decorated with `@mcp.tool()`.

**AI Function Calling** — Gemini doesn't use keyword matching. It reads the tool descriptions and intelligently decides which tool to invoke based on the user's intent. This is real AI agent behavior.

**Flask REST API** — Acts as the middleware layer between the browser frontend and the Python AI/MCP code. Handles CORS so the browser can communicate with the backend.

**Full-Stack Integration** — Browser → Flask → Gemini → FastMCP → PostgreSQL → back up the chain. Every layer is a real production technology.

---

## 🎤 NOTES FROM PRANAV : 

- "I containerized PostgreSQL using Docker so the database is portable and reproducible."
- "I used FastMCP to expose database operations as MCP tools — the standard protocol for AI-tool interaction."
- "Gemini uses native function-calling — the AI itself decides which tool to invoke, not keyword matching."
- "Flask acts as the middleware REST API between the browser and the AI backend."
- "This replicates a modern AI agent architecture where an LLM interacts with external systems through standardized tool interfaces."

---

## ⚠️ Common Errors and Fixes

| Error | Fix |
|---|---|
| `docker ps` shows nothing | Open Docker Desktop first and wait for it to load |
| Port 5432 not found | Run `docker start student-db` |
| Port 8000 already in use | Close all terminals and reopen a fresh PowerShell |
| MCP server not running | Make sure Terminal 1 with `mcp_server.py` is open |
| API key invalid | Check the key in `app.py` is complete and correct |
| CORS error in browser | Make sure `flask-cors` is installed and `app.py` is running |
| ModuleNotFoundError | Run `pip install fastmcp psycopg2-binary google-generativeai flask flask-cors` |