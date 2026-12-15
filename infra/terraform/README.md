# Infraestructura como Código (IaC) — RetailMax Data Platform

## 1. Justificación de Arquitectura y Herramienta
Se seleccionó **Terraform** sobre **Microsoft Azure** para aprovisionar de forma declarativa, reproducible y versionada el ecosistema de datos de RetailMax:
- **Separación de entornos:** Mediante archivos `.tfvars` independientes (`dev.tfvars` y `prod.tfvars`) sin duplicar código HCL.
- **Estado Remoto:** Configurado mediante backend en Azure Storage (`azurerm`) para evitar guardar `terraform.tfstate` en Git y habilitar bloqueo de estado en equipo.
- **Seguridad Zero-Secret:** Las llaves de acceso del Data Lake se inyectan directamente en **Azure Key Vault** sin exponerse en el repositorio.

## 2. Inventario de Recursos Aprovisionados

| Recurso Azure | Nomenclatura | Región | Propósito en la Solución |
| :--- | :--- | :--- | :--- |
| **Resource Group** | `rg-retailmax-{env}` | `eastus2` | Contenedor lógico y ciclo de vida unificado de la plataforma. |
| **ADLS Gen2 (StorageV2)** | `stretailmax{env}{suffix}` | `eastus2` | Data Lake con *Hierarchical Namespace* (`is_hns_enabled = true`) para almacenamiento Delta/Parquet. |
| **Filesystems Medallion** | `landing`, `bronze`, `silver`, `gold` | `eastus2` | Aislamiento físico por capa de calidad y gobierno de datos. |
| **Azure Key Vault** | `kv-retailmax-{env}-{suffix}` | `eastus2` | Almacenamiento cifrado de secretos (`adls-primary-access-key`) con control RBAC. |
| **Log Analytics Workspace** | `law-retailmax-{env}` | `eastus2` | Recolección centralizada de logs de auditoría y métricas operativas. |
| **Monitor Action Group** | `ag-retailmax-{env}` | `eastus2` | Canal de notificación por correo electrónico ante fallos o anomalías de volumen. |
| **Role Assignments (RBAC)** | `Storage Blob Data Owner` / `Reader` | `eastus2` | Principio de mínimo privilegio: Ingeniero con control total; Analista limitado a lectura en `gold`. |
| **Azure Databricks** *(Opcional)* | `dbw-retailmax-{env}` | `eastus2` | Cómputo Spark distribuido (desactivado en `dev` para optimizar costos usando Databricks Free Edition). |

## 3. Instrucciones de Despliegue y Validación

### Validación local sin costo (Lint & Validate)
```bash
cd infra/terraform
terraform fmt -check -recursive
terraform init -backend=false
terraform validate