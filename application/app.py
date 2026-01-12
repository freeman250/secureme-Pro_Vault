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
    bucket_name = os.environ.get("S3_BUCKET_NAME", "amzn-logo-cloud9")
    s3 = boto3.client('s3')
    
    # Fetch the banner as usual
    region = os.environ.get("AWS_REGION", "us-east-1")
    banner_url = f"https://{bucket_name}.s3.{region}.amazonaws.com/banner.png"

    # NEW: Fetch list of all files in the bucket
    files = []
    try:
        response = s3.list_objects_v2(Bucket=bucket_name)
        if 'Contents' in response:
            for obj in response['Contents']:
                # Skip the banner so it doesn't show in the list
                if obj['Key'] != 'banner.png':
                    files.append(obj['Key'])
    except Exception as e:
        print(f"Error fetching S3 list: {e}")

    return render_template("index.html", banner_url=banner_url, files=files)
    
@app.route('/delete/<task_id>', methods=['POST'])
def delete_task(task_id):
    table.delete_item(Key={'id': task_id}) # Using 'id' from your verified schema
    return redirect(url_for('checklist'))
    
import io
from flask import send_file

# --- Route to Retrieve/Download Files ---
@app.route("/download/<filename>")
def download_file(filename):
    s3 = boto3.client('s3')
    bucket_name = os.environ.get("S3_BUCKET_NAME", "amzn-logo-cloud9")
    
    file_stream = io.BytesIO() # Create a memory buffer
    try:
        # Pull the file into the buffer
        s3.download_fileobj(bucket_name, filename, file_stream)
        file_stream.seek(0) # Reset buffer pointer to start
        
        return send_file(
            file_stream,
            as_attachment=True,
            download_name=filename # Set the name for the user's computer
        )
    except Exception as e:
        return f"Download failed: {str(e)}", 500

# --- Route to Delete Files ---
@app.route("/delete_file/<filename>", methods=["POST"])
def delete_s3_file(filename):
    s3 = boto3.client('s3')
    bucket_name = os.environ.get("S3_BUCKET_NAME", "amzn-logo-cloud9")
    
    try:
        # Delete the specific object
        s3.delete_object(Bucket=bucket_name, Key=filename)
        return redirect(url_for('home')) # Return to dashboard
    except Exception as e:
        return f"Deletion failed: {str(e)}", 500


tips_list = [
    "Use strong, unique passwords for each account",
    "Enable two-factor authentication (2FA)",
    "Do not click on suspicious links or emails",
    "Keep your software and operating system updated",
    "Avoid using public Wi-Fi for sensitive activities"
]

@app.route("/tips")
def tips():
    return render_template("tips.html", tips=tips_list)
    
@app.route("/upload", methods=["POST"])
def upload_file():
    # 1. Get the file from the HTML form
    if 'file' not in request.files:
        return "No file part", 400
    
    file = request.files['file']
    
    if file.filename == '':
        return "No selected file", 400

    if file:
        # 2. Connect to S3 using your environment variable
        s3 = boto3.client('s3')
        bucket_name = os.environ.get("S3_BUCKET_NAME", "amzn-logo-cloud9")
        
        try:
            # 3. Upload the file
            s3.upload_fileobj(file, bucket_name, file.filename)
            print(f"Successfully uploaded {file.filename} to {bucket_name}")
            return redirect(url_for('home')) # Redirect back to dashboard
            
        except Exception as e:
            return f"Upload failed: {str(e)}", 500

@app.route("/checklist")
def checklist():
    # This must match the table you just verified
    table = dynamodb.Table('SecureMeTasks') 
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