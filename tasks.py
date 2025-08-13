from celery_app import celery_app
import os
import boto3
from inference import Converter
import torch

S3_ENDPOINT = os.getenv("S3_ENDPOINT")
S3_BUCKET = os.getenv("S3_BUCKET")
S3_ACCESS_KEY = os.getenv("S3_ACCESS_KEY")
S3_SECRET_KEY = os.getenv("S3_SECRET_KEY")

s3_client = boto3.client(
    "s3",
    endpoint_url=S3_ENDPOINT,
    aws_access_key_id=S3_ACCESS_KEY,
    aws_secret_access_key=S3_SECRET_KEY,
)

@celery_app.task(bind=True)
def process_video_task(self, input_path: str, session_id: str):
    try:
        rgba_path = f"temp/{session_id}_fg.webm"

        device = 'cuda' if torch.cuda.is_available() else 'cpu'
        
        converter = Converter(
            variant='mobilenetv3',
            checkpoint='weights/rvm_mobilenetv3.pth',
            device=device
        )

        def progress_update(percentage):
            self.update_state(state='PROGRESS', meta={'progress': percentage})

        frame_rate = converter.convert(
            input_source=input_path,
            output_composition=rgba_path,
            output_type='video',
            progress_callback=progress_update
        )

        s3_key = f"videos/{session_id}_fg.webm"
        s3_client.upload_file(
            rgba_path,
            S3_BUCKET,
            s3_key,
            ExtraArgs={"ContentType": "video/webm"}
        )

        video_url = s3_client.generate_presigned_url(
            "get_object",
            Params={"Bucket": S3_BUCKET, "Key": s3_key},
            ExpiresIn=3600  # 1 hour
        )

        # Clean up local files
        if os.path.exists(input_path):
            os.remove(input_path)
        if os.path.exists(rgba_path):
            os.remove(rgba_path)

        return {
            "rgbaUrl": video_url,
            "frameRate": frame_rate
        }
    except Exception as e:
        raise self.retry(exc=e, countdown=30, max_retries=3)