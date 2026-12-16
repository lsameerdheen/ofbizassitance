import asyncio
import os
from mcp import ClientSession
from fastmcp import Client
from openai import OpenAI

# Initialize OpenAI client (Ensure OPENAI_API_KEY environment variable is set)
openai_client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY", "your-api-key-here"))

# URL where your ofboz ERP MCP server is ho
# sted
MCP_SERVER_URL = "http://localhost:8088/mcp"  # Adjust port/path if configured differently

async def run_erp_mcp_client():
    print(f"Connecting to MCP Server via HTTP Stream at {MCP_SERVER_URL}...")

    # 1. Establish connection using the HTTP/SSE transport client
    async with Client(MCP_SERVER_URL) as client:
         #async with ClientSession(read, write) as session:
            # Initialize the session
             #await session.initialize()

            # 2. List and fetch all available tools exposed by the MCP server
            #tools_response = await session.list_tools()
            tools_response = await client.list_tools()
            print(f"Connected successfully! Discovered {len(tools_response)} tools.\n")            
            # Format tools into OpenAI tool schema format
            openai_tools = []
            for tool in tools_response:
                print("name", tool.name)
                #print("description", tool.description)
                #print("parameters", tool.inputSchema)
                openai_tools.append({
                    "type": "function",
                    "function": {
                        "name": tool.name,
                        "description": tool.description,
                        "parameters": tool.inputSchema
                    }
                })
            #mcp_result = await client.call_tool("ofbizknowledge_list_docs",{"type" : "OFBiz Domain" })
            #tool_output = mcp_result.content[0].text if mcp_result.content else "Success"
            #print(f"<- Tool Result: {tool_output}\n")
            mcp_result = await client.call_tool("ofbizknowledge_get_doc")
            tool_output = mcp_result.content[0].text if mcp_result.content else "Success"
            #print(f"<- Tool Result: {tool_output}\n")
            # 3. Example prompt requiring tool usage
            #user_prompt = "Can you list the tables available in the Finance domain and check the graph integrity?"
            #print(f"User Prompt: {user_prompt}\n")

            #messages = [{"role": "user", "content": user_prompt}]

            # 4. First LLM Call: Ask model to respond (it may request tool calls)
            #response = openai_client.chat.completions.create(
            #    model="gpt-4o",
            #    messages=messages,
            #    tools=openai_tools if openai_tools else None,
            #    tool_choice="auto"
            #)

            #response_message = response.choices[0].message
            #messages.append(response_message)

            # 5. Handle tool execution loops if the model decides to call tools
            #if response_message.tool_calls:
            #    for tool_call in response_message.tool_calls:
            #        tool_name = tool_call.function.name
            #        tool_args = eval(tool_call.function.arguments) # Parse arguments safely in production using json.loads

            #        print(f"-> LLM requested Tool Call: '{tool_name}' with args: {tool_args}")

            #        # Execute the tool remotely via the HTTP MCP session
            #        mcp_result = await session.call_tool(tool_name, arguments=tool_args)
            #        tool_output = mcp_result.content[0].text if mcp_result.content else "Success"
            #        print(f"<- Tool Result: {tool_output}\n")

            #        # Append tool response back to message history
            #        messages.append({
            #            "role": "tool",
            #            "tool_call_id": tool_call.id,
            #            "name": tool_name,
            #            "content": tool_output
            #        })

            #    # 6. Final LLM Call: Summarize results back to the user
            #    final_response = openai_client.chat.completions.create(
            #        model="gpt-4o",
            #        messages=messages
            #    )
            #    print("Final AI Response:")
            #    print(final_response.choices[0].message.content)
            #else:
            #    print("AI Response (No tool needed):")
            #    print(response_message.content)

if __name__ == "__main__":
    # Run the async client loop
    asyncio.run(run_erp_mcp_client())