import json
import boto3
import csv
import uuid

s3 = boto3.client('s3')
dynamodb = boto3.resource('dynamodb')
sns = boto3.client('sns')

table = dynamodb.Table('processed-data')
sns_topic_arn = "arn:aws:sns:ap-south-1:980481156043:etl-alerts"

def lambda_handler(event, context):
    try:
        # Get file details
        bucket = event['Records'][0]['s3']['bucket']['name']
        key = event['Records'][0]['s3']['object']['key']

        # Read file from S3
        response = s3.get_object(Bucket=bucket, Key=key)
        content = response['Body'].read().decode('utf-8').splitlines()
        reader = csv.DictReader(content)

        # Process each row
        for row in reader:
            item = {
                "id": str(uuid.uuid4()),
                "data": json.dumps(row)
            }
            table.put_item(Item=item)

        return {
            "statusCode": 200,
            "body": "Processing completed"
        }

    except Exception as e:
        # Send error to SNS
        sns.publish(
            TopicArn=sns_topic_arn,
            Message=str(e),
            Subject="ETL Pipeline Error"
        )
        raise e
