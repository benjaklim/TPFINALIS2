import boto3

def create_tables_local():
    dynamodb = boto3.resource("dynamodb", endpoint_url="http://localhost:8000", region_name="us-east-1")

    # Crear tabla CorporateData
    try:
        dynamodb.create_table(
            TableName='CorporateData',
            KeySchema=[{'AttributeName': 'id', 'KeyType': 'HASH'}],
            AttributeDefinitions=[{'AttributeName': 'id', 'AttributeType': 'S'}],
            ProvisionedThroughput={'ReadCapacityUnits': 5, 'WriteCapacityUnits': 5}
        )
        print("CorporateData creada")
    except Exception as e:
        print("CorporateData ya existe o error:", e)

    # Crear tabla CorporateLog
    try:
        dynamodb.create_table(
            TableName='CorporateLog',
            KeySchema=[{'AttributeName': 'id', 'KeyType': 'HASH'}],
            AttributeDefinitions=[{'AttributeName': 'id', 'AttributeType': 'S'}],
            ProvisionedThroughput={'ReadCapacityUnits': 5, 'WriteCapacityUnits': 5}
        )
        print("CorporateLog creada")
    except Exception as e:
        print("CorporateLog ya existe o error:", e)


if __name__ == "__main__":
    create_tables_local()
