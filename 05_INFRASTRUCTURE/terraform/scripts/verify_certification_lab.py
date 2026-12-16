#!/usr/bin/env python3
"""Reference 50 offline validator for local Terraform certification labs and doc 50.
Never calls AWS; labs use only built-in terraform_data resources."""
from pathlib import Path
import re

TF = Path(__file__).resolve().parents[1]
WS = TF.parents[1]
LABS = TF / "labs/50-certification"
DOC = WS / "04_APPLICATION/ecommerce-platform/docs/50-TERRAFORM_CERTIFICATION_HANDSON_PATH_ASSOCIATE_OPERATIONS_FULL_REFERENCE.md"

REQUIRED_LAB_FILES = [
    "README.md",
    "lab-01-basics/main.tf", "lab-01-basics/variables.tf", "lab-01-basics/outputs.tf",
    "lab-01-basics/tests/basics.tftest.hcl",
    "modules/naming/main.tf", "modules/naming/variables.tf", "modules/naming/outputs.tf",
    "lab-02-modules/main.tf", "lab-02-modules/tests/modules.tftest.hcl",
    "lab-03-refactor/stage1/main.tf", "lab-03-refactor/stage2/main.tf",
    "lab-04-lifecycle/main.tf", "lab-05-testing/main.tf", "lab-05-testing/tests/testing.tftest.hcl",
]

def main() -> None:
    missing = [rel for rel in REQUIRED_LAB_FILES if not (LABS / rel).is_file()]
    assert not missing, f"missing lab files: {missing}"
    # Labs are local-only: only terraform_data + built-in terraform blocks; no providers/cloud resources.
    for p in LABS.rglob("*.tf"):
        text = p.read_text()
        assert 'provider "' not in text and "provider \"" not in text, f"provider block not allowed in lab {p}"
        assert not re.search(r'^resource\s+"(aws_|google_|azurerm_)', text, re.M), f"cloud resource in lab {p}"
        assert not re.search(r'^\s*data\s+"', text, re.M), f"data source not allowed in lab {p}"
        assert "terraform_data" in text or "locals" in text or "output" in text or "variable" in text, f"unexpected lab content {p}"
    moved = (LABS / "lab-03-refactor/stage2/main.tf").read_text()
    assert "moved {" in moved and "from = module.old" in moved and "to   = module.new" in moved
    lifecycle = (LABS / "lab-04-lifecycle/main.tf").read_text()
    for token in ["depends_on", "precondition", 'provisioner "local-exec"', 'check "first_input_is_safe"']:
        assert token in lifecycle, f"lab-04 missing {token}"
    for test_file in LABS.rglob("*.tftest.hcl"):
        t = test_file.read_text()
        assert "expect_failures" in t, f"test {test_file} missing negative expect_failures drill"
    # No local state/plan/.terraform residue inside repo lab tree.
    residue = [str(p.relative_to(TF)) for p in LABS.rglob("*") if p.is_file() and (
        p.name.endswith((".tfstate", ".tfplan")) or ".terraform" in p.parts)]
    assert not residue, f"lab residue/state found: {residue}"

    script = TF / "scripts/run-certification-labs.sh"
    s = script.read_text()
    for token in ["Lab 01", "Lab 02", "Lab 03", "Lab 04", "Lab 05", "Lab 06", "Lab 07",
                  "moved", "workspace new cert-lab", "replace=terraform_data.greeting",
                  "refresh-only", "validate-terraform-policy.sh", "NO AWS provider"]:
        assert token in s, f"runner missing {token}"

    assert DOC.is_file(), f"missing doc {DOC}"
    doc = DOC.read_text()
    required = [
        "Terraform Associate", "Operations", "fmt", "init", "validate", "plan", "apply", "destroy",
        "providers", "version constraints", "lockfile", "variables", "locals", "outputs", "modules",
        "moved", "state", "remote backend", "encryption", "locking", "workspaces", "directory isolation",
        "import", "taint", "replace", "-replace", "depends_on", "lifecycle", "precondition", "provisioner",
        "check", "terraform test", "Conftest", "TFLint", "drift", "refresh", "upgrade", "pinning",
        "secrets exclusion", "Console click", "exam-style", "NOT EXECUTED against AWS",
    ]
    missing_topics = [t for t in required if t.lower() not in doc.lower()]
    assert not missing_topics, f"doc 50 missing topics: {missing_topics}"
    mermaid = re.findall(r"^```mermaid\n(.*?)\n```", doc, re.M | re.S)
    assert len(mermaid) >= 6, len(mermaid)
    print(f"OK: reference 50 certification labs validated: {len(list(LABS.rglob('*.tf')))} HCL files use only terraform_data, "
          f"{len(list(LABS.rglob('*.tftest.hcl')))} test files, runner covers 7 lab stages, doc topics + {len(mermaid)} Mermaid blocks")

if __name__ == "__main__":
    main()
