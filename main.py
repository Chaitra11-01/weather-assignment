import json
import asyncio
import aiohttp
import os
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("API_KEY")

BASE_URL = "http://api.openweathermap.org/data/2.5/weather"

# AI-generated apology function
def generate_apology(name, city, weather):
    return f"Hi {name}, your order to {city} is delayed due to {weather}. We appreciate your patience!"

# Fetch weather for one city
async def fetch_weather(session, order):
    city = order["city"]
    params = {
        "q": city,
        "appid": API_KEY
    }

    try:
        async with session.get(BASE_URL, params=params) as response:
            data = await response.json()

            if response.status != 200:
                print(f"Error for city {city}: {data}")
                return order

            weather_main = data["weather"][0]["main"]

            if weather_main in ["Rain", "Snow", "Extreme", "Clouds"]:
                order["status"] = "Delayed"
                message = generate_apology(order["customer"], city, weather_main)
                print(message)

            return order

    except Exception as e:
        print(f"Exception for {city}: {e}")
        return order

# MAIN FUNCTION (Parallel execution)
async def main():
    with open("orders.json", "r") as f:
        orders = json.load(f)

    async with aiohttp.ClientSession() as session:
        tasks = [fetch_weather(session, order) for order in orders]
        updated_orders = await asyncio.gather(*tasks)

    with open("orders.json", "w") as f:
        json.dump(updated_orders, f, indent=2)

    print("✅ Processing complete!")

# Run
asyncio.run(main())
