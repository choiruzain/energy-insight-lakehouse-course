import pytest

from sprint_kit.scan import UnsafeContent, assert_clean, find_secrets

# Fake keys are split in two so the full key never appears in the file:
# GitHub's push protection blocks pushes that contain anything key-shaped.
UNSAFE = {
    "openai_key": "key = sk-" + "proj-abcdefghijklmnopqrstuvwx1234",
    "aws_key": "AKIA" + "ABCDEFGHIJKLMNOP",
    "azure_key": "api-key: 0123456789abcdef0123456789abcdef",
    "email": "contact me at someone.name@example.com",
    "guid": "subscription 12345678-1234-1234-1234-123456789abc",
    "azure_databricks_url": "https://adb-1234567890123456.7.azuredatabricks.net/",
    "databricks_url": "open https://dbc-ab12cd34-ef56.cloud.databricks.com/",
    "databricks_token": "token dapi" + "0123456789abcdef0123456789abcdef",
}


@pytest.mark.parametrize("name", sorted(UNSAFE))
def test_flags_unsafe(name):
    assert find_secrets(UNSAFE[name]), name


def test_clean_text_passes():
    text = (
        "Open the Catalog page and create schema `grid`.\n"
        "Code: https://github.com/choiruzain/energy-insight-lakehouse\n"
        "Prices reached $17,500 per MWh on 12 June 2025.\n"
    )
    assert find_secrets(text) == []


def test_reports_line_number():
    findings = find_secrets("line one\nline two has a@b.com\n")
    assert findings[0][0] == 2


def test_assert_clean_raises(tmp_path):
    f = tmp_path / "day.md"
    f.write_text("hello\nme@example.com\n")
    with pytest.raises(UnsafeContent) as e:
        assert_clean(f)
    assert "day.md" in str(e.value) and "line 2" in str(e.value)


def test_package_versions_are_not_emails():
    assert find_secrets("brew install python@3.12 openjdk@21") == []


@pytest.mark.parametrize("text", [
    "endpoint https://my-energy-oai.openai.azure.com/",
    "search https://grid-search.search.windows.net",
    "Account" + "Key=Zm9vYmFyYmF6cXV4Zm9vYmFyYmF6cXV4Zm9vYmFyYmF6cXV4Zm9vYmFy==",
    "https://acct.blob.core.windows.net/raw?sv=2024&" + "sig=abcDEF123%2Bxyz",
])
def test_flags_azure_secrets_and_endpoints(text):
    assert find_secrets(text)
