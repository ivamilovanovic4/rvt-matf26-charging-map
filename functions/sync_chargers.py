import json
import os
import urllib.parse
import urllib.request
from decimal import Decimal

from functions.db import table
from functions.towns import town_from_address

OCM_URL = "https://api.openchargemap.io/v3/poi"


def fetch_chargers():
    """Downloads every charger in Serbia from Open Charge Map, as a list of dicts."""

    params = {
        "key": os.environ["OCM_API_KEY"],
        "countrycode": "RS",
        "maxresults": 300,
        "compact": "true",
        "verbose": "false",
    }

    url = f"{OCM_URL}?{urllib.parse.urlencode(params)}"

    request = urllib.request.Request(url, headers={"User-Agent": "ev-chargers-matf/1.0"})

    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)



def to_item(charger):
    """One OCM charger (see docs/ocm-primer.json) -> one item for our DynamoDB table."""

    address = charger.get("AddressInfo") or {}

    town_normalized = town_from_address(address)

    charger_id = charger.get("ID")
    if charger_id is None:
        raise ValueError("Charger is missing its ID")

    item = {
        "chargerId": str(charger_id),
        "townRaw": address.get("Town") or "",
        "title": address.get("Title") or "",
        "addressLine1": address.get("AddressLine1") or "",
        "postcode": address.get("Postcode") or "",
        "numberOfPoints": charger.get("NumberOfPoints"),
        "isRecentlyVerified": charger.get("IsRecentlyVerified", False),
    }

    if town_normalized:
        item["townNormalized"] = town_normalized

    latitude = address.get("Latitude")
    longitude = address.get("Longitude")

    if latitude is not None:
        item["latitude"] = Decimal(str(latitude))

    if longitude is not None:
        item["longitude"] = Decimal(str(longitude))

    return {key: value for key, value in item.items() if value is not None}


def handler(event, context):
    
    chargers = fetch_chargers()

    with table.batch_writer() as batch:
        for charger in chargers:
            batch.put_item(Item=to_item(charger))
    
    print(f"Successfully wrote {len(chargers)} chargers to DynamoDB")

    return { "written": len(chargers) }
    
