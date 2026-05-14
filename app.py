from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import asyncio
import google.generativeai as genai
from fastmcp import Client

app = Flask(__name__)
CORS(app)

GEMINI_API_KEY = "YOUR_API_KEY_HERE"
genai.configure(api_key=GEMINI_API_KEY)

def call_mcp_tool(tool_name, arguments):
    try:
        async def run():
            async with Client("http://localhost:8000/mcp") as client:
                result = await client.call_tool(tool_name, arguments)
                return str(result)
        return asyncio.run(run())
    except Exception as e:
        return f"ERROR: {e}"

TOOLS = [{
    "function_declarations": [
        {
            "name": "get_all_students",
            "description": "Fetch all student records from the database.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
        {
            "name": "search_student_by_name",
            "description": "Search students by name.",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "Name to search"}
                },
                "required": ["name"],
            },
        },
        {
            "name": "get_student_marks",
            "description": "Get marks and grade of a student by name.",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "Student name"}
                },
                "required": ["name"],
            },
        },
        {
            "name": "get_top_students",
            "description": "Return top N students sorted by marks.",
            "parameters": {
                "type": "object",
                "properties": {
                    "limit": {"type": "integer", "description": "How many to return"}
                },
                "required": [],
            },
        },
    ]
}]

SYSTEM_PROMPT = """You are a helpful student management assistant.
You have access to a PostgreSQL database through MCP tools.
Always use the appropriate tool when asked about students.
Present results clearly and in a friendly manner."""

model = genai.GenerativeModel(
    model_name="gemini-2.5-flash",
    tools=TOOLS,
    system_instruction=SYSTEM_PROMPT,
)

conversation_history = []

@app.route("/chat", methods=["POST"])
def chat():
    global conversation_history
    data = request.json
    user_input = data.get("message", "")

    if not user_input:
        return jsonify({"error": "No message provided"}), 400

    conversation_history.append({"role": "user", "parts": [user_input]})

    response = model.generate_content(conversation_history)
    candidate = response.candidates[0]
    conversation_history.append({"role": "model", "parts": candidate.content.parts})

    tool_results = []
    tools_called = []

    for part in candidate.content.parts:
        if hasattr(part, "function_call") and part.function_call.name:
            fc = part.function_call
            tool_name = fc.name
            arguments = dict(fc.args) if fc.args else {}
            tools_called.append(tool_name)
            result = call_mcp_tool(tool_name, arguments)
            tool_results.append(
                genai.protos.Part(
                    function_response=genai.protos.FunctionResponse(
                        name=tool_name,
                        response={"result": result},
                    )
                )
            )

    if tool_results:
        conversation_history.append({"role": "user", "parts": tool_results})
        final = model.generate_content(conversation_history)
        answer = final.text
        conversation_history.append({"role": "model", "parts": [answer]})
    else:
        answer = "".join(
            p.text for p in candidate.content.parts if hasattr(p, "text")
        )

    return jsonify({
        "response": answer,
        "tools_called": tools_called
    })

@app.route("/reset", methods=["POST"])
def reset():
    global conversation_history
    conversation_history = []
    return jsonify({"status": "reset"})

if __name__ == "__main__":
    print("Starting Flask API on http://localhost:5000 ...")
    app.run(port=5000, debug=False)