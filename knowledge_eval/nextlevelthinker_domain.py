from langchain_litellm import ChatLiteLLM
from typing import TypedDict
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.graph import StateGraph, START, END
from langgraph.func import entrypoint, task
from deepagents import create_deep_agent
from fastmcp import Client
import asyncio



SUPER_MODEL=  ChatLiteLLM(
    model="openai/lms-gemma-4-12b",  # <--- Use the slash format required by LiteLLM
    api_base="http://localhost:4000", # Your local liteLLM proxy URL
    api_key="sk-1234567890",
    temperature=0,
    timeout=3600
)
SIMPLE_MODEL= ChatLiteLLM(
    model="openai/lms-gemma-4-12b",  # <--- Use the slash format required by LiteLLM
    api_base="http://localhost:4000", # Your local liteLLM proxy URL
    api_key="sk-1234567890",
    temperature=0
)

MCP_SERVER_URL = "http://localhost:8088/mcp"
async def llmdecition(document : dict,*args, **kwargs)-> result:
    #print("document = " ,document)
    question = document.get("query", "")
    print("user query = ", question)
    question  = question + " " + ". Never provide a answer in the natural language intead provide the confindent levels. "
    query_level = document.get("query_level", "simple") 
    query_level_confidence =    document.get("queryquery_level_confidence", 10)
    knowlege = document.get("knowlege")
    if query_level == "super":
        model = SUPER_MODEL
    else:
        model = SIMPLE_MODEL

    async with Client(MCP_SERVER_URL) as client:         

            # 2. List and fetch all available tools exposed by the MCP server
            #tools_response = await session.list_tools()
            tools_response = await client.list_tools()
            print(f"Connected successfully! Discovered {len(tools_response)} tools.\n")

            # Map CrewAI Agent role, goal, and backstory to a System Message
            system_prompt = (
                "Role: OFBiz ERP Assistant- Next Level Thinker for Jev \n"
                "Goal: Answer questions using ONLY the company knowledge information you are given.\n"
                "Backstory: You follow the company's definitions exactly. If the answer is not in the knowledge shared, you say so and never guess. otherwiese recommend a better question for customer for more calrification. if required route this query to human in the loop using recommended tools"
            )
            
            #print("question",question)
            #print("knowledge",knowlege)
            # Map CrewAI Task description and expected output to a Human Message
            human_prompt = (
                f"Question: {question}\n\n"
                f"Company knowledge information: {knowlege}\n\n"
                "Expected Output: A clear, correct answer that names which knowledge  should be  used to answer the query. if you are unable to find the exact knowledge do not guess or search elsewhere instead recommend the better question to ask back user or recommend the query human in the loop using the right tools"
            )
            
            # Initialize LLM (matches llm=LLM(model=model, temperature=0.2))
            llm = SIMPLE_MODEL
            
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=human_prompt)
            ]
            agent = create_deep_agent(
                model=model,
                #tools=[get_weather],
                system_prompt=SystemMessage(content=system_prompt),

            )
            # Run the agent
            result = agent.invoke(
                {"messages": [{"role": "user", "content":  (
                f"Question: {question}\n\n"
                f"Company knowledge information: {knowlege}\n\n"
                "Expected Output: A clear, correct answer that names which knowledge  should be  used to answer the query. if you are unable to find the exact knowledge do not guess or search elsewhere instead recommend the better question to ask back user or recommend the query human in the loop using the right tools"
            )}]}
            )
            print("next level thinker result - ", result)
    return result

    