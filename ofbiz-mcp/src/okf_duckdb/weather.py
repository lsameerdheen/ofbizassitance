from fastmcp import FastMCP

mcp = FastMCP("Weather")

@mcp.tool
def get_forecast(city: str) -> str:
    """Get weather forecast for a city."""
    return f"Sunny in {city}"

@mcp.resource("data://cities")
def list_cities() -> list[str]:
    """List supported cities."""
    return ["London", "Paris", "Tokyo"]

if __name__ == "__main__":
    main = FastMCP("MainApp")
    main.mount(mcp)
    main.run()