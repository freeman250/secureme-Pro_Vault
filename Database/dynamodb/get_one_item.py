"""
Replace:
- <F1> with: Cars
- <F2> with: DW12345
"""
import boto3, json
from boto3.dynamodb.conditions import Key


def get_one_item(plate):

    DDB = boto3.client('dynamodb', region_name='us-east-1')

    table = '<F1>'
    key = { 'plate_number' : { 'S': plate } }
    
    response = DDB.get_item(TableName=table, Key=key)

    data = response['Item']
    
    print (data)
 
if __name__ == '__main__':
    plate = "<F2>"
    get_one_item(plate)