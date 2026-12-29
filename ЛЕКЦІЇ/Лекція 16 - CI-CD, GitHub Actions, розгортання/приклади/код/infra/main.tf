# Мережа, том і база крамниці, описані як код. Провайдер docker, щоб дослід не потребував хмари.
terraform {
  required_providers {
    docker = { source = "kreuzwerker/docker", version = "~> 3.6" }
  }
}

variable "memory" {
  type        = number
  default     = 256
  description = "Пам'ять бази, МБ"
}

resource "docker_network" "shop" { name = "tspp16-shop" }

resource "docker_volume" "data" { name = "tspp16-data" }

resource "docker_image" "postgres" {
  name         = "postgres:17-alpine"
  keep_locally = true
}

resource "docker_container" "db" {
  name        = "tspp16-db"
  image       = docker_image.postgres.image_id
  memory      = var.memory
  memory_swap = var.memory * 2
  restart     = "unless-stopped"
  env         = ["POSTGRES_PASSWORD=dev-only-1"]
  networks_advanced { name = docker_network.shop.name }
  volumes {
    volume_name    = docker_volume.data.name
    container_path = "/var/lib/postgresql/data"
  }
}

output "address" { value = "${docker_container.db.name}:5432" }
