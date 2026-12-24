output "schema_full_name" {
  value = databricks_schema.tf_lab.id
}

output "volume_path" {
  value = databricks_volume.landing.volume_path
}
