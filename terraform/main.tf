# ==============================================================================
# LKS CLOUD COMPUTING 2027 — MODULE 13: GITHUB ACTIONS CI/CD & TERRAFORM
# LEMBAR KERJA PRAKTIK PESERTA (STUDENT HANDS-ON WORKSPACE)
# ==============================================================================

terraform {
  required_version = ">= 1.5.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
  default_tags {
    tags = {
      Project   = "CloudCart-GitHub-CICD-2027"
      ManagedBy = "Terraform"
    }
  }
}

data "aws_caller_identity" "current" {}

# BAGIAN 1: NETWORKING (VPC, IGW, 2 Public Subnets, Public Route Table)
# TODO: Tulis resource aws_vpc.main, aws_internet_gateway.igw, aws_subnet.public_1, aws_subnet.public_2, aws_route_table.public, dan aws_route_table_association


# BAGIAN 2: SECURITY GROUPS (ALB SG Port 80, ECS SG Port 8080 dari ALB SG)
# TODO: Tulis resource aws_security_group.alb dan aws_security_group.ecs


# BAGIAN 3: APPLICATION LOAD BALANCER & TARGET GROUP (/health)
# TODO: Tulis resource aws_lb.main, aws_lb_target_group.web, dan aws_lb_listener.http


# BAGIAN 4: AMAZON ECR REPOSITORY & AMAZON DYNAMODB TABLE
# TODO: Tulis resource aws_ecr_repository.web_app dan aws_dynamodb_table.shipments (PK: tracking_id)


# BAGIAN 5: ECS FARGATE CLUSTER, LOG GROUP, TASK DEFINITION & SERVICE
# TODO: Tulis resource aws_cloudwatch_log_group.ecs, aws_ecs_cluster.main, aws_ecs_task_definition.web_app, dan aws_ecs_service.web_app


# BAGIAN 6: CLOUDWATCH DASHBOARD (CloudCart-MissionControl)
# TODO: Tulis resource aws_cloudwatch_dashboard.main
