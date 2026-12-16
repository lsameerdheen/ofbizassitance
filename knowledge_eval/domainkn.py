from deepagents import create_deep_agent
from typesafe_ai import Choice, Noul, Score, TypeSafeClient
from langchain_core.messages import SystemMessage, HumanMessage
from knowledge_eval.knloader import kn_load_domain,kn_load_tables
from knowledge_eval.domainconfidence import check_domain_confidence
import knowledge_eval.nextlevelthinker_domain as nextlevelthinker_domain 
from layaclient import processRequest
from fastmcp import Client
import os
import json

MIN_CONFIDENCE = 0.5  # Minimum confidence threshold for selecting a knowledge file

# URL where your ofboz ERP MCP server is ho
# sted
MCP_SERVER_URL = "http://localhost:8088/mcp"  # Adjust port/path if configured differently


@check_domain_confidence(fallback_func=nextlevelthinker_domain.llmdecition,resourcetype="domain")
async def  find_domain_knowledge(question: str) -> answer :  
    print("question:", question)
    # 1. Loading domain files
    #docs = kn_load_domain()
    #1. Establish connection using the HTTP/SSE transport client
    async with Client(MCP_SERVER_URL) as client:
            # 2. List and fetch all available tools exposed by the MCP server
            #tools_response = await session.list_tools()
            tools_response = await client.list_tools()
            print(f"Connected successfully! Discovered {len(tools_response)} tools.\n")            
            # Format tools into OpenAI tool schema format
            openai_tools = []
            for tool in tools_response:
                #print("name", tool.name)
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
            tool_output = mcp_result.content[0].text if mcp_result.content else "Success"
            print(f"<- Tool Result: {tool_output}\n")
            # Open the file in write mode ('w') to overwrite existing content
            with open("output.json", "w", encoding="utf-8") as file:
              file.write(mcp_result.content[0].text)
           
            
            json_docs = json.loads(tool_output)
            docs = json_docs.get("domains") 
            file_options = {}
            for key, doc in docs.items():
                str_key = key
                # meta = doc #doc.get("meta", {})
                #meta = doc.get("meta", {})
                description = doc.get("description")
                
                # Ensure description is a clean, non-empty string
                if not description or not isinstance(description, str):
                    description = f"Documentation file for {str_key}"
                    
                file_options[str_key] = description

            # Add the fallback option
            file_options["none"] = "No knowledge file relevant to this question"

            print(f"Loaded {len(file_options)} file options.")

            # 2. Define questions using standard dictionary { } and Choice objects
            domain_questions = {
                "doc": Choice(
                    instructions="Which knowledgebase is best to answer the question?",
                    criteria=file_options
                ),
                "level": Choice(
                    instructions="How hard is this question?",
                    criteria={
                        "simple": "A short fact, definitions or quick lookup",
                        "medium": "Need analysis, planning, code or need many steps",
                        "complex": "Need to apply deep analysis on multple resources to arrive to concluation, may be human in the loop to justify the decision"
                    }
                )
            }

            ) as client:
                
            #    result = client.system_one(
            #        state=str(question),
            #        questions=domain_questions  # Must be a dict, NOT a tuple
            #    )
            # 2. Structure your incoming text data (the state)
            # picked_file = result.answers["doc"]
            # picked_level = result.answers["level"] state =  question

            # 3. Formulate the typed questions with specific criteria
            domain_questions = {
                "doc": {
                    "type": "choice",
                    "instructions": "Which knowledgebase is best to answer the question?",
                    "criteria": file_options
                },
                "level": {
                    "type": "choice",
                    "instructions": "is the questions relavant to erp modules of ofbiz. How hard is this question to answer?",
                    "criteria" : {
                            "simple": "A short fact, definitions or quick lookup",
                            "super": "Need analysis, planning, code or need many steps"                    

                    }
                },
                "emotion_state": {
                    "type": "choice",
                    "instructions": "How would you characterize the emotional state of the requester based on their language and tone?",
                    "criteria": {
                        "neutral": "Calm, factual, and objective. No signs of distress.",
                        "confused": "Uncertain or lost, but not visibly upset.",
                        "frustrated": "Annoyed or impatient, but still composed. wh ",
                        "anxious": "Worried, fearful, or expressing urgency about consequences (e.g., payroll failure, compliance risk).",
                        "angry": "Hostile, accusatory, using strong language, or threatening escalation."
                    }
                },
                "business_impact": {
                    "type": "choice",
                    "instructions": "What is the likely business impact described?",
                    "criteria": {
                        "low": "Minor inconvenience or internal delay only.",
                        "medium": "Blocks a team or disrupts a non-critical internal process.",
                        "high": "Affects financial close, payroll, compliance, or customer-facing operations."
                    }
                },
                "prior_failure": {
                    "type": "noul",
                    "instructions": "The requester indicates they have already tried to resolve this and failed, or that this is a repeat issue."
                },
                "wants_human": {
                    "type": "noul",
                    "instructions": "The requester explicitly asks to speak with a human, or expresses distrust of automated responses."
                }
            }

            result  = processRequest(question,domain_questions)
            emotion_state = result.get("answers",{})["emotion_state"]
            business_impact = result.get("answers",{})["business_impact"]
            prior_failure = result.get("answers",{})["prior_failure"]
            wants_human = result.get("answers",{})["wants_human"]
            print("emotion_state:", emotion_state)
            print("business_impact:", business_impact)  
            print("prior_failure:", prior_failure)  
            print("wants_human:", wants_human)  
            picked_file = result.get("answers",{})["doc"]
            picked_level = result.get("answers",{})["level"] 
            print(picked_file)
            print(picked_level)
            print("\n[Jev] File :", picked_file.get("choice"), "| confidence:", round(picked_file.get("confidence"), 2))
            print("[Jev] Level:", picked_level.get("choice"), "| confidence:", round(picked_level.get("confidence"), 2))
        
            if picked_file.get("choice") != "none" and picked_file.get("confidence") >= MIN_CONFIDENCE:
                files_to_read = [picked_file.get("choice")] # + docs[picked_file.get("choice")] ["meta"].get("links", [])
            else:
                files_to_read = list(docs.keys()) 
                files_to_read.append("none")

            knowledge = ""
            for key in files_to_read:
                if key in docs:
                    knowledge = knowledge + "\n\n===== FILE: " + key + " =====\n" + docs[key]["body"]
            #print(knowledge)
            #print("[Route] Model:", model)
            print("[Route] Files:", files_to_read)
            # Is it more customer emotional query to be handled by humand  agent?   
            return {"query": question, "domains": files_to_read, "confidence" : round(picked_file.get("confidence"), 2),  "qery_level" : picked_level.get("choice"), "query_level_confidence" : round(picked_level.get("confidence"), 2),"knowledge" : knowledge}


            # 4. Execute the Graph (Equivalent to crew.kickoff())
            # inputs = {
            #     "question": question,
            #     "knowledge": knowledge
            #}

            #result = app.invoke(inputs)
            #answer = result["answer"]

