import json
import asyncio
import google.generativeai as genai
from fastmcp import Client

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

def chat():
    model = genai.GenerativeModel(
        model_name="gemini-2.5-flash",
        tools=TOOLS,
        system_instruction=SYSTEM_PROMPT,
    )
    history = []
    print("=" * 55)
    print("  Student Management Chatbot  (type 'exit' to quit)")
    print("=" * 55)

    while True:
        user_input = input("\nYou: ").strip()
        if not user_input:
            continue
        if user_input.lower() in ("exit", "quit"):
            print("Goodbye!")
            break

        history.append({"role": "user", "parts": [user_input]})
        response = model.generate_content(history)
        candidate = response.candidates[0]
        history.append({"role": "model", "parts": candidate.content.parts})

        tool_results = []
        for part in candidate.content.parts:
            if hasattr(part, "function_call") and part.function_call.name:
                fc = part.function_call
                tool_name = fc.name
                arguments = dict(fc.args) if fc.args else {}
                print(f"\n  [Calling MCP tool: {tool_name}({arguments})]")
                result = call_mcp_tool(tool_name, arguments)
                print(f"  [Result received from MCP]")
                tool_results.append(
                    genai.protos.Part(
                        function_response=genai.protos.FunctionResponse(
                            name=tool_name,
                            response={"result": result},
                        )
                    )
                )

        if tool_results:
            history.append({"role": "user", "parts": tool_results})
            final = model.generate_content(history)
            answer = final.text
            history.append({"role": "model", "parts": [answer]})
        else:
            answer = "".join(
                p.text for p in candidate.content.parts if hasattr(p, "text")
            )

        print(f"\nBot: {answer}")

if __name__ == "__main__":
    chat()