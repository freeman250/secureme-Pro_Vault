'''
    You must replace <F1> with the table name Cars
    You must replace <F2> with the plate number: WD24RT4
    You must replace <F3> with: Suzuki
    You must replace <F4> with 5541
    You must replace <F5> with a tag: japan
    You must replace <F6> with a tag: diesel
'''

import boto3
from botocore.exceptions import ClientError

def conditional_put():
    
    DDB = boto3.client('dynamodb', region_name='us-east-1')
    
    try:
        response = DDB.put_item(
            TableName='<F1>',
            Item={
                'plate_number': {
                    'S': '<F2>'
                },
                'brand': {
                    'S': '<F3>'
                },
                'length':{
                    'N': '<F4>' #number passed in as a string (ie in quotes)
                },
                'tags':{
                    'L': [{
                            'S': '<F5>'
                        },{
                            'S': '<F6>'
                        }]
                }
            },
            ConditionExpression='attribute_not_exists(product_name)'
        )
    except ClientError as e:
        if e.response['Error']['Code'] != 'ConditionalCheckFailedException':
            raise

if __name__ == '__main__':
    conditional_put()
    print('Done')