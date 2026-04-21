import os
import json
import sqlite3
from web3 import Web3
from dotenv import load_dotenv

# 1. Connect to Blockchain
load_dotenv()
ALCHEMY_URL = os.getenv("ALCHEMY_POLYGON_RPC_URL")
w3 = Web3(Web3.HTTPProvider(ALCHEMY_URL))

CTF_CONTRACT = Web3.to_checksum_address("0x4D97DCd97eC945f40cF65F87097ACe5EA0476045")
minimal_abi = json.loads("""[{"anonymous":false,"inputs":[{"indexed":true,"internalType":"address","name":"operator","type":"address"},{"indexed":true,"internalType":"address","name":"from","type":"address"},{"indexed":true,"internalType":"address","name":"to","type":"address"},{"indexed":false,"internalType":"uint256","name":"id","type":"uint256"},{"indexed":false,"internalType":"uint256","name":"value","type":"uint256"}],"name":"TransferSingle","type":"event"}]""")
contract = w3.eth.contract(address=CTF_CONTRACT, abi=minimal_abi)

# 2. Connect to Database
DB_PATH = 'data/polymarket_wallets.db'
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# ---------------------------------------------------------
# 3. PASTE YOUR PAST WINNING TOKEN IDs HERE
# You can add as many as you want separated by commas.
# ---------------------------------------------------------
WINNING_TOKEN_IDS = [
    64575112906857627673396031002364315784778510108272214779568803819416675082435, #1: Iran x US peace deal by April 30th
    24918067747661759048720135607687934209172945708698786072564741153847301974566, #2: Maduro out by Jan 31st
    16615878769673384167929477377853480343169830037043821933967995321252596015328, #3: Khameni out in 2026
    65741574801229586608638068603746290198737096176008836031498361619593304880051, #4: Will US and Isreal strike Iran by Feb 28th, 2026?
    67196939217103644589501940821595362315561060320612047495301733256812652376893, #5: Will annual inflation increase by 2.9% or more in January 2026?
]

# 4. Set the Block Range
# NOTE: For real profiling, you want to scan days or weeks of data.
# For testing right now with Alchemy's free tier, we will just scan the last 1000 blocks (~35 mins)
latest_block = w3.eth.block_number
start_block = latest_block - 1000 
chunk_size = 10

print(f"Starting Master Scrape: {len(WINNING_TOKEN_IDS)} Markets.")
print(f"Scanning blocks {start_block} to {latest_block}...\n")

# 5. The Master Loop
for token_id in WINNING_TOKEN_IDS:
    print(f"--- Scraping Market Token: {str(token_id)[:8]}... ---")
    
    new_wallets = 0
    repeat_winners = 0

    for current_start in range(start_block, latest_block, chunk_size):
        current_end = min(current_start + chunk_size - 1, latest_block)
        
        try:
            logs = contract.events.TransferSingle.get_logs(
                from_block=current_start,
                to_block=current_end,
                argument_filters={'id': token_id}
            )
            
            for log in logs:
                buyer = log['args']['to']
                block_num = log['blockNumber']
                
                if buyer != "0x0000000000000000000000000000000000000000":
                    
                    # A. Check if this wallet is already in the database
                    cursor.execute("SELECT markets_won FROM wallet_profiles WHERE wallet_address = ?", (buyer,))
                    result = cursor.fetchone()
                    
                    if result is None:
                        # NEW WALLET: Insert it with a score of 1
                        cursor.execute("INSERT INTO wallet_profiles (wallet_address, markets_won) VALUES (?, 1)", (buyer,))
                        new_wallets += 1
                    else:
                        # REPEAT WINNER (ORACLE): Check if they already won THIS specific token to avoid double-counting
                        cursor.execute("SELECT 1 FROM trades WHERE wallet_address = ? AND token_id = ?", (buyer, str(token_id)))
                        has_traded_this = cursor.fetchone()
                        
                        if not has_traded_this:
                            # They won a PREVIOUS market, and now they are winning THIS one too! Increase their score.
                            cursor.execute("UPDATE wallet_profiles SET markets_won = markets_won + 1 WHERE wallet_address = ?", (buyer,))
                            repeat_winners += 1
                    
                    # B. Always log the specific trade event
                    cursor.execute("INSERT OR IGNORE INTO trades (wallet_address, token_id, block_number) VALUES (?, ?, ?)", (buyer, str(token_id), block_num))
                    
        except Exception as e:
            pass # Silently skip Alchemy chunk errors to keep the loop moving

    print(f"    Found {new_wallets} new wallets.")
    print(f"    Found {repeat_winners} repeat Oracle wallets!\n")

# 6. Save everything to the database
conn.commit()
conn.close()

print("Master Scrape Complete! Run '3_profile_analyzer.py' to see your top Oracles.")