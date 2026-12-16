from functools import wraps
from pydantic import BaseModel, Field, field_validator
import re

# 1. Define Pydantic model with custom field validation logic
class ERPSecurityInput(BaseModel):
    user_query: str = Field(
        ..., 
        description="Incoming argument string to evaluate against security rules."
    )

    @field_validator("user_query")
    @classmethod
    def validate_sql_and_injection(cls, value: str) -> str:
        """Inspects input string for potential destructive SQL commands or prompt injections."""
        # Check pattern match for SQL destructive keywords or common injection vectors
        dangerous_pattern = re.compile(
            r"\b(drop\s+table|truncate|alter|delete\s+from|or\s+1=1|--|;)\b", 
            re.IGNORECASE
        )
        
        if dangerous_pattern.search(value):
            raise ValueError("Security Alert: Destructive SQL command or potential injection pattern detected.")
            
        return value

def security_and_guardrail_check(required_role: str = "user"):
    """Decorator leveraging Pydantic models to validate and sanitize incoming tool arguments."""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Validate all string inputs passed into the tool using the Pydantic schema model
            for key, value in kwargs.items():
                if isinstance(value, str):
                    try:
                        # Instantiate the Pydantic model which triggers the validator automatically
                        ERPSecurityInput(user_query=value)
                    except Exception as e:
                        raise ValueError(f"Guardrails Security Violation on parameter '{key}': {str(e)}")
            
            # Mock Role Authorization Layer checks can be expanded here using `required_role`
            
            return func(*args, **kwargs)
        return wrapper
    return decorator