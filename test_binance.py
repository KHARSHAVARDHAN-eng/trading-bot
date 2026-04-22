import pprint
from binance.client import Client
client = Client("key", "secret", testnet=True)
print(client.API_URL)
# try to see what futures url is
try:
    print(client.FUTURES_URL)
except Exception as e:
    print(e)
