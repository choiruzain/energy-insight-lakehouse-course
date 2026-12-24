data "databricks_current_user" "me" {}

locals {
  folder = "/Users/${data.databricks_current_user.me.user_name}/tf_lab"
}

resource "databricks_notebook" "land" {
  path   = "${local.folder}/day12_land"
  source = "${path.module}/../../notebooks/day12_land.py"
}

resource "databricks_notebook" "build" {
  path   = "${local.folder}/day12_build"
  source = "${path.module}/../../notebooks/day12_build.py"
}

# Omit cluster settings to use serverless compute on demand.
resource "databricks_job" "tf_land_and_build" {
  name                = "tf_land_and_build"
  max_concurrent_runs = 1
  depends_on          = [databricks_volume.landing]

  task {
    task_key = "land"
    notebook_task {
      notebook_path   = databricks_notebook.land.path
      base_parameters = { months = "202506" }
    }
  }

  task {
    task_key = "build"
    depends_on {
      task_key = "land"
    }
    notebook_task {
      notebook_path   = databricks_notebook.build.path
      base_parameters = { months = "202506" }
    }
  }
}

output "job_id" {
  value = databricks_job.tf_land_and_build.id
}
