variable "location" {
  type    = string
  default = "australiaeast"
}

variable "prefix" {
  type    = string
  default = "lakehouse"
  validation {
    condition     = can(regex("^[a-z][a-z0-9]{0,13}$", var.prefix))
    error_message = "Use 1–14 lower-case letters or digits, starting with a letter."
  }
}

variable "tags" {
  type = map(string)
  default = {
    project    = "energy-insight"
    managed_by = "terraform"
  }
}
