#!/bin/bash
set -euo pipefail

# ---------------- CONFIG ----------------
APP_NAME="secureme-mini"
IMAGE_TAG="${IMAGE_TAG:-v4}"
AWS_REGION="${AWS_REGION:-us-east-1}"
ECR_REPO="${ECR_REPO:-secureme-pro}"
# ---------------------------------------

# Resolve paths regardless of where the script is executed from
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

DOCKERFILE_PATH="${SCRIPT_DIR}/Dockerfile"
BUILD_CONTEXT="${REPO_ROOT}"

echo "📍 Script dir:   ${SCRIPT_DIR}"
echo "📍 Repo root:    ${REPO_ROOT}"
echo "📄 Dockerfile:   ${DOCKERFILE_PATH}"
echo "📦 Build ctx:    ${BUILD_CONTEXT}"

echo "🔐 Getting AWS account ID..."
ACCOUNT_ID="$(aws sts get-caller-identity --query Account --output text)"
ECR_URI="${ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com"

LOCAL_IMAGE="${APP_NAME}:${IMAGE_TAG}"
REMOTE_IMAGE_VERSION="${ECR_URI}/${ECR_REPO}:${IMAGE_TAG}"
REMOTE_IMAGE_LATEST="${ECR_URI}/${ECR_REPO}:latest"

echo "📦 Building Docker image: ${LOCAL_IMAGE}"
docker build -f "${DOCKERFILE_PATH}" -t "${LOCAL_IMAGE}" "${BUILD_CONTEXT}"
echo "✅ Build completed"

echo "📂 Ensuring ECR repository exists..."
aws ecr describe-repositories --region "${AWS_REGION}" --repository-names "${ECR_REPO}" >/dev/null 2>&1 \
  || aws ecr create-repository --region "${AWS_REGION}" --repository-name "${ECR_REPO}" >/dev/null

echo "🔑 Logging Docker into ECR..."
aws ecr get-login-password --region "${AWS_REGION}" \
  | docker login --username AWS --password-stdin "${ECR_URI}"

echo "🏷 Tagging images..."
docker tag "${LOCAL_IMAGE}" "${REMOTE_IMAGE_VERSION}"
docker tag "${LOCAL_IMAGE}" "${REMOTE_IMAGE_LATEST}"

echo "🚀 Pushing images to ECR..."
docker push "${REMOTE_IMAGE_VERSION}"
docker push "${REMOTE_IMAGE_LATEST}"

echo "🎉 Done!"
echo "Pushed:"
echo " - ${REMOTE_IMAGE_VERSION}"
echo " - ${REMOTE_IMAGE_LATEST}"
