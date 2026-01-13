from flask import Flask, render_template, request, redirect, url_for, send_file
import os
import io
import uuid

import boto3
from botocore.exceptions import ClientError
from dotenv import load_dotenv

# Load .env if present (works in Docker if you pass --env-file .env or copy .env into image)
load_dotenv()

app = Flask(__name__)

# -----------------------------
# Configuration (Docker-friendly)
# -----------------------------
AWS_REGION = os.getenv("AWS_REGION", "eu-central-1")
AWS_DEFAULT_REGION = os.getenv("AWS_DEFAULT_REGION", AWS_REGION)

# S3 bucket is in us-east-1 (per your tests); keep it configurable
S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME", "amzn-logo-cloud9")
S3_REGION = os.getenv("S3_REGION", "us-east-1")
S3_PREFIX = os.getenv("S3_PREFIX", "testuploads/")  # policy allows writes under this prefix

# DynamoDB
DYNAMODB_TABLE_NAME = os.getenv("DYNAMODB_TABLE_NAME", "SecureMeTasks")
DYNAMODB_REGION = os.getenv("DYNAMODB_REGION", AWS_REGION)

# Shared AWS clients/resources
s3 = boto3.client("s3", region_name=S3_REGION)
dynamodb = boto3.resource("dynamodb", region_name=DYNAMODB_REGION)
table = dynamodb.Table(DYNAMODB_TABLE_NAME)

# -----------------------------
# Helpers
# -----------------------------
def _normalize_prefix(prefix: str) -> str:
    if not prefix:
        return ""
    return prefix if prefix.endswith("/") else prefix + "/"

S3_PREFIX = _normalize_prefix(S3_PREFIX)

def is_s3_writable() -> bool:
    """
    Checks whether the current credentials can Put/Delete under the configured prefix.
    Useful to show/hide upload/delete UI in templates.
    """
    test_key = f"{S3_PREFIX}__permcheck__.txt" if S3_PREFIX else "__permcheck__.txt"
    try:
        s3.put_object(Bucket=S3_BUCKET_NAME, Key=test_key, Body=b"permcheck")
        s3.delete_object(Bucket=S3_BUCKET_NAME, Key=test_key)
        return True
    except Exception:
        return False

def s3_object_url(key: str) -> str:
    """
    Region-correct S3 object URL.
    Note: This assumes public-read objects or bucket policy allowing GetObject.
    """
    return f"https://{S3_BUCKET_NAME}.s3.{S3_REGION}.amazonaws.com/{key}"

# -----------------------------
# Routes
# -----------------------------
@app.route("/")
def home():
    # Banner URL (public read)
    banner_key = "banner.png"
    banner_url = s3_object_url(banner_key)

    # List stored docs under prefix
    files = []
    connected_to_s3 = True
    writable = is_s3_writable()

    try:
        resp = s3.list_objects_v2(Bucket=S3_BUCKET_NAME, Prefix=S3_PREFIX)
        for obj in resp.get("Contents", []):
            key = obj["Key"]
            # skip folder markers and banner if it happens to exist under prefix
            if key.endswith("/") or key == banner_key:
                continue
            files.append(key)  # keep full key for download/delete routes
    except Exception as e:
        connected_to_s3 = False
        print(f"Error fetching S3 list: {e}")

    return render_template(
        "index.html",
        banner_url=banner_url,
        files=files,
        connected_to_s3=connected_to_s3,
        s3_writable=writable,
        s3_prefix=S3_PREFIX,
    )


# -----------------------------
# DynamoDB: Checklist
# -----------------------------
@app.route("/checklist")
def checklist():
    response = table.scan()
    items = response.get("Items", [])
    return render_template("checklist.html", checklist=items)


@app.route("/add_task", methods=["POST"])
def add_task():
    task_content = request.form.get("task")
    if task_content:
        table.put_item(Item={"id": str(uuid.uuid4()), "content": task_content})
    return redirect(url_for("checklist"))


@app.route("/delete/<task_id>", methods=["POST"])
def delete_task(task_id):
    table.delete_item(Key={"id": task_id})
    return redirect(url_for("checklist"))


# -----------------------------
# Tips
# -----------------------------
tips_list = [
    "Use strong, unique passwords for each account",
    "Enable two-factor authentication (2FA)",
    "Do not click on suspicious links or emails",
    "Keep your software and operating system updated",
    "Avoid using public Wi-Fi for sensitive activities",
]


@app.route("/tips")
def tips():
    return render_template("tips.html", tips=tips_list)


# -----------------------------
# S3: Upload / Download / Delete
# -----------------------------
@app.route("/upload", methods=["POST"])
def upload_file():
    if "file" not in request.files:
        return "No file part", 400

    file = request.files["file"]
    if file.filename == "":
        return "No selected file", 400

    # IMPORTANT: upload under prefix to match your bucket policy
    key = f"{S3_PREFIX}{file.filename}" if S3_PREFIX else file.filename

    try:
        s3.upload_fileobj(file, S3_BUCKET_NAME, key)
        print(f"Successfully uploaded {key} to {S3_BUCKET_NAME}")
        return redirect(url_for("home"))
    except ClientError as e:
        code = e.response.get("Error", {}).get("Code", "")
        if code in ("AccessDenied", "AllAccessDisabled"):
            return (
                "Upload is blocked: your AWS role does not have permission to write to this S3 bucket/prefix. "
                "Ensure bucket policy allows s3:PutObject on arn:aws:s3:::BUCKET/testuploads/*.",
                403,
            )
        return f"Upload failed: {str(e)}", 500
    except Exception as e:
        return f"Upload failed: {str(e)}", 500


@app.route("/download/<path:filename>")
def download_file(filename):
    file_stream = io.BytesIO()
    try:
        s3.download_fileobj(S3_BUCKET_NAME, filename, file_stream)
        file_stream.seek(0)
        return send_file(
            file_stream,
            as_attachment=True,
            download_name=os.path.basename(filename),
        )
    except ClientError as e:
        code = e.response.get("Error", {}).get("Code", "")
        if code in ("NoSuchKey", "404"):
            return "File not found", 404
        return f"Download failed: {str(e)}", 500
    except Exception as e:
        return f"Download failed: {str(e)}", 500


@app.route("/delete_file/<path:filename>", methods=["POST"])
def delete_s3_file(filename):
    try:
        s3.delete_object(Bucket=S3_BUCKET_NAME, Key=filename)
        return redirect(url_for("home"))
    except ClientError as e:
        code = e.response.get("Error", {}).get("Code", "")
        if code in ("AccessDenied", "AllAccessDisabled"):
            return (
                "Delete is blocked: your AWS role does not have permission to delete from this S3 bucket/prefix. "
                "Ensure bucket policy allows s3:DeleteObject on arn:aws:s3:::BUCKET/testuploads/*.",
                403,
            )
        return f"Deletion failed: {str(e)}", 500
    except Exception as e:
        return f"Deletion failed: {str(e)}", 500


# -----------------------------
# Main
# -----------------------------
if __name__ == "__main__":
    # Docker-friendly: listen on all interfaces, fixed port 5000
    app.run(host="0.0.0.0", port=5000, debug=True)
