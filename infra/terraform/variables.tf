variable "project_name" {
  description = "Nombre del grupo"
  type        = string
  default     = "retailmax"
}

variable "location" {
  description = "Ubicación del proveedor"
  type        = string
  default     = "eastus2"
}

variable "environment" {
  description = "Entorno de despliegue (dev, prod)"
  type        = string

  validation {
    condition     = contains(["dev", "prod"], var.environment)
    error_message = "El entorno debe ser 'dev' o 'prod'."
  }
}

variable "analyst_principal_id" {
  description = "Object ID en Entra ID del usuario o grupo con rol Analista (solo lectura en Gold)"
  type        = string
  default     = ""
}

variable "alert_email" {
  description = "Dirección de correo electrónico para alertas"
  type        = string
  default     = ""
}

