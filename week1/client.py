from week1.config import api_base_url,api_key
from week1.model import ApiStatus

def get_api_status()->ApiStatus:
    apiStatus=ApiStatus(base_url=api_base_url,has_api_key=api_key is not None)
    return apiStatus
