#!/bin/bash
# deploy_gcp.sh - Deployment script for MiroFish on Google Cloud Run

set -e

echo "🐟 MiroFish Google Cloud Deployment 🐟"
echo "----------------------------------------"

# 1. Check dependencies
if ! command -v terraform &> /dev/null; then
    echo "Error: terraform is not installed."
    exit 1
fi

if ! command -v gcloud &> /dev/null; then
    echo "Error: gcloud CLI is not installed."
    exit 1
fi

# 2. Get active project from gcloud
PROJECT_ID=$(gcloud config get-value project)
if [ -z "$PROJECT_ID" ]; then
    echo "Error: No GCP project configured. Run 'gcloud config set project YOUR_PROJECT_ID'"
    exit 1
fi

echo "Deploying to project: $PROJECT_ID"
REGION="us-central1"

# 3. Setup Terraform
cd terraform
terraform init

echo "Applying Terraform to create basic infrastructure (Artifact Registry)..."
# We need to create the Artifact Registry first before we can build and push images
# The -target flags ensure we don't try to deploy Cloud Run yet (will fail without images)
terraform apply -target=google_project_service.cloudbuild \
               -target=google_project_service.cloudrun \
               -target=google_project_service.artifactregistry \
               -target=google_artifact_registry_repository.mirofish_repo \
               -auto-approve -var="project_id=$PROJECT_ID" -var="region=$REGION" -var="llm_api_key=dummy" -var="neo4j_uri=dummy" -var="neo4j_password=dummy"
cd ..

# 4. Build and push backend image
echo "Building Backend Image..."
gcloud builds submit --tag ${REGION}-docker.pkg.dev/${PROJECT_ID}/mirofish-repo/backend:latest ./backend

# 5. Apply Terraform to deploy the Backend Cloud Run service
echo "Deploying Backend Cloud Run Service..."
# You should ideally pass actual values for variables here or use a terraform.tfvars file
cd terraform
terraform apply -target=google_cloud_run_v2_service.backend \
               -target=google_cloud_run_v2_service_iam_member.backend_public \
               -auto-approve -var="project_id=$PROJECT_ID" -var="region=$REGION"
               # Provide your actual variables via a tfvars file when running in production:
               # terraform apply -var-file="production.tfvars"

BACKEND_URL=$(terraform output -raw backend_url)
cd ..

echo "Backend deployed at: $BACKEND_URL"

# 6. Build and push frontend image with dynamically injected BACKEND_URL
echo "Building Frontend Image..."
gcloud builds submit --tag ${REGION}-docker.pkg.dev/${PROJECT_ID}/mirofish-repo/frontend:latest \
                     --build-arg VITE_API_BASE_URL=$BACKEND_URL \
                     ./frontend

# 7. Apply Terraform to deploy the Frontend Cloud Run service
echo "Deploying Frontend Cloud Run Service..."
cd terraform
terraform apply -auto-approve -var="project_id=$PROJECT_ID" -var="region=$REGION"
FRONTEND_URL=$(terraform output -raw frontend_url)
cd ..

echo "----------------------------------------"
echo "✅ Deployment Complete!"
echo "Backend API: $BACKEND_URL"
echo "Frontend UI: $FRONTEND_URL"
