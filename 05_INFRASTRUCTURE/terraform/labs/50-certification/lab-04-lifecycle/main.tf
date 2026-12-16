terraform {
  required_version = ">= 1.10.0"
}

variable "fail_precondition" {
  description = "Set true only for a negative drill; plan must then fail precondition."
  type        = bool
  default     = false
}

resource "terraform_data" "first" {
  input = "alpha"
  lifecycle {
    precondition {
      condition     = !var.fail_precondition
      error_message = "Negative drill: precondition intentionally failed by fail_precondition=true."
    }
  }
}

resource "terraform_data" "second" {
  input      = "beta"
  depends_on = [terraform_data.first]

  provisioner "local-exec" {
    command = "printf 'local-exec-provisioned' > provisioned.txt"
  }
}

check "first_input_is_safe" {
  assert {
    condition     = terraform_data.first.input != "forbidden"
    error_message = "first input must not be forbidden."
  }
}

output "second_output" {
  value = terraform_data.second.output
}
