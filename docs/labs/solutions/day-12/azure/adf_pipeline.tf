# Plan only. Data Factory charges per activity run and data movement hour.
# Linked services and datasets describe connections without moving data.
resource "azurerm_data_factory_linked_custom_service" "web" {
  name            = "AemoWeb"
  data_factory_id = azurerm_data_factory.lab.id
  type            = "HttpServer"
  type_properties_json = jsonencode({
    url                = "https://www.aemo.com.au/"
    authenticationType = "Anonymous"
  })
}

# With no key or service principal, AzureBlobFS uses the factory identity.
resource "azurerm_data_factory_linked_custom_service" "lake" {
  name            = "Lake"
  data_factory_id = azurerm_data_factory.lab.id
  type            = "AzureBlobFS"
  type_properties_json = jsonencode({
    url = azurerm_storage_account.lake.primary_dfs_endpoint
  })
}

# The Azure job owns its compute. Its identity permissions and ADLS input
# must be set up separately. The Free Edition job runs independently.
resource "azurerm_data_factory_linked_custom_service" "jobs" {
  name            = "AzureJobs"
  data_factory_id = azurerm_data_factory.lab.id
  type            = "AzureDatabricks"
  type_properties_json = jsonencode({
    domain              = format("%s//%s", "https:", azurerm_databricks_workspace.lab.workspace_url)
    authentication      = "MSI"
    workspaceResourceId = azurerm_databricks_workspace.lab.id
  })
}

# Resolve the HTTP path for each regional CSV.
resource "azurerm_data_factory_custom_dataset" "source" {
  name            = "AemoCsv"
  data_factory_id = azurerm_data_factory.lab.id
  type            = "DelimitedText"
  parameters      = { file = "" }
  linked_service {
    name = azurerm_data_factory_linked_custom_service.web.name
  }
  type_properties_json = jsonencode({
    firstRowAsHeader = true
    location = {
      type = "HttpServerLocation"
      relativeUrl = {
        type  = "Expression"
        value = "@concat('aemo/data/nem/priceanddemand/', dataset().file)"
      }
    }
  })
}

# Preserve the source name in the landing filesystem.
resource "azurerm_data_factory_custom_dataset" "sink" {
  name            = "LandingCsv"
  data_factory_id = azurerm_data_factory.lab.id
  type            = "DelimitedText"
  parameters      = { file = "" }
  linked_service {
    name = azurerm_data_factory_linked_custom_service.lake.name
  }
  type_properties_json = jsonencode({
    firstRowAsHeader = true
    location = {
      type       = "AzureBlobFSLocation"
      fileSystem = azurerm_storage_data_lake_gen2_filesystem.landing.name
      folderPath = "aemo"
      fileName   = { type = "Expression", value = "@dataset().file" }
    }
  })
}

locals {
  csv_parameters = {
    file = {
      type  = "Expression"
      value = "@concat('PRICE_AND_DEMAND_202506_', item(), '.csv')"
    }
  }
}

# Run the Azure job only after all five chargeable copies succeed.
resource "azurerm_data_factory_pipeline" "daily" {
  name            = "LandAndBuild"
  data_factory_id = azurerm_data_factory.lab.id
  parameters      = { job_id = "" }
  activities_json = jsonencode([
    {
      name = "Regions"
      type = "ForEach"
      typeProperties = {
        items = {
          type  = "Expression"
          value = "@createArray('NSW1','QLD1','VIC1','SA1','TAS1')"
        }
        activities = [{
          name = "Land"
          type = "Copy"
          inputs = [{
            type          = "DatasetReference"
            referenceName = azurerm_data_factory_custom_dataset.source.name
            parameters    = local.csv_parameters
          }]
          outputs = [{
            type          = "DatasetReference"
            referenceName = azurerm_data_factory_custom_dataset.sink.name
            parameters    = local.csv_parameters
          }]
          typeProperties = {
            source = {
              type = "DelimitedTextSource"
              storeSettings = {
                type              = "HttpReadSettings"
                requestMethod     = "GET"
                additionalHeaders = "User-Agent: Mozilla/5.0"
              }
            }
            sink = {
              type          = "DelimitedTextSink"
              storeSettings = { type = "AzureBlobFSWriteSettings" }
            }
          }
        }]
      }
    },
    {
      name      = "Build"
      type      = "DatabricksJob"
      dependsOn = [{ activity = "Regions", dependencyConditions = ["Succeeded"] }]
      linkedServiceName = {
        type          = "LinkedServiceReference"
        referenceName = azurerm_data_factory_linked_custom_service.jobs.name
      }
      typeProperties = {
        jobId = { type = "Expression", value = "@pipeline().parameters.job_id" }
      }
    }
  ])
}
