# region TEMPLATE MANAGED
# endregion
# Starts follow.yml of this repository when FFplayx publishes a release. docs/webhook.md describes the tokens and the deployment.
terraform {
  required_version = ">= 1.8"

  required_providers {
    github = {
      source  = "integrations/github"
      version = "~> 6.0"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.0"
    }
  }

  # The state and a saved plan contain both secrets of the relay, so OpenTofu refuses to write either without encryption.
  encryption {
    key_provider "pbkdf2" "passphrase" {
      passphrase = var.state_passphrase
    }
    method "aes_gcm" "passphrase" {
      keys = key_provider.pbkdf2.passphrase
    }
    state {
      method   = method.aes_gcm.passphrase
      enforced = true
    }
    plan {
      method   = method.aes_gcm.passphrase
      enforced = true
    }
  }
}

variable "account_id" {
  description = "The ID of the Cloudflare account that runs the relay"
  type        = string
}

variable "state_passphrase" {
  description = "The passphrase that encrypts the state, of at least 16 characters"
  type        = string
  sensitive   = true
}

variable "target_token" {
  description = "A fine-grained GitHub token with write access to the Actions of this repository alone"
  type        = string
  sensitive   = true
}

resource "random_password" "webhook" {
  length  = 64
  special = false
}

module "webhook" {
  source = "./webhook"

  account_id     = var.account_id
  name           = "ffplayx-packaging-webhook"
  target_token   = var.target_token
  webhook_secret = random_password.webhook.result

  settings = {
    SOURCE_PROVIDER = "github"
    SOURCE_REPO     = "ciuzhienki/ffplayx"
    TARGET_PROVIDER = "github"
    TARGET_REPO     = "ciuzhienki/ffplayx-packaging"
    TARGET_WORKFLOW = "follow.yml"
    TARGET_REF      = "main"
  }
}

provider "github" {
  owner = "ciuzhienki"
}

resource "github_repository_webhook" "release" {
  repository = "ffplayx"
  events     = ["release"]

  configuration {
    url          = module.webhook.url
    content_type = "json"
    secret       = random_password.webhook.result
  }
}

output "url" {
  description = "The address of the relay, for the webhook of the upstream repository"
  value       = module.webhook.url
}
