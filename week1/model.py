from dataclasses import dataclass

@dataclass
class ApiStatus:
    base_url:str
    has_api_key:bool
