output "resource_group_name" {
  description = "Nombre del Resource Group aprovisionado"
  value       = azurerm_resource_group.datalake_rg.name
}

output "storage_account_name" {
  description = "Nombre único global del Data Lake ADLS Gen2"
  value       = azurerm_storage_account.datalake.name
}

output "abfss_paths" {
  description = "Rutas ABFSS por capa Medallion para consumo en PySpark / Databricks"
  value = {
    landing = "abfss://${azurerm_storage_data_lake_gen2_filesystem.landing.name}@${azurerm_storage_account.datalake.name}.dfs.core.windows.net/"
    bronze  = "abfss://${azurerm_storage_data_lake_gen2_filesystem.bronze.name}@${azurerm_storage_account.datalake.name}.dfs.core.windows.net/"
    silver  = "abfss://${azurerm_storage_data_lake_gen2_filesystem.silver.name}@${azurerm_storage_account.datalake.name}.dfs.core.windows.net/"
    gold    = "abfss://${azurerm_storage_data_lake_gen2_filesystem.gold.name}@${azurerm_storage_account.datalake.name}.dfs.core.windows.net/"
  }
}

output "key_vault_uri" {
  description = "URI del Azure Key Vault donde se almacenan los secretos del pipeline"
  value       = azurerm_key_vault.kv_retailmax.vault_uri
}

output "log_analytics_workspace_id" {
  description = "ID del workspace de Log Analytics para auditoría y monitoreo"
  value       = azurerm_log_analytics_workspace.logs_retailmax.id
}

output "action_group_id" {
  description = "ID del Action Group configurado para alertas operativas por correo"
  value       = azurerm_monitor_action_group.alerts_retailmax.id
}
