from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1] / "docs/labs/solutions"
BASE = ROOT / "day-11"


def test_public_configuration():
    files = list(ROOT.glob("day-1[12]/**/*.tf"))
    assert len(files) >= 9
    example = BASE / "azure/terraform.tfvars.example"
    assert set(re.findall(r"^(\w+)\s*=", example.read_text(), re.M)) == {
        "location", "prefix"
    }
    for path in [*files, example]:
        body = path.read_text()
        assert not re.search(r"(?i)[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}", body)
        assert "https://" not in body.replace('"https://www.aemo.com.au/"', '')
        assert not re.search(
            r'(?i)\b(token|password|client_secret|subscription_id)"?\s*=', body
        ), path


def test_safe_defaults():
    for folder, settings in {
        "azure": {
            "resource_provider_registrations": '"none"',
            "is_hns_enabled": "true",
            "shared_access_key_enabled": "false",
            "allow_nested_items_to_be_public": "false",
            "rbac_authorization_enabled": "true",
        },
        "databricks": {"force_destroy": "true"},
    }.items():
        body = "\n".join(p.read_text() for p in (BASE / folder).glob("*.tf"))
        for key, value in settings.items():
            assert re.search(rf"(?m)^\s*{key}\s*=\s*{value}\s*$", body)


def test_provider_constraints():
    for provider, major in [("azurerm", 4), ("random", 3), ("databricks", 1)]:
        folder = "databricks" if major == 1 else "azure"
        body = (BASE / folder / "versions.tf").read_text()
        assert re.search(rf'{provider}\s*=\s*{{[^}}]*version\s*=\s*"~> {major}\.', body)
