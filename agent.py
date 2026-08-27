import os
import json
import anthropic
from dotenv import load_dotenv
from tools import search_web, read_page, write_report

load_dotenv()

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

TOOL_DEFINITIONS = [
    {
        "name": "search_web",
        "description": "Search the web for information on a given query. Use this to find relevant sources.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "The search query"}
            },
            "required": ["query"]
        }
    },
    {
        "name": "read_page",
        "description": "Read the full content of a webpage given its URL.",
        "input_schema": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "The URL to read"}
            },
            "required": ["url"]
        }
    },
    {
        "name": "write_report",
        "description": "Save the final report to a file. Only call this when you have finished researching and are ready to write the complete report.",
        "input_schema": {
            "type": "object",
            "properties": {
                "content": {"type": "string", "description": "The full report content in markdown"},
                "filename": {"type": "string", "description": "The filename to save to"}
            },
            "required": ["content"]
        }
    }
]

TOOL_MAP = {
    "search_web": search_web,
    "read_page": read_page,
    "write_report": write_report
}


def run_agent(goal: str):
    print(f"\n🎯 Goal: {goal}\n")
    
    messages = [
        {"role": "user", "content": goal}
    ]

    while True:
        response = client.messages.create(
            model="claude-opus-4-6",
            max_tokens=4096,
            system="You are a research agent. Given a goal, you search the web, read pages, and write a thorough markdown report. Always write the report at the end using the write_report tool.",
            tools=TOOL_DEFINITIONS,
            messages=messages
        )

        print(f"🤖 Agent status: {response.stop_reason}")

        # Agent is done — no more tool calls
        if response.stop_reason == "end_turn":
            print("\n✅ Agent finished.")
            break

        # Agent wants to use a tool
        if response.stop_reason == "tool_use":
            # Add the agent's response to the conversation
            messages.append({"role": "assistant", "content": response.content})

            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    tool_name = block.name
                    tool_input = block.input

                    print(f"🔧 Using tool: {tool_name} | Input: {tool_input}")

                    # Call the actual Python function
                    result = TOOL_MAP[tool_name](**tool_input)

                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result
                    })

            # Feed the tool results back to the agent
            messages.append({"role": "user", "content": tool_results})