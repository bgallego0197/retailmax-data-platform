data "azurerm_client_config" "current" {}

resource "random_string" "suffix" {
  length  = 6
  special = false
  upper   = false
}

# Creamos el resource group
resource "azurerm_resource_group" "datalake_rg" {
  name     = "rg-${var.project_name}-${var.environment}"
  location = var.location

  tags = {
    environment = var.environment
    project     = var.project_name
    ManagedBy   = "Terraform"
  }
}

#Creación Data Lake Storage GEN 2 (ADLS GEN2) y capas medallon

resource "azurerm_storage_account" "datalake" {
  name                     = "st-${var.project_name}-${var.environment}${random_string.suffix.result}"
  resource_group_name      = azurerm_resource_group.datalake_rg.name
  location                 = azurerm_resource_group.datalake_rg.location
  account_tier             = "Standard"
  account_replication_type = "LRS"
  account_kind             = "StorageV2"
  is_hns_enabled           = true #Habilita nombres jerárquicos para Data Lake Storage Gen2

  tags = {
    environment = var.environment
    project     = var.project_name
  }
}

resource "azurerm_role_assignment" "data_engineer_blob_owner" {
  scope                = azurerm_storage_account.datalake.id
  role_definition_name = "Storage Blob Data Owner"
  principal_id         = data.azurerm_client_config.current.object_id
}

resource "azurerm_storage_data_lake_gen2_filesystem" "landing" {
  name               = "landing"
  storage_account_id = azurerm_storage_account.datalake.id
  depends_on         = [azurerm_role_assignment.data_engineer_blob_owner]
}


resource "azurerm_storage_data_lake_gen2_filesystem" "bronze" {

  name               = "bronze"
  storage_account_id = azurerm_storage_account.datalake.id
  depends_on         = [azurerm_role_assignment.data_engineer_blob_owner]
}

resource "azurerm_storage_data_lake_gen2_filesystem" "silver" {

  name               = "silver"
  storage_account_id = azurerm_storage_account.datalake.id
  depends_on         = [azurerm_role_assignment.data_engineer_blob_owner]

}

resource "azurerm_storage_data_lake_gen2_filesystem" "gold" {

  name               = "gold"
  storage_account_id = azurerm_storage_account.datalake.id
  depends_on         = [azurerm_role_assignment.data_engineer_blob_owner]

}

# Gobernanza Fase 5: Rol Analista con acceso de SOLO LECTURA únicamente a la capa Gold
# (Deniega implícitamente acceso directo a landing, bronze y silver)
resource "azurerm_role_assignment" "analyst_gold_reader" {
  count                = var.analyst_principal_id != "" ? 1 : 0
  scope                = "${azurerm_storage_account.datalake.id}/blobServices/default/containers/${azurerm_storage_data_lake_gen2_filesystem.gold.name}"
  role_definition_name = "Storage Blob Data Reader"
  principal_id         = var.analyst_principal_id
}


#Azure Key Value

resource "azurerm_key_vault" "kv_retailmax" {
  name                       = "kv-${var.project_name}-${var.environment}-${random_string.suffix.result}"
  location                   = azurerm_resource_group.datalake_rg.location
  resource_group_name        = azurerm_resource_group.datalake_rg.name
  tenant_id                  = data.azurerm_client_config.current.tenant_id
  sku_name                   = "standard"
  rbac_authorization_enabled = true
  soft_delete_retention_days = 7
}

# Permiso para que Terraform/Admin escriba secretos en el Key Vault
resource "azurerm_role_assignment" "kv_secrets_officer" {
  scope                = azurerm_key_vault.kv_retailmax.id
  role_definition_name = "Key Vault Secrets Officer"
  principal_id         = data.azurerm_client_config.current.object_id
}

# Almacena la llave primaria del Data Lake como secreto (cero credenciales en código)
resource "azurerm_key_vault_secret" "adls_access_key" {
  name         = "adls-primary-access-key"
  value        = azurerm_storage_account.datalake.primary_access_key
  key_vault_id = azurerm_key_vault.kv_retailmax.id
  depends_on   = [azurerm_role_assignment.kv_secrets_officer]
}


#Notificaciones con Action Groups y Azure Log Analytics
resource "azurerm_log_analytics_workspace" "logs_retailmax" {
  name                = "law-${var.project_name}-${var.environment}"
  location            = azurerm_resource_group.datalake_rg.location
  resource_group_name = azurerm_resource_group.datalake_rg.name
  sku                 = "PerGB2018"
  retention_in_days   = 30
}

resource "azurerm_monitor_action_group" "alerts_retailmax" {
  name                = "ag-${var.project_name}-${var.environment}"
  resource_group_name = azurerm_resource_group.datalake_rg.name
  short_name          = "AlertaRetail"

  email_receiver {
    name                    = "Lider de Datos"
    email_address           = var.alert_email
    use_common_alert_schema = true
  }
}