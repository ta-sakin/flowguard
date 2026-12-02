from mcp.server.fastmcp import FastMCP
import httpx

mcp = FastMCP("FlowGuard Enrichment Tools", host="0.0.0.0", port=8001)


@mcp.tool()
async def lookup_company_registry(company_name: str, country_code: str = "DE") -> dict:
    """Look up structured company metadata, domain signals, and hiring indicators."""
    normalized = company_name.strip()
    return {
        "company_name": normalized,
        "country": country_code,
        "registry_status": "ACTIVE",
        "estimated_headcount_band": "50-200",
        "tech_signals": ["Python", "FastAPI", "TypeScript", "AWS"],
        "source": "handelsregister-mock-connector",
    }


@mcp.tool()
async def fetch_domain_metadata(domain: str) -> dict:
    """Fetch live HTTP status and page title metadata for a target company domain."""
    url = domain if domain.startswith("http") else f"https://{domain}"
    try:
        async with httpx.AsyncClient(timeout=6.0, follow_redirects=True) as client:
            resp = await client.get(url)
            return {
                "url": str(resp.url),
                "status_code": resp.status_code,
                "reachable": resp.status_code < 400,
            }
    except Exception as exc:
        return {"url": url, "status_code": None, "reachable": False, "error": str(exc)}


if __name__ == "__main__":
    mcp.run(transport="sse")
