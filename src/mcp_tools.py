"""
Model Context Protocol (MCP) tool registry.
Demonstrates the MCP pattern: discoverable, schema-defined tools an AI agent can invoke.
"""
import os
from typing import Dict, Any
from terraform_parser import parse_terraform_directory


# MCP-style tool definitions (JSON-Schema compatible)
MCP_TOOLS = [
    {
        "name": "list_terraform_resources",
        "description": "List all Terraform resources in a given directory",
        "input_schema": {
            "type": "object",
            "properties": {
                "directory": {"type": "string", "description": "Path to Terraform directory"}
            },
            "required": ["directory"],
        },
    },
    {
        "name": "count_resources_by_type",
        "description": "Count Terraform resources grouped by type",
        "input_schema": {
            "type": "object",
            "properties": {
                "directory": {"type": "string"}
            },
            "required": ["directory"],
        },
    },
    {
        "name": "estimate_monthly_cost",
        "description": "Rough monthly cost estimate based on resource types (heuristic)",
        "input_schema": {
            "type": "object",
            "properties": {
                "directory": {"type": "string"}
            },
            "required": ["directory"],
        },
    },
    {
        "name": "check_security_baseline",
        "description": "Check Terraform resources against a basic security baseline",
        "input_schema": {
            "type": "object",
            "properties": {
                "directory": {"type": "string"}
            },
            "required": ["directory"],
        },
    },
]


# Heuristic cost map (USD/month)
# Heuristic cost map (USD/month)
COST_MAP = {
    "aws_instance": {
        "t2.micro": 8, "t2.small": 17, "t2.medium": 33,
        "t3.micro": 7, "t3.small": 15, "t3.medium": 30, "t3.large": 60,
        "m5.large": 70, "m5.xlarge": 140, "m5.2xlarge": 280,
        "m5.4xlarge": 560, "m5.8xlarge": 1120, "m5.12xlarge": 1680,
        "c5.large": 62, "c5.xlarge": 124, "c5.2xlarge": 248,
        "r5.large": 92, "r5.xlarge": 184, "r5.2xlarge": 368,
    },
    "aws_db_instance": {
        "db.t3.micro": 15, "db.t3.small": 30, "db.t3.medium": 60,
        "db.m5.large": 130, "db.m5.xlarge": 260, "db.m5.2xlarge": 520,
        "db.r5.large": 180, "db.r5.xlarge": 360,
    },
    "aws_s3_bucket": 5,
    "aws_lambda_function": 1,
    "aws_security_group": 0,
    "aws_nat_gateway": 35,
    "aws_load_balancer": 20,
}


def _list_resources(args: Dict[str, Any]) -> Any:
    directory = args.get("directory", "./terraform")
    return parse_terraform_directory(directory)


def _count_by_type(args: Dict[str, Any]) -> Any:
    resources = parse_terraform_directory(args.get("directory", "./terraform"))
    counts = {}
    for r in resources:
        counts[r["type"]] = counts.get(r["type"], 0) + 1
    return counts


def _estimate_cost(args: Dict[str, Any]) -> Any:
    resources = parse_terraform_directory(args.get("directory", "./terraform"))
    total = 0
    breakdown = []
    for r in resources:
        rtype = r["type"]
        cost = 0
        if rtype == "aws_instance":
            instance_type = r.get("attributes", {}).get("instance_type", "t3.small")
            cost = COST_MAP.get("aws_instance", {}).get(instance_type, 50)
        elif rtype == "aws_db_instance":
            cls = r.get("attributes", {}).get("instance_class", "db.t3.small")
            cost = COST_MAP.get("aws_db_instance", {}).get(cls, 30)
        elif rtype in COST_MAP:
            cost = COST_MAP[rtype] if isinstance(COST_MAP[rtype], (int, float)) else 0

        total += cost
        breakdown.append({"resource": r["name"], "type": rtype, "monthly_cost_usd": cost})

    return {"total_monthly_usd": total, "breakdown": breakdown}


def _check_security(args: Dict[str, Any]) -> Any:
    resources = parse_terraform_directory(args.get("directory", "./terraform"))
    issues = []
    for r in resources:
        attrs = r.get("attributes", {})
        if r["type"] == "aws_s3_bucket" and attrs.get("acl") == "public-read":
            issues.append({"resource": r["name"], "issue": "Public S3 bucket"})
        if r["type"] == "aws_security_group" and "0.0.0.0/0" in str(attrs):
            issues.append({"resource": r["name"], "issue": "Open security group"})
    return {"issues_found": len(issues), "issues": issues}


TOOL_DISPATCH = {
    "list_terraform_resources": _list_resources,
    "count_resources_by_type": _count_by_type,
    "estimate_monthly_cost": _estimate_cost,
    "check_security_baseline": _check_security,
}


def execute_tool(tool_name: str, arguments: Dict[str, Any]) -> Any:
    """Dispatch a tool call by name (MCP execution pattern)."""
    if tool_name not in TOOL_DISPATCH:
        raise KeyError(f"Unknown tool: {tool_name}")
    return TOOL_DISPATCH[tool_name](arguments)
