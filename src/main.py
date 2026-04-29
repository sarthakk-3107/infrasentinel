"""
InfraSentinel - AI-Powered Infrastructure Auditor
Combines IaC parsing, AI analysis, and observability into a single tool.
"""
import os
import time
import logging
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

from terraform_parser import parse_terraform_directory
from ai_auditor import audit_infrastructure, suggest_optimizations
from mcp_tools import MCP_TOOLS, execute_tool

# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s'
)
logger = logging.getLogger("infrasentinel")

# Prometheus metrics
audit_counter = Counter('infrasentinel_audits_total', 'Total infrastructure audits', ['status'])
audit_latency = Histogram('infrasentinel_audit_seconds', 'Audit duration in seconds')
mcp_tool_calls = Counter('infrasentinel_mcp_tool_calls_total', 'MCP tool invocations', ['tool'])

app = FastAPI(
    title="InfraSentinel",
    description="AI-Powered Infrastructure Health & Cost Auditor",
    version="0.1.0",
)


class AuditRequest(BaseModel):
    terraform_dir: str = "./terraform"
    focus: Optional[str] = "cost"  # cost | security | reliability


class MCPToolRequest(BaseModel):
    tool_name: str
    arguments: dict = {}


@app.get("/")
def root():
    return {
        "service": "InfraSentinel",
        "status": "running",
        "endpoints": ["/audit", "/mcp/tools", "/mcp/invoke", "/metrics", "/health"]
    }


@app.get("/health")
def health():
    return {"status": "healthy", "openai_configured": bool(os.getenv("OPENAI_API_KEY"))}


@app.post("/audit")
def audit(req: AuditRequest):
    """Audit a Terraform directory using AI to surface cost/security/reliability issues."""
    start = time.time()
    try:
        logger.info(f"Starting audit on {req.terraform_dir} with focus={req.focus}")
        resources = parse_terraform_directory(req.terraform_dir)
        if not resources:
            audit_counter.labels(status="empty").inc()
            return {"resources_found": 0, "findings": [], "message": "No Terraform resources found."}

        findings = audit_infrastructure(resources, focus=req.focus)
        recommendations = suggest_optimizations(resources, findings)

        audit_counter.labels(status="success").inc()
        audit_latency.observe(time.time() - start)

        return {
            "resources_found": len(resources),
            "resource_summary": [{"type": r["type"], "name": r["name"]} for r in resources],
            "findings": findings,
            "recommendations": recommendations,
            "duration_seconds": round(time.time() - start, 2),
        }
    except Exception as e:
        audit_counter.labels(status="error").inc()
        logger.exception("Audit failed")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/mcp/tools")
def list_mcp_tools():
    """List available MCP-style tools (Model Context Protocol pattern)."""
    return {"tools": MCP_TOOLS}


@app.post("/mcp/invoke")
def invoke_mcp_tool(req: MCPToolRequest):
    """Invoke an MCP tool by name. Demonstrates MCP integration pattern."""
    mcp_tool_calls.labels(tool=req.tool_name).inc()
    try:
        result = execute_tool(req.tool_name, req.arguments)
        return {"tool": req.tool_name, "result": result}
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Tool '{req.tool_name}' not found")
    except Exception as e:
        logger.exception(f"MCP tool {req.tool_name} failed")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/metrics")
def metrics():
    """Prometheus scrape endpoint."""
    return PlainTextResponse(generate_latest(), media_type=CONTENT_TYPE_LATEST)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
