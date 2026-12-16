## OFBiz Assistant Architecture

### Flow Overview
1. **Frontend Request**: ofbiz-agent-frontend sends request to `http://localhost:8089`
2. **Domain Routing**: offbizassitant.py uses knowledge_eval\domainkn.py to determine domain
3. **Dynamic Routing**: Requests are routed to:
   - `agents/orders` for order-related requests
   - `agents/purchaseorder` for purchase order requests
4. **Agent Processing**: The appropriate agent handler processes the request

### Rules & Policies
- **Domain Validation**: domainkn.py must return a valid domain ('orders' or 'purchaseorder')
- **Fallback Route**: Default route handles unknown domains with error response
- **Request Logging**: All requests are logged with domain identifier
- **Rate Limiting**: Implement rate limiting for production environments
- **Error Handling**: Custom error responses for invalid domain or failed routing