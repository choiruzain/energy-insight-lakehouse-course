terraform {
  required_version = ">= 1.6"
  required_providers {
    databricks = {
      source  = "databricks/databricks"
      version = "~> 1.70"
    }
  }
}

provider "databricks" {
  # Sign in with the Databricks CLI and select DATABRICKS_CONFIG_PROFILE.
}
