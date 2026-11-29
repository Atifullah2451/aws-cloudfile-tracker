# AWS CloudFile Tracker

A serverless file-metadata tracking workflow built with Amazon S3, AWS Lambda (Python), Amazon DynamoDB, IAM, and Amazon CloudWatch.

## Architecture

![AWS CloudFile Tracker architecture](architecture.png)

**Workflow:** A user uploads an object to S3. An S3 event notification invokes the Lambda function. Lambda checks the filename extension, extracts object metadata from the event, and writes accepted file metadata to the `CloudFileRecords` DynamoDB table. Execution details are available in CloudWatch Logs.

## AWS services

- **Amazon S3** — private object storage and event source
- **AWS Lambda** — Python event handler
- **Amazon DynamoDB** — stores file metadata
- **AWS IAM** — grants the Lambda execution role only the required service permissions
- **Amazon CloudWatch** — logs and monitoring

## Supported extensions

`.pdf`, `.txt`, `.jpg`, `.png`

> Validation is extension-based only. It does not inspect the actual file contents or prove that a file is safe. Unsupported extensions are skipped by the Lambda function; the original object remains in S3.

## DynamoDB schema

Table: `CloudFileRecords`

Partition key: `file_id` (String)

Attributes written:
- `file_id`
- `bucket_name`
- `file_name`
- `file_size`
- `upload_time` (UTC ISO 8601)
- `status`

## Deployment checklist

1. Create a private S3 bucket.
2. Create the `CloudFileRecords` DynamoDB table with partition key `file_id` (String).
3. Create a Lambda function using a Python runtime.
4. Set the Lambda environment/region so the function and DynamoDB table are in the same AWS Region. The code uses the table name `CloudFileRecords`.
5. Attach an execution-role policy that allows `dynamodb:PutItem` on the exact table ARN.
6. Configure an S3 ObjectCreated trigger for the bucket.
7. Paste `lambda_function.py` into the Lambda code editor and deploy.
8. Upload a supported file and verify the new item in DynamoDB and logs in CloudWatch.

## Important security notes

- Keep S3 Block Public Access enabled unless there is a specific, reviewed reason to change it.
- Do not commit AWS access keys, secret keys, credentials, or private environment files.
- The Lambda execution role should have only the permissions it needs.
- Consider enabling DynamoDB point-in-time recovery and deletion protection for important data.
- If you add an S3 trigger, avoid configuring the Lambda to write new objects back into the same triggering prefix/bucket, which can create recursive invocations.

## Repository contents

- `lambda_function.py` — Lambda handler
- `architecture.png` — architecture diagram
- `README.md` — project documentation
- `.gitignore` — common local/secret files to exclude

## Author

Add your name and portfolio links here.
