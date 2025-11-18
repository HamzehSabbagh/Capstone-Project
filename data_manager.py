import os, requests
from dotenv import load_dotenv

load_dotenv()

class DataManager:
    def __init__(self):
        self.sheet_authentication = os.getenv("AUTHENTICATION_KEY")
        self.headers = {"Authorization": f"Bearer {self.sheet_authentication}"}

        self.sheet_endpoint = "https://api.sheety.co/1885a29e8eeb2c99dea5119d43ce2468/myFlightDeals/prices"
        self.sheet_email_endpoint = "https://api.sheety.co/1885a29e8eeb2c99dea5119d43ce2468/myFlightDeals/users"


    def get_cities(self):
        response = requests.get(url=self.sheet_endpoint, headers=self.headers)
        return response.json()["prices"]

    def insert_IATA_code(self, row_id, data):
        put_url = f"{self.sheet_endpoint}/{row_id}"

        body = {
            "price": {
                "iataCode": data
            }
        }

        response = requests.put(url=put_url, json=body, headers=self.headers)

    def get_customer_emails(self):
        response = requests.get(url=self.sheet_email_endpoint, headers=self.headers)

        return response.json()["users"]