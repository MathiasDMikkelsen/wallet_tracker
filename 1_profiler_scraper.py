import os
from web3 import Web3
from dotenv import load_dotenv

# 1. This tells Python to read your hidden .env file
load_dotenv()

# 2. This grabs your secret Alchemy URL from the .env file
rpc_url = os.getenv("ALCHEMY_POLYGON_RPC_URL")

# 3. This attempts to connect to the Polygon blockchain
print("Attempting to connect to Polygon...")
w3 = Web3(Web3.HTTPProvider(rpc_url))

# 4. This checks if the connection was successful
if w3.is_connected():
    print("Success! Your bot is connected to the Polygon Blockchain!")
else:
    print("Connection failed. Please check the URL in your .env file.")