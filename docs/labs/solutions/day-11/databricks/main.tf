# Terraform owns this schema. Destroy also removes all its tables.
resource "databricks_schema" "tf_lab" {
  catalog_name  = "workspace"
  name          = "tf_lab"
  force_destroy = true
}

resource "databricks_volume" "landing" {
  catalog_name = databricks_schema.tf_lab.catalog_name
  schema_name  = databricks_schema.tf_lab.name
  name         = "landing"
  volume_type  = "MANAGED"
}

# Add values with databricks secrets put-secret as in Days 8–9.
resource "databricks_secret_scope" "tf_lab" {
  name = "tf-lab"
}
