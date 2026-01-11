from flask import Flask, render_template, request, redirect, url_for
import os
import boto3
from dotenv import load_dotenv

load_dotenv() # Load your .env file

app = Flask(__name__)

# Initialize DynamoDB resource
dynamodb = boto3.resource('dynamodb', region_name=os.getenv('AWS_REGION', 'us-east-1'))
table = dynamodb.Table(os.getenv('DYNAMODB_TABLE_NAME', 'SecureMeTasks'))

@app.route("/")
def home():
    bucket = os.environ.get("S3_BUCKET", "")
    key = os.environ.get("S3_BANNER_KEY", "banner.png")
    region = os.environ.get("AWS_REGION", "us-east-1")
    banner_url = f"https://{bucket}.s3.{region}.amazonaws.com/{key}" if bucket else ""
    return render_template("index.html", banner_url=banner_url)

@app.route("/checklist")
def checklist():
    # Fetch real data from DynamoDB
    response = table.scan()
    items = response.get('Items', [])
    return render_template("checklist.html", checklist=items)

# NEW: Route to add a security task to the DB
@app.route("/add_task", methods=["POST"])
def add_task():
    task_content = request.form.get("task")
    if task_content:
        import uuid
        table.put_item(Item={'id': str(uuid.uuid4()), 'content': task_content})
    return redirect(url_for('checklist'))

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port, debug=True)