def find_table_knowledge(question: str,domains: list) -> answer :  
    print("question:", question)
    
    # 1. Loading domain files
    docs  = kn_load_tables(domains)
    print(docs)

    file_options = {}
    for key, doc in docs.items():
        str_key = str(key)
        meta = doc.get("meta", {})
        description = meta.get("description")
        
        # Ensure description is a clean, non-empty string
        if not description or not isinstance(description, str):
            description = f"Documentation file for {str_key}"
            
        file_options[str_key] = description

    # Add the fallback option
    file_options["none"] = "No knowledge file relevant to this question"

    print(f"Loaded {len(file_options)} file options.")

    # 2. Define questions using standard dictionary { } and Choice objects
    domain_questions = {
 #     "doc": Choice(
 #           instructions="Which knowledgebase is best to answer the question?",
 #         criteria=file_options
 #     ),
 #     "level": Choice(
 #         instructions="How hard is this question?",
 #         criteria={
 #            "simple": "A short fact, definitions or quick lookup",
 #             "super": "Need analysis, planning, code or need many steps"
 #         }
 #     )

       "doc": {
        "type": "choice",
        "instructions": "Which knowledgebase is best to answer the question?",
        "criteria": file_options,
       },
       "level": {
            "type": "choice",
            "instructions": "How hard is this question?",
            "criteria": {
                "simple": "A short fact, definitions or quick lookup",
                "super": "Need analysis, planning, code or need many steps"
            }
       }
           
    }

    # 3. Initialize client and execute
    with TypeSafeClient(
        base_url="https://api.typesafe.ai",
        api_key="apikey_251f4f61bbe6b024daaa30dc5dc460a6e75_72987b0be32e6154fdfd5c183f33c509a2ab605e31acbb1999d4716891dc35ae",
       # model="laya"
    ) as client:
        
        result = client.system_one(
            state=str(question),
            questions=domain_questions  # Must be a dict, NOT a tuple
        )

    picked_file = result.answers["doc"]
    picked_level = result.answers["level"] 

    print("\n[Jev] File :", picked_file.choice, "| confidence:", round(picked_file.confidence, 2))
    print("[Jev] Level:", picked_level.choice, "| confidence:", round(picked_level.confidence, 2))
    
  

    if picked_file.choice != "none" and picked_file.confidence >= MIN_CONFIDENCE:
        files_to_read = [picked_file.choice] + docs[picked_file.choice]["meta"].get("links", [])
    else:
        model = SUPER_MODEL if picked_level.choice == "super" else SIMPLE_MODEL
        files_to_read = list(docs.keys())

    knowledge = ""
    for key in files_to_read:
        if key in docs:
            knowledge = knowledge + "\n\n===== FILE: " + key + " =====\n" + docs[key]["text"]

    #print("[Route] Model:", model)
    print("[Route] Files:", files_to_read)
    return {"query": question, "tables": files_to_read, "confidence" : round(picked_file.confidence, 2),  "qery_level" : picked_level.choice, "queryquery_level_confidence" : round(picked_level.confidence, 2)}

async def get_domain_knowledge(domain: str) -> answer :  
    print("get_domain_knowledge is called")
    async with Client(MCP_SERVER_URL) as client:
        # 2. List and fetch all available tools exposed by the MCP server
        #tools_response = await session.list_tools()
        tools_response = await client.list_tools()
        print(f"get_domain_knowledge - Connected successfully! Discovered {len(tools_response)} tools.\n")            
        # Format tools into OpenAI tool schema format
        openai_tools = []
        for tool in tools_response:
            #print("name", tool.name)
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
        mcp_result = await client.call_tool("ofbizknowledge_get_doc")
        for row in mcp_result.data:
            print(f"row: {row}")
        tool_output = mcp_result.content[0].text if mcp_result.content else "Success"
        print(tool_output)
    return tool_output