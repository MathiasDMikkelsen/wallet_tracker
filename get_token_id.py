import requests
import json

# 1. Paste the slug from the Polymarket URL here
MARKET_SLUG = "january-inflation-annual"

print(f"Searching Polymarket for: {MARKET_SLUG}...\n")

# 2. Query the free Gamma API
url = f"https://gamma-api.polymarket.com/events?slug={MARKET_SLUG}"
response = requests.get(url)

# 3. Extract and print the Token IDs safely
if response.status_code == 200 and len(response.json()) > 0:
    event_data = response.json()[0]
    markets = event_data.get("markets", [])
    
    for market in markets:
        print(f"Market Question: {market.get('question')}")
        
        # Safely load the JSON strings, defaulting to empty lists if they are broken
        try:
            outcomes = json.loads(market.get("outcomes", "[]"))
            tokens = json.loads(market.get("clobTokenIds", "[]"))
            
            # Check if we actually have tokens to print
            if not tokens or len(tokens) == 0:
                print(" - [Market Closed/Invalidated: No Tokens Found]\n")
                continue
                
            # Safely loop through the outcomes, ensuring we don't go out of range
            for i in range(min(len(outcomes), len(tokens))):
                print(f" - '{outcomes[i]}' Token ID: {tokens[i]}")
                
        except json.JSONDecodeError:
            print(" - [Data Error: Could not read tokens for this market]")
            
        print("") # Add a blank line for readability
else:
    print("Market not found. Please double-check the slug!")