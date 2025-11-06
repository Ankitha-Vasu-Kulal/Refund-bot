import os
import uuid
import boto3
import streamlit as st
from botocore.exceptions import NoCredentialsError
from dotenv import load_dotenv

from config.settings import AWS_ACCESS_KEY_ID, AWS_REGION, AWS_SECRET_ACCESS_KEY, S3_BUCKET

# --- Initialize S3 client using environment variables ---
s3 = boto3.client(
    "s3",
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
    region_name=AWS_REGION,
)

def upload_to_s3(file):
    """Uploads an image to S3 and returns a pre-signed URL."""
    try:
        # Create a unique name
        file_key = f"uploads/{uuid.uuid4()}_{file.name}"

        # Upload to S3
        s3.upload_fileobj(
            file,
            S3_BUCKET,
            file_key,
            ExtraArgs={"ContentType": file.type}
        )

        # Generate pre-signed URL (valid for 1 hour)
        url = s3.generate_presigned_url(
            "get_object",
            Params={"Bucket": S3_BUCKET, "Key": file_key},
            ExpiresIn=3600  # seconds
        )
        return url

    except NoCredentialsError:
        st.error("AWS credentials not found. Please check your .env file.")
        return None
    except Exception as e:
        st.error(f"Error uploading to S3: {e}")
        return None
