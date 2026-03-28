output "frontend_url" {
  description = "The URL of the MiroFish Frontend"
  value       = google_cloud_run_v2_service.frontend.uri
}

output "backend_url" {
  description = "The URL of the MiroFish Backend"
  value       = google_cloud_run_v2_service.backend.uri
}

output "artifact_registry_repository" {
  description = "The Artifact Registry repository name"
  value       = google_artifact_registry_repository.mirofish_repo.name
}
