from week1.client import get_api_status

def main():
    apiStatus=get_api_status()
    print("BASE_URL:",apiStatus.base_url)
    print("API_KEY EXISTS:",apiStatus.has_api_key)

if __name__ == "__main__":
    main()
