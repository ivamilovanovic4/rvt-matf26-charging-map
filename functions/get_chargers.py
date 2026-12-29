from boto3.dynamodb.conditions import Key

from functions.db import table
from functions.responses import json_response
from functions.towns import normalize_town


def handler(event, context):
    
    print("Query params:", event.get("queryStringParameters"))

    # if queryStringParameters == None then there are no parameters at all
    params = event.get("queryStringParameters") or {}
    
    town = normalize_town(params.get("town"))

    if not town:
        return json_response(400, {"error": "Add ?town=<town name> to the address, for example ?town=Beograd"})

    #query on the GSI:
    result = table.query(IndexName="TownIndex", KeyConditionExpression=Key("townNormalized").eq(town))
    print(f"Town {town!r} Count: {result['Count']} ScannedCount: {result['ScannedCount']}")
    return json_response(200, {"town": town, "count": result["Count"], "chargers": result["Items"]})
