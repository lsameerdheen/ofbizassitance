# OFBiz MCP server

Built with [FastMCP](https://gofastmcp.com) 4 and served over HTTP stream only.

One `@mcp.tool` for each of the 3,671 services in `serviceslist.json`. Every tool
runs its service through your `executeAnyOfbizService` dispatcher.

    MCP client -> Streamable HTTP -> server.py -> POST {"serviceName": ..., "payload": {...}} -> OFBiz

## Layout

| Path | Purpose |
|---|---|
| `server.py` | Main MCP server; loads the tool modules |
| `ofbiz_mcp/app.py` | The shared `FastMCP` instance |
| `ofbiz_mcp/client.py` | Login, dispatcher call, error handling |
| `ofbiz_mcp/tools/` | Generated tools, 13 domain modules |
| `generate_tools.py` | Rebuilds `tools/` from the service list |
| `../../skills/testing/ofbiz-mcp/` | Offline unittest suite (client + generator); no OFBiz needed |
| `ofbiz/universal.rest.xml` | REST mapping for newer OFBiz |

## Run

From `ofbiz-mcp/`:

    python -m venv .venv && source .venv/bin/activate
    pip install -r src/apiserver/requirements.txt
    export OFBIZ_BASE_URL=https://localhost:8443
    export OFBIZ_USERNAME=your_user
    export OFBIZ_PASSWORD=your_password
    uvicorn src.apiserver.server:app --host 127.0.0.1 --port 8000

`server.py` uses relative imports and its `if __name__ == "__main__"` block is
commented out, so run it through an ASGI server (uvicorn), not `python server.py`.

Each domain is mounted separately. The server listens at
**http://127.0.0.1:8000/mcp/<domain>** (for example `/mcp/order`), not at `/mcp`.
Point your client at the domain endpoints you need. The `OFBIZ_*` variables
belong in the server's environment, not in the client configuration. The exact
client format varies; a common one is:

```json
{
  "mcpServers": {
    "ofbiz": { "type": "http", "url": "http://127.0.0.1:8000/mcp/order" }
  }
}
```

To try it with MCP Inspector, run `npx @modelcontextprotocol/inspector`, choose
Streamable HTTP and enter the URL.

Replies are plain JSON rather than SSE, which HTTP stream allows. This suits the
large tool list (about 2.2 MB), since some clients limit the size of a single SSE
event. Clients may also limit total response size; loading fewer tools helps.

| Variable | Default | Meaning |
|---|---|---|
| `MCP_HOST` | `127.0.0.1` | Bind address |
| `MCP_PORT` | `8000` | Port |
| `MCP_PATH` | `/mcp` | Endpoint path |
| `MCP_ALLOWED_HOSTS` | none | Extra accepted host names, e.g. `mcp.internal`; ports are ignored |
| `MCP_ALLOWED_ORIGINS` | none | Extra accepted browser origins |

### Access from other machines

    export MCP_HOST=0.0.0.0
    export MCP_ALLOWED_HOSTS=mcp.internal
    uvicorn src.apiserver.server:app --host 0.0.0.0 --port 8000

The server will not start on a non-loopback address without
`MCP_ALLOWED_HOSTS`. **It does not authenticate clients**, and the `Host` check is
not authentication. It serves plain HTTP. Put a reverse proxy with TLS and
authentication in front of it, and firewall the port so only the proxy can reach
it. If the proxy forwards its public host name, add that name to
`MCP_ALLOWED_HOSTS`.

## Choose which tools load

Set these on the server. All tools load by default. Their definitions total about 2.2 MB, roughly 550,000
tokens (estimated at 4 characters per token). That is too much for most AI
clients, and some also limit the number of tools. For use with a model, narrow
the set (for example, only `party`):

    OFBIZ_MCP_MODULES=party,order
    OFBIZ_MCP_TOOLS=createPerson,createProduct,storeOrder

`OFBIZ_MCP_TOOLS` picks from the loaded modules. Modules: accounting (734),
order (473), catalog (457), common (302), content (300), system (288), party (268),
inventory (214), workeffort (189), shipment (157), humanres (126),
manufacturing (87), marketing (76). A single module can still be large.

Modules are assigned from service names, because the list has no component
information. Some services may sit in an unexpected module. This does not
affect how they run. To change the grouping, edit `RULES` in `generate_tools.py`.

## Connect to OFBiz

Check which REST implementation you have.

**Older rest-api plugin** (defaults: `/rest/auth/token`,
`/rest/services/executeAnyOfbizService`). Its documentation says a service needs
`export="true"` and an HTTP verb. Your definition has no verb, so add
`action="post"` to the `<service>` element.

**Newer framework/rest-api.** Copy `ofbiz/universal.rest.xml` into the component's
`api/` folder, then set:

    OFBIZ_TOKEN_PATH=/rest/auth/universal/token
    OFBIZ_EXECUTE_PATH=/rest/universal/executeAnyOfbizService

OFBiz may also require the user to hold a base permission for the API group.
These paths come from reading the OFBiz source and have not been run against a
live OFBiz. If you have a custom REST endpoint, point the two paths at it.

For a self-signed certificate, set `OFBIZ_CA_BUNDLE` to the PEM file.

## Behaviour

- **Parameters:** the list gives names only, so every parameter is optional and
  untyped. OFBiz does the validation. Omitted or `null` values are not sent, so
  to send an explicit null you need another route.
- **Types:** values reach the dispatcher as JSON. Dates and decimals work only if
  `UniversalDispatcher.groovy` converts them, for example with
  `dctx.makeValidContext`. Check this.
- **JSON-like text:** FastMCP passes strings through unchanged. For a list or
  map parameter, the client must send a real JSON array or object.
- **Hidden parameters:** `userLogin`, `login.*`, `locale`, `timeZone`,
  `visualTheme` and `jobTrackerId` are not exposed on individual tools. The
  `executeAnyOfbizService` tool accepts any payload, so the dispatcher must set
  `userLogin` itself and discard any `userLogin` or `login.*` in the payload.
- **Long names:** names over 64 characters are shortened with a hash. The full
  service name is still sent to OFBiz.
- **Underscores:** upload parameters such as `_uploadedFile_fileName` lose the
  leading underscore in the tool and get it back in the payload. Binary uploads
  have not been tested.
- **Errors:** HTTP errors and `responseMessage: error|fail` become MCP tool errors.
  A 401 triggers one new login and retry. Timeouts are never retried.

## Security

- The tools include create, update and delete services. `OFBIZ_MCP_TOOLS` and
  `OFBIZ_MCP_MODULES` do **not** restrict access while `executeAnyOfbizService`
  is loaded (it is in the `system` module), because it can run any service.
- The real limit is OFBiz permissions. Use a dedicated least-privilege user, not
  `admin`. Make sure the dispatcher checks permission for the target service;
  `auth="true"` on the dispatcher only requires a logged-in user. Some services
  rely on checks outside their own definition, so review what the user can reach.
- Every HTTP caller shares the one OFBiz identity, and this server adds no
  authentication of its own. This includes any program on the same machine. Do
  not expose it to a network without putting authentication in front of it.

## Update and test

    python generate_tools.py new_serviceslist.json   # overwrites ofbiz_mcp/tools/
    cp new_serviceslist.json serviceslist.json

Offline tests (from the repository root):

    py -3 skills/testing/ofbiz-mcp/tests/run.py

They exercise the HTTP client with `httpx.MockTransport` and the generator's
pure helpers; no OFBiz instance or FastMCP install is required.
