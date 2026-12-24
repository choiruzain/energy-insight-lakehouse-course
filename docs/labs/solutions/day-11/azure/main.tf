data "azurerm_client_config" "current" {}

# Reduce global name collisions locally at no cost.
resource "random_string" "suffix" {
  length  = 6
  lower   = true
  upper   = false
  special = false
}

# Group the lab resources at no extra charge.
resource "azurerm_resource_group" "lab" {
  name     = "rg-${var.prefix}-tf"
  location = var.location
  tags     = var.tags
}

# Store raw files in ADLS Gen2, billed by GB-month and operations.
resource "azurerm_storage_account" "lake" {
  name                            = "st${var.prefix}${random_string.suffix.result}"
  resource_group_name             = azurerm_resource_group.lab.name
  location                        = var.location
  account_kind                    = "StorageV2"
  account_tier                    = "Standard"
  account_replication_type        = "LRS"
  is_hns_enabled                  = true
  min_tls_version                 = "TLS1_2"
  allow_nested_items_to_be_public = false
  shared_access_key_enabled       = false
  default_to_oauth_authentication = true
  tags                            = var.tags
}

# Separate incoming data, charged at the account's storage rates.
resource "azurerm_storage_data_lake_gen2_filesystem" "landing" {
  name               = "landing"
  storage_account_id = azurerm_storage_account.lake.id
}

# Protect future secrets, billed per operation.
resource "azurerm_key_vault" "lab" {
  name                       = "kv-${var.prefix}-${random_string.suffix.result}"
  resource_group_name        = azurerm_resource_group.lab.name
  location                   = var.location
  tenant_id                  = data.azurerm_client_config.current.tenant_id
  sku_name                   = "standard"
  rbac_authorization_enabled = true
  purge_protection_enabled   = false
  soft_delete_retention_days = 7
  tags                       = var.tags
}

# Orchestrate ingestion, billed by activity runs and data movement.
resource "azurerm_data_factory" "lab" {
  name                = "adf-${var.prefix}-${random_string.suffix.result}"
  resource_group_name = azurerm_resource_group.lab.name
  location            = var.location
  tags                = var.tags
  identity {
    type = "SystemAssigned"
  }
}

# Allow factory writes without keys, with no charge for the role.
resource "azurerm_role_assignment" "writer" {
  scope                = azurerm_storage_account.lake.id
  role_definition_name = "Storage Blob Data Contributor"
  principal_id         = azurerm_data_factory.lab.identity[0].principal_id
}

# Host processing jobs, billed for compute when they run.
resource "azurerm_databricks_workspace" "lab" {
  name                        = "dbw-${var.prefix}-tf"
  managed_resource_group_name = "rg-${var.prefix}-tf-managed"
  resource_group_name         = azurerm_resource_group.lab.name
  location                    = var.location
  sku                         = "premium"
  tags                        = var.tags
}
