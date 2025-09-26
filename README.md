# 📌 Serverless Image Processing with AWS Lambda & S3

## 📖 Project Overview
This project demonstrates a **serverless image processing pipeline** on AWS.  
Users upload an image → image is processed automatically by **AWS Lambda** (resize + watermark) → the new processed image is stored in a separate **S3 bucket**.

The solution is **scalable, cost-efficient, and serverless**, requiring no manual server management.

---

## 🏗️ Solution Architecture

**Workflow**:
1. **User** uploads an image (via API Gateway or directly to S3).
2. **Amazon API Gateway (Optional)** provides a REST interface for uploads.
3. **S3 Input Bucket** stores the original images.
4. **AWS Lambda** is triggered by S3 event notifications when a new image is uploaded.
5. **Lambda Function** resizes and watermarks the image using the **Pillow library**.
6. **S3 Output Bucket** stores the processed images.


📌 **Architecture Diagram:**  
`diagram/solution-architecture.png`

---

## 🚀 AWS Services Used
- **Amazon S3** – Input & Output buckets for storing images.
- **AWS Lambda** – Executes image processing logic (resize, watermark).
- **Amazon API Gateway (Optional)** – Provides REST API endpoint for uploads.
- **Amazon CloudWatch** – Logs monitoring and error tracking.
- **IAM Roles & Policies** – Secure access between Lambda and S3.

---

## ⚙️ Implementation Steps

### 1. Create S3 Buckets
- `image-upload-input-bucket` → for original images.
- `image-processed-output-bucket` → for processed images.

### 2. Create IAM Role
- Lambda execution role with permissions:
  - `s3:GetObject` on input bucket.
  - `s3:PutObject` on output bucket.

### 3. Create Lambda Function
- Runtime: Python 3.12
- Install dependency: Pillow (image processing library).

**src/lambda_function.py**
```python
import boto3
from PIL import Image, ImageDraw, ImageFont
import io, os

s3 = boto3.client('s3')

def lambda_handler(event, context):
    bucket = event['Records'][0]['s3']['bucket']['name']
    key = event['Records'][0]['s3']['object']['key']

    tmp_file = f"/tmp/{os.path.basename(key)}"
    s3.download_file(bucket, key, tmp_file)

    img = Image.open(tmp_file)
    img = img.resize((500, 500))

    draw = ImageDraw.Draw(img)
    font = ImageFont.load_default()
    draw.text((10, 10), "AWS Demo", font=font, fill=(255,255,255))

    buffer = io.BytesIO()
    img.save(buffer, "JPEG")
    buffer.seek(0)

    output_bucket = "image-processed-output-bucket"
    s3.put_object(Bucket=output_bucket, Key=f"processed-{key}", Body=buffer)

    return {"statusCode": 200, "body": f"Processed {key}"}
```

### 4. Configure S3 Trigger
- In **Input Bucket → Properties → Event Notifications**, configure trigger:
  - Event type: `s3:ObjectCreated:*`
  - Destination: Lambda function.

### 5. (Optional) Setup API Gateway
- Create a REST API with a POST `/upload` endpoint.
- Integrate API Gateway with a Lambda "Uploader" function → which uploads to S3 Input bucket.

### 6. Testing
- Upload an image to Input Bucket (or via API).
- Check Output Bucket → processed image should appear.

---

## 📂 Repository Structure

```
serverless-image-processing/
│── README.md
│── diagram/
│    └── solution-architecture.png
│── src/
     └── lambda_function.py
```

---

## ✅ Learning Outcomes
- Built an event-driven **serverless pipeline** using AWS services.
- Learned how to use **S3 Event Triggers** with Lambda.
- Processed images at scale without managing servers.
- Integrated **API Gateway** for user-friendly uploads.

---

## 🔮 Future Enhancements
- Add **authentication/authorization** via Amazon Cognito.
- Support multiple image formats (PNG, JPG, GIF).
- Store metadata in **DynamoDB** (upload timestamp, user ID, image size).
- Build a simple front-end (React/Angular) to interact with API Gateway.
