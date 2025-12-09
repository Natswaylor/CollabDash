terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

# Initialize with:
# terraform init

# Plan with:
# terraform plan -var="domain_name=yourdomain.com"

# Apply with:
# terraform apply -var="domain_name=yourdomain.com" -auto-approve
