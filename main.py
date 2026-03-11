import argparse
from datetime import datetime, timedelta
import aiohttp
import asyncio
from pprint import pprint
import platform


parser = argparse.ArgumentParser(
    prog='PrivatBank Exchange Rate',
    description='Outputs exchange rates from PrivatBank API',
    epilog='Thanks for using my app.'
)

parser.add_argument('days', type=int)
args = parser.parse_args()


def parse_input(days):
    if days > 10 or days < 1:
        parser.error("Please, write a number from 1-10")
    return days


def get_dates(days):
    today = datetime.now()
    dates = []
    for i in range(days):
        date = today - timedelta(days=i)
        fdate = date.strftime("%d.%m.%Y")
        dates.append(fdate)
    return dates


async def get_exchange(date):
    try:
        async with aiohttp.ClientSession() as session:
            url = f"https://api.privatbank.ua/p24api/exchange_rates?date={date}"
            async with session.get(url) as response:
                data = await response.json()
                result = {date:{}}
                rates = data["exchangeRate"]
                for i in rates:
                    currency = i['currency']
                    if currency in ("USD", "EUR"):
                        result[date][currency] = {
                            "sale" : i.get("saleRate"),
                            "purchase" : i.get("purchaseRate"),
                        }
                return result
    except (aiohttp.ClientError, asyncio.TimeoutError):
        return {date:{}}
    

async def main():
    """
    PrivatBank Exchange Rate CLI

    Usage:
    python main.py <days>

    days: number of days (1-10)
    """
    days = parse_input(args.days)
    dates = get_dates(days)

    tasks = [get_exchange(date) for date in dates]
    results = await asyncio.gather(*tasks)

    print(f"\nExchange rates for the last {days} days:\n")
    pprint(results)


if platform.system() == "Windows":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
asyncio.run(main())