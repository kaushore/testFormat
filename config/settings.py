from pydantic_settings import BaseSettings, SettingsConfigDict
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient

class Settings(BaseSettings):
    client_id: str
    client_secret: str
    tenant_id: str
    user_email: str
    azure_blob_connection_string: str
    azure_blob_container: str
    database_url: str
    base_prefix: str
    key_vault_name: str
    azure_keyvault_client_id: str
    ml_agent_base_url: str

    model_config = SettingsConfigDict(env_file=".env")

    @property
    def secret_client(self):
        key_vault_url = f"https://{self.key_vault_name}.vault.azure.net"
        credential = DefaultAzureCredential(managed_identity_client_id=self.azure_keyvault_client_id)
        return SecretClient(vault_url=key_vault_url, credential=credential)

settings = Settings()
