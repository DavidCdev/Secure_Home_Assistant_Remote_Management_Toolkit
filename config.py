from pydantic import BaseModel, HttpUrl
from typing import List, Optional

class RelayConfig(BaseModel):
    host: str
    port: int = 8443
    token: str

class InstanceConfig(BaseModel):
    name: str
    host: str
    token: str
    verify_tls: bool = True
    tags: Optional[List[str]] = []

class AppConfig(BaseModel):
    relay: RelayConfig
    instances: List[InstanceConfig]
