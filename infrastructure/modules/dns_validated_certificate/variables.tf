variable "domain_name" {
  type        = string
  description = "The primary domain name (Common Name) for the certificate."
}

variable "subject_alternative_names" {
  type        = list(string)
  description = "A list of Subject Alternative Names (SANs)."
  default     = []
}
