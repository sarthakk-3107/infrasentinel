# InfraSentinel

AI-Powered Infrastructure Health and Cost Auditor.

InfraSentinel parses Terraform Infrastructure-as-Code, runs AI-powered analysis using OpenAI, exposes findings through an MCP-style tool registry, and ships with full CI/CD, containerization, and Prometheus observability.

## What it demonstrates

- **Infrastructure as Code**: Parses Terraform `.tf` files to extract resource definitions
- **AI integration**: OpenAI-powered prompt-engineered audits for cost, security, and reliability
- **Model Context Protocol (MCP)**: Tool registry pattern with discoverable, schema-defined tools
- **DevOps**: Dockerfile, GitHub Actions CI/CD, Prometheus metrics endpoint
- **Cloud-native**: FastAPI service with health checks, structured logging, observability
- **Graceful fallback**: Works without an OpenAI key using rule-based analysis

## Architecture

```
Terraform .tf files
       |
       v
Parser (terraform_parser.py)
       |
       v
+---------------------+      +-----------------------+
|   AI Auditor        |      |   MCP Tool Registry   |
|   (OpenAI prompts)  |      |   (4 callable tools)  |
+---------------------+      +-----------------------+
       |                              |
       v                              v
              FastAPI Service
       |
       v
   /audit  /mcp  /metrics  /health
```

## API Endpoints

- `POST /audit` - Run full AI-powered audit
- `GET /mcp/tools` - List available MCP tools
- `POST /mcp/invoke` - Invoke a specific MCP tool
- `GET /metrics` - Prometheus metrics
- `GET /health` - Health check

## Running

See the project ZIP for complete run instructions.

## Resume bullet

> Built **InfraSentinel**, an AI-powered Terraform auditor combining **OpenAI prompt engineering**, **Model Context Protocol (MCP) tool integration**, and **Prometheus observability** in a containerized **FastAPI** service. Implemented **GitHub Actions CI/CD pipeline** with automated testing and Docker image builds, and engineered a **rule-based fallback** for graceful degradation when AI is unavailable.
