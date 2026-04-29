"""
AI-powered infrastructure auditor.
Uses OpenAI with carefully engineered prompts to surface issues in IaC.
Falls back to rule-based analysis if no API key is configured.
"""
import os
import json
import logging
from typing import List, Dict

logger = logging.getLogger("infrasentinel.ai")

SYSTEM_PROMPT = """You are an expert cloud infrastructure auditor specializing in AWS.
You analyze Terraform resources and identify issues across cost, security, and reliability.
Always respond with valid JSON. Be specific and actionable. Reference resource names directly."""

AUDIT_PROMPT_TEMPLATE = """Audit the following Terraform resources with a focus on: {focus}

Resources:
{resources_json}

Return a JSON array of findings. Each finding must have:
- "severity": "high" | "medium" | "low"
- "resource": resource name
- "issue": brief description of the problem
- "recommendation": specific fix

Return ONLY the JSON array, no preamble."""

OPTIMIZATION_PROMPT_TEMPLATE = """Given these Terraform resources and audit findings, suggest 2-3 high-impact optimizations.

Resources:
{resources_json}

Findings:
{findings_json}

Return a JSON array of recommendations. Each must have:
- "title": short title
- "impact": estimated benefit (e.g., "30% cost reduction")
- "effort": "low" | "medium" | "high"
- "details": specific implementation steps

Return ONLY the JSON array."""


def _call_openai(prompt: str, system: str = SYSTEM_PROMPT) -> str:
    """Call OpenAI API with prompt engineering and graceful fallback."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        logger.warning("OPENAI_API_KEY not set, falling back to rule-based analysis")
        return None

    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
            max_tokens=1500,
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"OpenAI call failed: {e}")
        return None


def _rule_based_audit(resources: List[Dict]) -> List[Dict]:
    """Fallback rule-based auditor (no AI required)."""
    findings = []
    for r in resources:
        rtype = r["type"]
        name = r["name"]
        attrs = r.get("attributes", {})

        # EC2 cost rules
        if rtype == "aws_instance":
            instance_type = attrs.get("instance_type", "")
            if any(big in instance_type for big in ["xlarge", "2xlarge", "4xlarge"]):
                findings.append({
                    "severity": "medium",
                    "resource": name,
                    "issue": f"Large instance type '{instance_type}' may be over-provisioned",
                    "recommendation": "Review CloudWatch CPU utilization; consider right-sizing or Spot instances",
                })

        # S3 security rules
        if rtype == "aws_s3_bucket":
            if attrs.get("acl") == "public-read":
                findings.append({
                    "severity": "high",
                    "resource": name,
                    "issue": "S3 bucket has public-read ACL",
                    "recommendation": "Set acl to 'private' and use bucket policies for controlled access",
                })

        # RDS reliability rules
        if rtype == "aws_db_instance":
            if attrs.get("multi_az", "false").lower() == "false":
                findings.append({
                    "severity": "medium",
                    "resource": name,
                    "issue": "RDS instance is not multi-AZ",
                    "recommendation": "Enable multi_az = true for production workloads",
                })

        # Security group rules
        if rtype == "aws_security_group":
            if "0.0.0.0/0" in str(attrs):
                findings.append({
                    "severity": "high",
                    "resource": name,
                    "issue": "Security group allows traffic from 0.0.0.0/0",
                    "recommendation": "Restrict CIDR blocks to known IP ranges",
                })

    return findings


def audit_infrastructure(resources: List[Dict], focus: str = "cost") -> List[Dict]:
    """Run AI-powered audit, falling back to rules if AI unavailable."""
    prompt = AUDIT_PROMPT_TEMPLATE.format(
        focus=focus,
        resources_json=json.dumps(resources, indent=2),
    )

    ai_response = _call_openai(prompt)
    if ai_response:
        try:
            cleaned = ai_response.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
            return json.loads(cleaned)
        except json.JSONDecodeError:
            logger.warning("AI returned invalid JSON, falling back to rules")

    return _rule_based_audit(resources)


def suggest_optimizations(resources: List[Dict], findings: List[Dict]) -> List[Dict]:
    """Generate optimization recommendations using AI."""
    prompt = OPTIMIZATION_PROMPT_TEMPLATE.format(
        resources_json=json.dumps(resources, indent=2),
        findings_json=json.dumps(findings, indent=2),
    )

    ai_response = _call_openai(prompt)
    if ai_response:
        try:
            cleaned = ai_response.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
            return json.loads(cleaned)
        except json.JSONDecodeError:
            pass

    # Fallback recommendations
    return [{
        "title": "Enable Infrastructure as Code best practices",
        "impact": "Improved auditability and reproducibility",
        "effort": "low",
        "details": "Use remote state, enforce tagging, and integrate plan/apply into CI/CD",
    }]
