@description('Azure region for all resources')
param location string = resourceGroup().location

@description('Base name used for generated resources')
param projectName string = 'finpulseradar'

@description('Environment suffix (dev, test, prod)')
param environment string = 'dev'

var storageAccountName = toLower(replace('${projectName}${environment}sa', '-', ''))
var keyVaultName = toLower('${projectName}-${environment}-kv')
var containerEnvName = '${projectName}-${environment}-cae'

resource storageAccount 'Microsoft.Storage/storageAccounts@2023-05-01' = {
  name: take(storageAccountName, 24)
  location: location
  sku: {
    name: 'Standard_LRS'
  }
  kind: 'StorageV2'
  properties: {
    isHnsEnabled: true
    minimumTlsVersion: 'TLS1_2'
    supportsHttpsTrafficOnly: true
    allowBlobPublicAccess: false
  }
}

resource lakehouseContainer 'Microsoft.Storage/storageAccounts/blobServices/containers@2023-05-01' = {
  name: '${storageAccount.name}/default/lakehouse'
  properties: {
    publicAccess: 'None'
  }
}

resource keyVault 'Microsoft.KeyVault/vaults@2023-07-01' = {
  name: take(keyVaultName, 24)
  location: location
  properties: {
    tenantId: subscription().tenantId
    sku: {
      family: 'A'
      name: 'standard'
    }
    enableRbacAuthorization: true
    enableSoftDelete: true
    softDeleteRetentionInDays: 7
    publicNetworkAccess: 'Enabled'
  }
}

resource containerAppsEnv 'Microsoft.App/managedEnvironments@2024-03-01' = {
  name: containerEnvName
  location: location
  properties: {}
}

output storageAccountName string = storageAccount.name
output lakehouseContainerName string = 'lakehouse'
output keyVaultName string = keyVault.name
output containerAppsEnvironmentName string = containerAppsEnv.name

