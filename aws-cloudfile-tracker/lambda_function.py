import json
import urllib.parse
import boto3
import logging
from datetime import datetime, timezone

# DynamoDB table must exist in the same AWS Region as this Lambda.
dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table("CloudFileRecords")

logger = logging.getLogger()
logger.setLevel(logging.INFO)

ALLOWED_EXTENSIONS = (".pdf", ".txt", ".jpg", ".png")


def lambda_handler(event, context):
    try:
        logger.info("CloudFileTracker started")

        for record in event["Records"]:
            bucket_name = record["s3"]["bucket"]["name"]
            file_name = urllib.parse.unquote_plus(
                record["s3"]["object"]["key"]
            )
            file_size = record["s3"]["object"]["size"]

            # Extension-based validation only; this does not inspect file contents.
            if not file_name.lower().endswith(ALLOWED_EXTENSIONS):
                logger.warning("Unsupported file type skipped: %s", file_name)
                continue

            if file_size < 0:
                raise ValueError("Invalid file size")

            file_id = f"{bucket_name}/{file_name}"

            table.put_item(
                Item={
                    "file_id": file_id,
                    "bucket_name": bucket_name,
                    "file_name": file_name,
                    "file_size": file_size,
                    "upload_time": datetime.now(timezone.utc).isoformat(),
                    "status": "Processed",
                }
            )

            logger.info("Successfully saved metadata for: %s", file_name)

        return {
            "statusCode": 200,
            "body": json.dumps("File processing completed"),
        }

    except Exception:
        logger.exception("File processing failed")
        raise
