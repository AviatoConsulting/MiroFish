provider "google" {
  project = var.project_id
  region  = var.region
}

# Enable required Google Cloud APIs
resource "google_project_service" "cloudbuild" {
  service = "cloudbuild.googleapis.com"
  disable_on_destroy = false
}

resource "google_project_service" "cloudrun" {
  service = "run.googleapis.com"
  disable_on_destroy = false
}

resource "google_project_service" "artifactregistry" {
  service = "artifactregistry.googleapis.com"
  disable_on_destroy = false
}

# Create an Artifact Registry Repository for Docker images
resource "google_artifact_registry_repository" "mirofish_repo" {
  location      = var.region
  repository_id = "mirofish-repo"
  description   = "Docker repository for MiroFish components"
  format        = "DOCKER"
  depends_on    = [google_project_service.artifactregistry]
}

# Note: In a true CI/CD pipeline, Cloud Build would build and push the images here
# For this example, we assume the images are pushed during the deployment process 
# using gcloud builds submit
# Image name patterns:
# ${var.region}-docker.pkg.dev/${var.project_id}/mirofish-repo/backend:latest
# ${var.region}-docker.pkg.dev/${var.project_id}/mirofish-repo/frontend:latest

# Backend Cloud Run Service
resource "google_cloud_run_v2_service" "backend" {
  name     = "mirofish-backend"
  location = var.region
  ingress  = "INGRESS_TRAFFIC_ALL"

  template {
    scaling {
      min_instance_count = 0
      max_instance_count = 5
    }

    containers {
      image = "${var.region}-docker.pkg.dev/${var.project_id}/mirofish-repo/backend:latest"
      
      env {
        name  = "LLM_API_KEY"
        value = var.llm_api_key
      }
      env {
        name  = "LLM_BASE_URL"
        value = var.llm_base_url
      }
      env {
        name  = "LLM_MODEL_NAME"
        value = var.llm_model_name
      }
      env {
        name  = "NEO4J_URI"
        value = var.neo4j_uri
      }
      env {
        name  = "NEO4J_USER"
        value = var.neo4j_user
      }
      env {
        name  = "NEO4J_PASSWORD"
        value = var.neo4j_password
      }
      env {
        name  = "FLASK_PORT"
        value = "8080"
      }
      
      ports {
        container_port = 8080
      }
      
      resources {
        limits = {
          cpu    = "2"
          memory = "2Gi"
        }
      }
    }
  }

  depends_on = [
    google_project_service.cloudrun,
    google_artifact_registry_repository.mirofish_repo
  ]
}

# Allow unauthenticated invocation for the backend (public API)
resource "google_cloud_run_v2_service_iam_member" "backend_public" {
  project  = google_cloud_run_v2_service.backend.project
  location = google_cloud_run_v2_service.backend.location
  name     = google_cloud_run_v2_service.backend.name
  role     = "roles/run.invoker"
  member   = "allUsers"
}

# Frontend Cloud Run Service
resource "google_cloud_run_v2_service" "frontend" {
  name     = "mirofish-frontend"
  location = var.region
  ingress  = "INGRESS_TRAFFIC_ALL"

  template {
    scaling {
      min_instance_count = 0
      max_instance_count = 5
    }

    containers {
      image = "${var.region}-docker.pkg.dev/${var.project_id}/mirofish-repo/frontend:latest"
      
      env {
        name  = "VITE_API_BASE_URL"
        value = google_cloud_run_v2_service.backend.uri # Dynamically inject the backend URL
      }
      
      ports {
        container_port = 80
      }
      
      resources {
        limits = {
          cpu    = "1"
          memory = "512Mi"
        }
      }
    }
  }

  depends_on = [
    google_project_service.cloudrun,
    google_artifact_registry_repository.mirofish_repo,
    google_cloud_run_v2_service.backend
  ]
}

# Allow unauthenticated invocation for the frontend (public UI)
resource "google_cloud_run_v2_service_iam_member" "frontend_public" {
  project  = google_cloud_run_v2_service.frontend.project
  location = google_cloud_run_v2_service.frontend.location
  name     = google_cloud_run_v2_service.frontend.name
  role     = "roles/run.invoker"
  member   = "allUsers"
}
