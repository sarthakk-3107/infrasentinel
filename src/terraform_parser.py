"""
Lightweight Terraform HCL parser.
Extracts resource blocks for AI analysis without requiring full HCL parsing.
"""
import os
import re
from typing import List, Dict


RESOURCE_REGEX = re.compile(
    r'resource\s+"([^"]+)"\s+"([^"]+)"\s*\{([^}]*)\}',
    re.DOTALL
)
ATTR_REGEX = re.compile(r'(\w+)\s*=\s*"?([^"\n]+)"?')


def parse_terraform_file(filepath: str) -> List[Dict]:
    """Parse a single .tf file and extract resource blocks."""
    with open(filepath, 'r') as f:
        content = f.read()

    resources = []
    for match in RESOURCE_REGEX.finditer(content):
        resource_type = match.group(1)
        resource_name = match.group(2)
        body = match.group(3)

        attrs = {}
        for attr_match in ATTR_REGEX.finditer(body):
            key = attr_match.group(1).strip()
            value = attr_match.group(2).strip().rstrip('"').lstrip('"')
            attrs[key] = value

        resources.append({
            "type": resource_type,
            "name": resource_name,
            "attributes": attrs,
            "source_file": os.path.basename(filepath),
        })

    return resources


def parse_terraform_directory(directory: str) -> List[Dict]:
    """Parse all .tf files in a directory."""
    if not os.path.isdir(directory):
        return []

    all_resources = []
    for filename in os.listdir(directory):
        if filename.endswith('.tf'):
            filepath = os.path.join(directory, filename)
            all_resources.extend(parse_terraform_file(filepath))

    return all_resources
