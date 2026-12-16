from functools import wraps
import asyncio
import inspect 

DOMAIN = "domain"

def check_domain_confidence(fallback_func,resourcetype):
    """
    A decorator that inspects the return value of a function.
    Expected return format: A dictionary containing at least 'keyword' and 'confidence'.
    If 'confidence' < 0.80, it invokes the fallback_func to update the result.
    """
    def decorator(func):
        if inspect.iscoroutinefunction(func):
            @wraps(func)
            async def wrapper(*args, **kwargs):
                # Execute the primary function
                result = await func(*args, **kwargs)
                #print(result)
                # Extract confidence score (defaulting to 10 if missing to avoid false triggers)
                confidence = result.get("confidence", 1.0)
                domains = result.get("domains", 1.0)
                if resourcetype==DOMAIN:
                    # Check if confidence is below the threshold of 5
                    question = result.get("query", "") 
                    query_level = result.get("query_level", "simple") 
                    query_level_confidence =    result.get("queryquery_level_confidence", 1.0)
                    if confidence <= 0.50 or "none" in domains:          
                        print(f"1[Warning] Low confidence detected ({confidence}/1.0) with domain knowlede selection. Triggering fallback function...")
                        # Pass the original result (and optionally args/kwargs) to the fallback handler 
                        result = await fallback_func(result, *args, **kwargs) 
                    if (query_level_confidence < 0.8  and query_level=="simple") or  (query_level_confidence < 0.4  and query_level=="super") :     
                        print(f"2[Warning] Low confidence detected ({confidence}/1.0) with query on domain knowlede selection. Triggering fallback function...")
                        #result = fallback_func(result, *args, **kwargs)  
                        result = {"error" : True, "user_query": question, "errorMessage" : "The question is seems to be generic, redefine the query for better result"} 
                        
                return result
            return wrapper        
        else:
            @wraps(func)
            def wrapper(*args, **kwargs):
                # Execute the primary function
                result = func(*args, **kwargs)
                #print(result)
                # Extract confidence score (defaulting to 10 if missing to avoid false triggers)
                confidence = result.get("confidence", 1.0)
                domains = result.get("domains", 1.0)
                if resourcetype==DOMAIN:
                    # Check if confidence is below the threshold of 5
                    question = result.get("query", "") 
                    query_level = result.get("query_level", "simple") 
                    query_level_confidence =    result.get("queryquery_level_confidence", 1.0)
                    if confidence <= 0.80 or "none" in domains:          
                        print(f"[Warning] Low confidence detected ({confidence}/1.0) with domain knowlede selection. Triggering fallback function...")
                        # Pass the original result (and optionally args/kwargs) to the fallback handler 
                        result =  fallback_func(result, *args, **kwargs)                         
                    if (query_level_confidence < 0.8  and query_level=="simple") or  (query_level_confidence < 0.4  and query_level=="super") :     
                        print(f"[Warning] Low confidence detected ({confidence}/1.0) with query on domain knowlede selection. Triggering fallback function...")
                        #result = fallback_func(result, *args, **kwargs)  
                        result = {"error" : True, "user_query": question, "errorMessage" : "The question is seems to be generic, redefine the query for better result"} 
                        
                return result
            return wrapper            
    return decorator