from knowledge_eval.domainkn import find_domain_knowledge
from knowledge_eval.domainkn import get_domain_knowledge
from knowledge_eval.knloader import kn_load_tables
from agents.agentworkflow import app
import asyncio

async def main():
    while True:
        question  = input("\n Ask a question (or) type exit : ").strip()
        if question.lower() == "exit" :
            break
        if question.lower == "" :
            continue
        domains = await find_domain_knowledge(question) 
        #Based on domain find the kowledge and load the tables
        #if domains.get("error", False):
        #    print(domains.get("errorMessage"))
        #    continue
        print("Domains found = ", domains.get("domains", "none"))
        domain_names = domains.get("domains", "none")
        for domain_name in domain_names:
            selected_domain = await get_domain_knowledge({"domain": domain_name}) 
            print("selected_domain",selected_domain)
            
if __name__ == "__main__":
    asyncio.run(main())


    
    
    