variable "project_id" {
  description = "The GCP project ID"
  type        = string
}

variable "region" {
  description = "The GCP region to deploy to"
  type        = string
  default     = "us-central1"
}

variable "llm_api_key" {
  description = "The LLM API Key (e.g., OpenAI, Qwen)"
  type        = string
  sensitive   = true
}

variable "llm_base_url" {
  description = "The Base URL for the LLM API"
  type        = string
  default     = "https://dashscope.aliyuncs.com/compatible-mode/v1"
}

variable "llm_model_name" {
  description = "The LLM Model Name"
  type        = string
  default     = "qwen-plus"
}

variable "neo4j_uri" {
  description = "The Neo4j URI (e.g., AuraDB bolt:// or neo4j+s://)"
  type        = string
}

variable "neo4j_user" {
  description = "The Neo4j Username"
  type        = string
  default     = "neo4j"
}

variable "neo4j_password" {
  description = "The Neo4j Password"
  type        = string
  sensitive   = true
}
