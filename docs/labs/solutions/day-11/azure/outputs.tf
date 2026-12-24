output "resource_group" {
  value = azurerm_resource_group.lab.name
}

output "storage_account_name" {
  value = azurerm_storage_account.lake.name
}

output "key_vault_uri" {
  value = azurerm_key_vault.lab.vault_uri
}

output "data_factory_name" {
  value = azurerm_data_factory.lab.name
}

output "databricks_workspace_url" {
  value = azurerm_databricks_workspace.lab.workspace_url
}
