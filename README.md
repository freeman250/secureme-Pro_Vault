SecureMe Pro – Secure Document Vault & Task Manager

SecureMe Pro is a cloud-native, containerized web application that allows users to securely store sensitive documents and manage personal security tasks.
The application is built with Flask, containerized using Docker, stored in Amazon ECR, and deployed to Amazon ECS (Fargate) behind an Application Load Balancer (ALB).

=====================================================================

LIVE APPLICATION (via ALB)

Public URL (HTTP):
http://securemepro-lb-489303075.us-east-1.elb.amazonaws.com

The application is publicly accessible through an internet-facing ALB and restarts automatically via ECS if a container stops.

=====================================================================

APPLICATION PURPOSE

SecureMe Pro solves a real user problem:
Securely managing sensitive documents and security-related checklists in the cloud.

Features:
- Upload sensitive documents to Amazon S3
- Download or delete stored documents
- Manage personal security tasks stored in Amazon DynamoDB
- View security best-practice tips
- Web UI with persistent navigation across pages

=====================================================================

APPLICATION PAGES & ROUTES

The application contains multiple pages, all accessible from a shared navigation menu:

/              Dashboard (document upload & stored files)
/upload        Upload documents to S3
/checklist    Task Vault (DynamoDB-backed)
/tips         Security best-practice tips

Navigation links are visible on every page and work consistently.

=====================================================================

REPOSITORY STRUCTURE

.
├── application/
│   ├── app.py
│   ├── requirements.txt
│   ├── templates/
│   └── static/
├── infrastructure/
│   ├── Dockerfile
│   ├── build.sh
│   └── .dockerignore
├── Database/
│   └── DynamoDB helper scripts
├── screenshots/
│   └── alb-homepage.png
├── .gitignore
└── README.md

All source code, Docker configuration, scripts, templates, and documentation are included in this repository.

=====================================================================

DOCKER & CONTAINERIZATION

The application is containerized using Docker.

Docker details:
- Base image: python:3.12-slim
- Web server: gunicorn
- Exposed port: 5000

Build locally:

cd infrastructure
./build.sh

The build.sh script:
1. Builds the Docker image
2. Authenticates with Amazon ECR
3. Tags the image (v4 and latest)
4. Pushes the image to ECR

The Docker build completes cleanly end-to-end.

=====================================================================

AMAZON ECR (IMAGE REGISTRY)

The Docker image is stored in Amazon Elastic Container Registry (ECR).

Repository URI:
809733357806.dkr.ecr.us-east-1.amazonaws.com/secureme-pro

Image tags:
- latest
- v4

Example pull:
docker pull 809733357806.dkr.ecr.us-east-1.amazonaws.com/secureme-pro:latest

=====================================================================

ECS DEPLOYMENT (FARGATE + ALB)

The application is deployed using Amazon ECS.

ECS Configuration:
- Cluster: secureme-pro-cluster
- Service: smpro-flask-app-svc
- Launch type: Fargate
- Scheduling strategy: Replica
- Load balancer: Application Load Balancer (internet-facing)

ECS automatically:
- Restarts failed containers
- Keeps the service running
- Routes traffic via ALB

=====================================================================

APPLICATION LOAD BALANCER

The ECS service is exposed through an Application Load Balancer.

- Scheme: Internet-facing
- Protocol: HTTP
- Health checks: Enabled and healthy

ALB DNS:
securemepro-lb-489303075.us-east-1.elb.amazonaws.com

=====================================================================

PROOF OF DEPLOYMENT (SCREENSHOTS)

Application accessed via ALB over HTTP:

Screenshot file:
screenshots/alb-homepage.png

The screenshot shows:
- Application loaded via ALB URL
- Active UI
- Successful connection to S3
- Stored documents visible

=====================================================================

RUNNING THE PROJECT IN AWS CLOUD9

The project can be reproduced in AWS Cloud9 without special fixes.

git clone https://github.com/merito-cacba/cacba2025-final-project-freeman250.git
cd cacba2025-final-project-freeman250
source venv/bin/activate
cd infrastructure
./build.sh

After deployment, access the application via the ALB URL.

=====================================================================

STABILITY & HEALTH

- Application is reachable via URL
- Health checks pass
- Containers restart automatically without breaking the app
- File uploads, downloads, and task management continue to function correctly

=====================================================================

DEVELOPMENT PROCESS & COMMITS

The project was developed incrementally with many small, focused commits:
- Flask app development
- S3 integration
- DynamoDB integration
- Dockerization
- ECR image publishing
- ECS + ALB deployment
- Documentation improvements

Each commit introduces a single logical change, ensuring traceability and clarity.

=====================================================================

SUMMARY

SecureMe Pro is a fully containerized, cloud-deployed application demonstrating:
- Docker image creation
- ECR image storage
- ECS Fargate deployment
- ALB exposure
- S3 & DynamoDB integration
- Clear documentation and reproducibility

