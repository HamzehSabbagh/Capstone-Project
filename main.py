from flight_search import FlightSearch
from data_manager import DataManager
from notification_manager import NotificationManager

fs = FlightSearch()
dm = DataManager()
nm = NotificationManager()

# fs.get_IATA_codes(dm) #run this code only the first time.

deal = fs.check_prices(dm)

if deal is not None:
    nm.send_msg(deal)
    nm.send_emails(deal, dm)

