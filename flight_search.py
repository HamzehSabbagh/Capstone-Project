import os, requests
from dotenv import load_dotenv
from flight_data import FlightData
from datetime import datetime

load_dotenv()

class FlightSearch:
    def __init__(self):
        self.flight_api_key = os.getenv("FLIGHT_API_KEY")
        self.flight_api_secret_key = os.getenv("FLIGHT_SECRET_API_KEY")
        self.original_location = os.getenv("LOCATION")
        self.token = None

        self.token_endpoint = "https://test.api.amadeus.com/v1/security/oauth2/token"
        self.locations_endpoint = "https://test.api.amadeus.com/v1/reference-data/locations"
        self.flight_offers_endpoint = "https://test.api.amadeus.com/v2/shopping/flight-offers"

    def token_request(self):
        token_authentication_data = {
            "grant_type": "client_credentials",
            "client_id": self.flight_api_key,
            "client_secret": self.flight_api_secret_key
        }

        headers = {
            "Content-Type": "application/x-www-form-urlencoded"
        }

        response = requests.post(
            url=self.token_endpoint,
            data=token_authentication_data,
            headers=headers
        )

        self.token = response.json()["access_token"]

    def get_IATA_codes(self, dm):
        self.token_request()

        headers = {"Authorization": f"Bearer {self.token}"}

        for row in dm.get_cities():
            city = row["city"]
            row_id = row["id"]

            params = {
                "keyword": city,
                "subType": "CITY"
            }

            response = requests.get(
                url=self.locations_endpoint,
                params=params,
                headers=headers
            )

            data = response.json()

            if not data.get("data"):
                print(f"No IATA code found for '{city}'. Skipping.")
                continue

            IATA_codes = data["data"][0]["iataCode"]
            dm.insert_IATA_code(row_id=row_id, data=IATA_codes)

    def check_prices(self, dm):
        self.token_request()

        current_time = datetime.now()
        today = current_time.strftime("%Y-%m-%d")

        headers = {"Authorization": f"Bearer {self.token}"}

        for row in dm.get_cities():

            # 1️⃣ Skip cities that still don't have an IATA code in the sheet
            if not row.get("iataCode"):
                print(f"Skipping {row['city']} – no IATA code in sheet.")
                continue

            params = {
                "originLocationCode": self.original_location,
                "destinationLocationCode": row["iataCode"],
                "departureDate": today,
                "adults": 1
            }

            response = requests.get(
                url=self.flight_offers_endpoint,
                params=params,
                headers=headers
            )

            data = response.json()


            if not data.get("data"):
                print(f"No flights found from AMM to {row['iataCode']} ({row['city']}) on {today}. Skipping.")
                continue

            price = float(data["data"][0]["price"]["total"])

            if price < float(row["lowestPrice"]):
                offer = data["data"][0]
                origin = "AMM"
                destination = row["iataCode"]
                out_date = offer["itineraries"][0]["segments"][0]["departure"]["at"].split("T")[0]
                return_date = None

                flight_info = FlightData(
                    price=price,
                    origin=origin,
                    destination=destination,
                    out_date=out_date,
                    return_date=return_date
                )

                return flight_info

        return None