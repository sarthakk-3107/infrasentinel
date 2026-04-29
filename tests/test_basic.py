"""Basic tests for InfraSentinel."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from terraform_parser import parse_terraform_directory
from ai_auditor import _rule_based_audit
from mcp_tools import execute_tool, MCP_TOOLS


def test_parser_finds_resources():
    resources = parse_terraform_directory("./terraform")
    assert len(resources) > 0, "Parser should find resources in sample terraform"
    types = {r["type"] for r in resources}
    assert "aws_instance" in types
    assert "aws_s3_bucket" in types
    print(f"  [PASS] Parser found {len(resources)} resources")


def test_rule_based_audit_finds_issues():
    resources = parse_terraform_directory("./terraform")
    findings = _rule_based_audit(resources)
    assert len(findings) > 0, "Rule-based audit should flag issues"
    severities = {f["severity"] for f in findings}
    assert "high" in severities, "Should flag at least one high-severity issue"
    print(f"  [PASS] Audit produced {len(findings)} findings")


def test_mcp_tools_listed():
    assert len(MCP_TOOLS) >= 4, "Should expose at least 4 MCP tools"
    tool_names = {t["name"] for t in MCP_TOOLS}
    assert "estimate_monthly_cost" in tool_names
    print(f"  [PASS] MCP exposes {len(MCP_TOOLS)} tools")


def test_mcp_cost_estimate():
    result = execute_tool("estimate_monthly_cost", {"directory": "./terraform"})
    assert "total_monthly_usd" in result
    assert result["total_monthly_usd"] > 0
    print(f"  [PASS] Cost estimate: ${result['total_monthly_usd']}/mo")


def test_mcp_security_check():
    result = execute_tool("check_security_baseline", {"directory": "./terraform"})
    assert result["issues_found"] >= 2, "Should find public S3 and open SG"
    print(f"  [PASS] Security check found {result['issues_found']} issues")


if __name__ == "__main__":
    print("Running InfraSentinel tests...")
    test_parser_finds_resources()
    test_rule_based_audit_finds_issues()
    test_mcp_tools_listed()
    test_mcp_cost_estimate()
    test_mcp_security_check()
    print("\nAll tests passed.")
