import boto3
from PIL import Image, ImageDraw, ImageFont
import io
import os

# Initialize S3 client
s3 = boto3.client('s3')

def lambda_handler(event, context):
    # Get bucket and object details from event
    bucket = event['Records'][0]['s3']['bucket']['name']
    key = event['Records'][0]['s3']['object']['key']

    # Temporary file path inside Lambda
    tmp_file = f"/tmp/{os.path.basename(key)}"

    try:
        # Download the image from S3 input bucket
        s3.download_file(bucket, key, tmp_file)

        # Open and process the image
        img = Image.open(tmp_file)

        # Resize the image
        img = img.resize((500, 500))

        # Add a watermark
        draw = ImageDraw.Draw(img)
        font = ImageFont.load_default()
        draw.text((10, 10), "AWS Demo", font=font, fill=(255, 255, 255))

        # Save processed image to buffer
        buffer = io.BytesIO()
        img.save(buffer, "JPEG")
        buffer.seek(0)

        # Upload the processed image to output bucket
        output_bucket = "image-processed-output-bucket"
        output_key = f"processed-{os.path.basename(key)}"
        s3.put_object(Bucket=output_bucket, Key=output_key, Body=buffer)

        print(f"✅ Successfully processed {key} and uploaded as {output_key}")
        return {
            "statusCode": 200,
            "body": f"Processed {key} and saved as {output_key}"
        }

    except Exception as e:
        print(f"❌ Error processing {key}: {str(e)}")
        return {
            "statusCode": 500,
            "body": f"Error processing {key}: {str(e)}"
        }
