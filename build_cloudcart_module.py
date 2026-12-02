r"""
LKS Cloud Computing 2027 — Marathon Module 13: GitHub Actions CI/CD, Single-File Terraform & Live Full-Stack Web App (CloudCart Express)
Duration: 5 Hours (300 Mins) / 500 Points
Target: D:\LKS-Cloud-2027-GitHub-CICD-CloudCart
"""

import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    Image as RLImage, KeepTogether
)
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

BASE_DIR = Path(r"D:\LKS-Cloud-2027-GitHub-CICD-CloudCart")
TF_DIR = BASE_DIR / "terraform"
SRC_DIR = BASE_DIR / "src" / "web_app"
GH_DIR = BASE_DIR / ".github" / "workflows"
SCRIPTS_DIR = BASE_DIR / "scripts"
DIAGRAM_PATH = BASE_DIR / "architecture_diagram.png"
PDF_OUTPUT = BASE_DIR / "MODUL_SOAL_LKS_2027_GITHUB_CICD_CLOUDCART.pdf"
FONTS_DIR = Path(r"C:\Windows\Fonts")

for alias, fontfile in [
    ("SG",   "segoeui.ttf"),
    ("SGB",  "segoeuib.ttf"),
    ("SGI",  "segoeuii.ttf"),
    ("CON",  "consola.ttf"),
    ("CONB", "consolab.ttf"),
]:
    pdfmetrics.registerFont(TTFont(alias, str(FONTS_DIR / fontfile)))

# ==============================================================================
# SECTION 1: GENERATE WEB APP, GITHUB ACTIONS WORKFLOW & TERRAFORM WORKSPACE
# ==============================================================================
def generate_all_assets():
    print("[1/3] Generating Full-Stack Web App, GitHub Actions CI/CD, and Terraform workspace...")

    for d in [TF_DIR, SRC_DIR / "templates", SRC_DIR / "tests", GH_DIR, SCRIPTS_DIR]:
        d.mkdir(parents=True, exist_ok=True)

    # 1.1 .gitignore
    gitignore = """__pycache__/
*.pyc
.env
.terraform/
*.tfstate
*.tfstate.*
.terraform.lock.hcl
"""
    with open(BASE_DIR / ".gitignore", "w", encoding="utf-8") as f:
        f.write(gitignore)

    # 1.2 GitHub Actions CI/CD Workflow: .github/workflows/deploy.yml
    deploy_yml = """name: CloudCart CI/CD to Amazon ECS Fargate

on:
  push:
    branches:
      - main
  pull_request:
    branches:
      - main

env:
  AWS_REGION: us-east-1
  ECR_REPOSITORY: cloudcart-web-app
  ECS_CLUSTER: cloudcart-prod-cluster
  ECS_SERVICE: cloudcart-web-service
  CONTAINER_NAME: cloudcart-container

jobs:
  test-and-lint:
    name: CI - Lint & Unit Tests
    runs-on: ubuntu-latest
    steps:
      - name: Checkout Source Code
        uses: actions/checkout@v4

      - name: Set up Python 3.12
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Install Dependencies
        run: |
          cd src/web_app
          pip install --upgrade pip
          pip install -r requirements.txt

      - name: Run Flake8 Linter
        run: |
          cd src/web_app
          flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics

      - name: Run PyTest with Coverage (>80%)
        run: |
          cd src/web_app
          pytest tests/ --cov=. --cov-fail-under=80 -v

  build-and-deploy:
    name: CD - Build Docker, Push ECR & Deploy ECS
    needs: test-and-lint
    if: github.ref == 'refs/heads/main' && github.event_name == 'push'
    runs-on: ubuntu-latest
    steps:
      - name: Checkout Source Code
        uses: actions/checkout@v4

      - name: Configure AWS Credentials (Learner Lab)
        uses: aws-actions/configure-aws-credentials@v4
        with:
          aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
          aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
          aws-session-token: ${{ secrets.AWS_SESSION_TOKEN }}
          aws-region: ${{ env.AWS_REGION }}

      - name: Login to Amazon ECR
        id: login-ecr
        uses: aws-actions/amazon-ecr-login@v2

      - name: Build, Tag & Push Docker Image to ECR
        id: build-image
        env:
          ECR_REGISTRY: ${{ steps.login-ecr.outputs.registry }}
          IMAGE_TAG: ${{ github.sha }}
        run: |
          cd src/web_app
          docker build -t $ECR_REGISTRY/$ECR_REPOSITORY:$IMAGE_TAG -t $ECR_REGISTRY/$ECR_REPOSITORY:latest .
          docker push $ECR_REGISTRY/$ECR_REPOSITORY:$IMAGE_TAG
          docker push $ECR_REGISTRY/$ECR_REPOSITORY:latest
          echo "image=$ECR_REGISTRY/$ECR_REPOSITORY:$IMAGE_TAG" >> $GITHUB_OUTPUT

      - name: Force New ECS Fargate Deployment
        run: |
          aws ecs update-service \\
            --cluster ${{ env.ECS_CLUSTER }} \\
            --service ${{ env.ECS_SERVICE }} \\
            --force-new-deployment \\
            --region ${{ env.AWS_REGION }}
"""
    with open(GH_DIR / "deploy.yml", "w", encoding="utf-8") as f:
        f.write(deploy_yml)

    # 1.3 Full-Stack Web App Backend: src/web_app/app.py
    app_py = '''"""
CloudCart Express — Full-Stack Logistics & Shipment Tracking Portal
Backend: Python Flask + Gunicorn
Database: Amazon DynamoDB (cloudcart-shipments) with automatic local fallback
"""

import os
import time
import uuid
import socket
from datetime import datetime
from flask import Flask, render_template, request, jsonify
import boto3

app = Flask(__name__)

APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
DYNAMODB_TABLE = os.getenv("DYNAMODB_TABLE", "cloudcart-shipments")
HOSTNAME = socket.gethostname()
START_TIME = time.time()

dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION)

LOCAL_SHIPMENTS = [
    {
        "tracking_id": "CC-SHIP-1001",
        "sender_name": "PT Nusantara Tech",
        "destination": "Surabaya, ID",
        "weight_kg": "4.5",
        "shipping_tier": "EXPRESS_AIR",
        "status": "IN_TRANSIT",
        "created_at": "2026-12-01 09:30:00"
    },
    {
        "tracking_id": "CC-SHIP-1002",
        "sender_name": "Global Electronics",
        "destination": "Singapore, SG",
        "weight_kg": "12.0",
        "shipping_tier": "PRIORITY_FREIGHT",
        "status": "DELIVERED",
        "created_at": "2026-12-01 11:15:00"
    }
]

@app.route("/")
def index():
    return render_template(
        "index.html",
        version=APP_VERSION,
        hostname=HOSTNAME,
        table_name=DYNAMODB_TABLE,
        region=AWS_REGION
    )

@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "service": "CloudCart-Express-Portal",
        "version": APP_VERSION,
        "hostname": HOSTNAME,
        "dynamodb_table": DYNAMODB_TABLE,
        "uptime_seconds": round(time.time() - START_TIME, 2)
    }), 200

@app.route("/api/shipments", methods=["GET", "POST"])
def handle_shipments():
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        sender = str(data.get("sender_name", "")).strip()
        dest = str(data.get("destination", "")).strip()
        weight = data.get("weight_kg", 1.0)
        tier = str(data.get("shipping_tier", "STANDARD"))

        if not sender or not dest:
            return jsonify({"status": "error", "message": "sender_name and destination are required"}), 400

        tracking_id = f"CC-SHIP-{uuid.uuid4().hex[:6].upper()}"
        created_at = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
        item = {
            "tracking_id": tracking_id,
            "sender_name": sender,
            "destination": dest,
            "weight_kg": str(weight),
            "shipping_tier": tier,
            "status": "DISPATCHED",
            "created_at": created_at
        }

        db_source = "Local Memory"
        try:
            table = dynamodb.Table(DYNAMODB_TABLE)
            table.put_item(Item=item)
            db_source = "Amazon DynamoDB"
        except Exception:
            pass

        LOCAL_SHIPMENTS.insert(0, item)
        return jsonify({
            "status": "success",
            "database_source": db_source,
            "shipment": item
        }), 201

    # GET
    try:
        table = dynamodb.Table(DYNAMODB_TABLE)
        resp = table.scan(Limit=20)
        items = resp.get("Items", [])
        if items:
            return jsonify({"status": "success", "database_source": "Amazon DynamoDB", "shipments": items}), 200
    except Exception:
        pass

    return jsonify({"status": "success", "database_source": "Local Memory", "shipments": LOCAL_SHIPMENTS[:20]}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 8080)), debug=False)
'''
    with open(SRC_DIR / "app.py", "w", encoding="utf-8") as f:
        f.write(app_py)

    # 1.4 Modern Web UI: src/web_app/templates/index.html
    index_html = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>CloudCart Express — GitHub CI/CD & ECS Fargate Portal</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        body { background-color: #090D16; color: #F1F5F9; font-family: "Segoe UI", sans-serif; }
        .nav-bar { background-color: rgba(15, 23, 42, 0.95); border-bottom: 1px solid #1E293B; }
        .cc-card { background-color: #111827; border: 1px solid #1F2937; border-radius: 12px; }
        .form-control, .form-select { background-color: #1F2937; border: 1px solid #374151; color: #F9FAFB; }
        .form-control:focus, .form-select:focus { background-color: #1F2937; border-color: #38BDF8; color: #FFF; }
    </style>
</head>
<body>
<nav class="navbar navbar-dark nav-bar py-3 sticky-top">
    <div class="container">
        <a class="navbar-brand fw-bold text-info fs-4" href="/">
            <i class="fa-solid fa-truck-fast me-2"></i>CloudCart <span class="badge bg-primary fs-6">Express</span>
        </a>
        <div class="d-flex gap-2 align-items-center">
            <span class="badge bg-dark border border-secondary text-light">Host: <code>{{ hostname }}</code></span>
            <span class="badge bg-dark border border-secondary text-warning">DB: <code>{{ table_name }}</code></span>
            <span class="badge bg-info text-dark fw-bold">v{{ version }}</span>
        </div>
    </div>
</nav>

<div class="container my-4">
    <div class="cc-card p-4 mb-4 d-md-flex justify-content-between align-items-center">
        <div>
            <span class="badge bg-success mb-2">Automated via GitHub Actions + Terraform + ECS Fargate</span>
            <h2 class="fw-bold mb-1">Omnichannel Logistics & Shipment Dispatch Portal</h2>
            <p class="text-secondary mb-0">Every <code>git push</code> to GitHub automatically tests, builds, and deploys this live web app.</p>
        </div>
    </div>

    <div class="row g-4">
        <div class="col-lg-5">
            <div class="cc-card p-4 h-100">
                <h5 class="fw-bold mb-3"><i class="fa-solid fa-box-open text-info me-2"></i>Create New Shipment</h5>
                <form onsubmit="event.preventDefault(); createShipment();">
                    <div class="mb-3">
                        <label class="form-label small text-secondary">Sender / Company Name</label>
                        <input type="text" id="sName" class="form-control" required placeholder="e.g. PT Maju Jaya">
                    </div>
                    <div class="mb-3">
                        <label class="form-label small text-secondary">Destination City</label>
                        <input type="text" id="sDest" class="form-control" required placeholder="e.g. Jakarta, ID">
                    </div>
                    <div class="row g-2 mb-3">
                        <div class="col-6">
                            <label class="form-label small text-secondary">Weight (kg)</label>
                            <input type="number" step="0.1" id="sWeight" class="form-control" value="3.5" required>
                        </div>
                        <div class="col-6">
                            <label class="form-label small text-secondary">Shipping Tier</label>
                            <select id="sTier" class="form-select">
                                <option value="EXPRESS_AIR">EXPRESS_AIR</option>
                                <option value="PRIORITY_FREIGHT">PRIORITY_FREIGHT</option>
                                <option value="STANDARD">STANDARD</option>
                            </select>
                        </div>
                    </div>
                    <button type="submit" id="btnDispatch" class="btn btn-info text-dark fw-bold w-100 py-2">
                        <i class="fa-solid fa-paper-plane me-1"></i> Dispatch Shipment
                    </button>
                </form>
            </div>
        </div>

        <div class="col-lg-7">
            <div class="cc-card p-4 h-100">
                <div class="d-flex justify-content-between align-items-center mb-3">
                    <h5 class="fw-bold mb-0"><i class="fa-solid fa-list-check text-info me-2"></i>Live Shipments (DynamoDB)</h5>
                    <button class="btn btn-sm btn-outline-info" onclick="loadShipments()"><i class="fa-solid fa-rotate me-1"></i> Refresh</button>
                </div>
                <div class="table-responsive">
                    <table class="table table-dark table-hover align-middle mb-0">
                        <thead>
                            <tr class="text-secondary small">
                                <th>Tracking ID</th>
                                <th>Sender</th>
                                <th>Destination</th>
                                <th>Tier</th>
                                <th>Status</th>
                            </tr>
                        </thead>
                        <tbody id="shipmentsBody">
                            <tr><td colspan="5" class="text-center text-secondary py-3">Loading shipments...</td></tr>
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    </div>
</div>

<script>
async function createShipment() {
    const btn = document.getElementById("btnDispatch");
    btn.disabled = true;
    const payload = {
        sender_name: document.getElementById("sName").value,
        destination: document.getElementById("sDest").value,
        weight_kg: document.getElementById("sWeight").value,
        shipping_tier: document.getElementById("sTier").value
    };
    try {
        const res = await fetch("/api/shipments", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify(payload)
        });
        if (res.ok) {
            document.getElementById("sName").value = "";
            document.getElementById("sDest").value = "";
            loadShipments();
        }
    } finally {
        btn.disabled = false;
    }
}

async function loadShipments() {
    const res = await fetch("/api/shipments");
    const data = await res.json();
    const tbody = document.getElementById("shipmentsBody");
    tbody.innerHTML = "";
    data.shipments.forEach(s => {
        const tr = document.createElement("tr");
        tr.innerHTML = `
            <td><code class="text-info">${s.tracking_id}</code></td>
            <td>${s.sender_name}</td>
            <td>${s.destination}</td>
            <td><span class="badge bg-secondary">${s.shipping_tier}</span></td>
            <td><span class="badge bg-success">${s.status}</span></td>
        `;
        tbody.appendChild(tr);
    });
}
window.onload = loadShipments;
</script>
</body>
</html>
'''
    with open(SRC_DIR / "templates" / "index.html", "w", encoding="utf-8") as f:
        f.write(index_html)

    # 1.5 Requirements, Tests & Dockerfile
    with open(SRC_DIR / "requirements.txt", "w", encoding="utf-8") as f:
        f.write("Flask==3.0.3\ngunicorn==22.0.0\nboto3==1.34.131\npytest==8.2.2\npytest-cov==5.0.0\nflake8==7.1.0\n")

    test_py = '''import pytest
from app import app

@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client

def test_home(client):
    res = client.get("/")
    assert res.status_code == 200
    assert b"CloudCart" in res.data

def test_health(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json()["status"] == "healthy"

def test_create_shipment(client):
    res = client.post("/api/shipments", json={
        "sender_name": "Test Corp",
        "destination": "Bandung, ID",
        "weight_kg": 2.5,
        "shipping_tier": "EXPRESS_AIR"
    })
    assert res.status_code == 201
    assert res.get_json()["status"] == "success"

def test_get_shipments(client):
    res = client.get("/api/shipments")
    assert res.status_code == 200
    assert len(res.get_json()["shipments"]) >= 2
'''
    with open(SRC_DIR / "tests" / "test_app.py", "w", encoding="utf-8") as f:
        f.write(test_py)

    dockerfile = '''FROM python:3.12-slim AS builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM python:3.12-slim AS runner
WORKDIR /app
RUN addgroup --system --gid 1001 appgroup && adduser --system --uid 1001 --ingroup appgroup --no-create-home appuser
COPY --from=builder /install /usr/local
COPY . /app
RUN chown -R appuser:appgroup /app
USER 1001
ENV PORT=8080 PYTHONUNBUFFERED=1 APP_VERSION=1.0.0
EXPOSE 8080
HEALTHCHECK --interval=15s --timeout=4s --retries=3 CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8080/health')" || exit 1
ENTRYPOINT ["gunicorn", "--bind", "0.0.0.0:8080", "--workers", "2", "--threads", "4", "app:app"]
'''
    with open(SRC_DIR / "Dockerfile", "w", encoding="utf-8") as f:
        f.write(dockerfile)

    # 1.6 Terraform Files (Student Workspace main.tf + main.tf.solution + variables + outputs)
    main_tf_student = '''# ==============================================================================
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
'''
    with open(TF_DIR / "main.tf", "w", encoding="utf-8") as f:
        f.write(main_tf_student)

    main_tf_solution = '''terraform {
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

# BAGIAN 1: NETWORKING
resource "aws_vpc" "main" {
  cidr_block           = var.vpc_cidr
  enable_dns_hostnames = true
  enable_dns_support   = true
  tags                 = { Name = "${var.project_name}-vpc" }
}

resource "aws_internet_gateway" "igw" {
  vpc_id = aws_vpc.main.id
  tags   = { Name = "${var.project_name}-igw" }
}

resource "aws_subnet" "public_1" {
  vpc_id                  = aws_vpc.main.id
  cidr_block              = cidrsubnet(var.vpc_cidr, 8, 1)
  availability_zone       = "${var.aws_region}a"
  map_public_ip_on_launch = true
  tags                    = { Name = "${var.project_name}-public-1" }
}

resource "aws_subnet" "public_2" {
  vpc_id                  = aws_vpc.main.id
  cidr_block              = cidrsubnet(var.vpc_cidr, 8, 2)
  availability_zone       = "${var.aws_region}b"
  map_public_ip_on_launch = true
  tags                    = { Name = "${var.project_name}-public-2" }
}

resource "aws_route_table" "public" {
  vpc_id = aws_vpc.main.id
  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.igw.id
  }
  tags = { Name = "${var.project_name}-rt-public" }
}

resource "aws_route_table_association" "pub_1" {
  subnet_id      = aws_subnet.public_1.id
  route_table_id = aws_route_table.public.id
}

resource "aws_route_table_association" "pub_2" {
  subnet_id      = aws_subnet.public_2.id
  route_table_id = aws_route_table.public.id
}

# BAGIAN 2: SECURITY GROUPS
resource "aws_security_group" "alb" {
  name   = "${var.project_name}-sg-alb"
  vpc_id = aws_vpc.main.id
  ingress {
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_security_group" "ecs" {
  name   = "${var.project_name}-sg-ecs"
  vpc_id = aws_vpc.main.id
  ingress {
    from_port       = var.container_port
    to_port         = var.container_port
    protocol        = "tcp"
    security_groups = [aws_security_group.alb.id]
  }
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

# BAGIAN 3: ALB & TARGET GROUP
resource "aws_lb" "main" {
  name               = "${var.project_name}-alb"
  internal           = false
  load_balancer_type = "application"
  security_groups    = [aws_security_group.alb.id]
  subnets            = [aws_subnet.public_1.id, aws_subnet.public_2.id]
}

resource "aws_lb_target_group" "web" {
  name        = "${var.project_name}-tg"
  port        = var.container_port
  protocol    = "HTTP"
  vpc_id      = aws_vpc.main.id
  target_type = "ip"
  health_check {
    path                = "/health"
    matcher             = "200"
    interval            = 15
    timeout             = 5
    healthy_threshold   = 2
    unhealthy_threshold = 3
  }
}

resource "aws_lb_listener" "http" {
  load_balancer_arn = aws_lb.main.arn
  port              = 80
  protocol          = "HTTP"
  default_action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.web.arn
  }
}

# BAGIAN 4: ECR & DYNAMODB
resource "aws_ecr_repository" "web_app" {
  name                 = "${var.project_name}-web-app"
  image_tag_mutability = "MUTABLE"
  image_scanning_configuration { scan_on_push = true }
}

resource "aws_dynamodb_table" "shipments" {
  name         = "${var.project_name}-shipments"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "tracking_id"
  attribute {
    name = "tracking_id"
    type = "S"
  }
}

# BAGIAN 5: ECS CLUSTER, TASKDEF & SERVICE
resource "aws_cloudwatch_log_group" "ecs" {
  name              = "/ecs/${var.project_name}-web-app"
  retention_in_days = 7
}

resource "aws_ecs_cluster" "main" {
  name = "${var.project_name}-prod-cluster"
  setting {
    name  = "containerInsights"
    value = "enabled"
  }
}

resource "aws_ecs_task_definition" "web_app" {
  family                   = "${var.project_name}-taskdef"
  network_mode             = "awsvpc"
  requires_compatibilities = ["FARGATE"]
  cpu                      = "512"
  memory                   = "1024"
  execution_role_arn       = "arn:aws:iam::${data.aws_caller_identity.current.account_id}:role/LabRole"
  task_role_arn            = "arn:aws:iam::${data.aws_caller_identity.current.account_id}:role/LabRole"

  container_definitions = jsonencode([
    {
      name      = "cloudcart-container"
      image     = "${aws_ecr_repository.web_app.repository_url}:latest"
      essential = true
      portMappings = [{
        containerPort = var.container_port
        hostPort      = var.container_port
        protocol      = "tcp"
      }]
      environment = [
        { name = "AWS_REGION", value = var.aws_region },
        { name = "DYNAMODB_TABLE", value = aws_dynamodb_table.shipments.name }
      ]
      logConfiguration = {
        logDriver = "awslogs"
        options = {
          "awslogs-group"         = aws_cloudwatch_log_group.ecs.name
          "awslogs-region"        = var.aws_region
          "awslogs-stream-prefix" = "ecs"
        }
      }
    }
  ])
}

resource "aws_ecs_service" "web_app" {
  name            = "${var.project_name}-web-service"
  cluster         = aws_ecs_cluster.main.id
  task_definition = aws_ecs_task_definition.web_app.arn
  desired_count   = var.desired_count
  launch_type     = "FARGATE"
  network_configuration {
    subnets          = [aws_subnet.public_1.id, aws_subnet.public_2.id]
    security_groups  = [aws_security_group.ecs.id]
    assign_public_ip = true
  }
  load_balancer {
    target_group_arn = aws_lb_target_group.web.arn
    container_name   = "cloudcart-container"
    container_port   = var.container_port
  }
  depends_on = [aws_lb_listener.http]
}

# BAGIAN 6: CLOUDWATCH DASHBOARD
resource "aws_cloudwatch_dashboard" "main" {
  dashboard_name = "CloudCart-MissionControl"
  dashboard_body = jsonencode({
    widgets = [
      {
        type = "metric", x = 0, y = 0, width = 12, height = 6,
        properties = {
          metrics = [["AWS/ApplicationELB", "RequestCount", "LoadBalancer", aws_lb.main.arn_suffix]]
          view    = "timeSeries", region = var.aws_region, title = "ALB Request Traffic"
        }
      },
      {
        type = "metric", x = 12, y = 0, width = 12, height = 6,
        properties = {
          metrics = [["AWS/ECS", "CPUUtilization", "ServiceName", aws_ecs_service.web_app.name, "ClusterName", aws_ecs_cluster.main.name]]
          view    = "timeSeries", region = var.aws_region, title = "ECS Fargate CPU Utilization"
        }
      }
    ]
  })
}
'''
    with open(TF_DIR / "main.tf.solution", "w", encoding="utf-8") as f:
        f.write(main_tf_solution)

    with open(TF_DIR / "variables.tf", "w", encoding="utf-8") as f:
        f.write('''variable "aws_region" { default = "us-east-1" }
variable "project_name" { default = "cloudcart" }
variable "vpc_cidr" { default = "10.95.0.0/16" }
variable "container_port" { default = 8080 }
variable "desired_count" { default = 2 }
''')

    with open(TF_DIR / "outputs.tf", "w", encoding="utf-8") as f:
        f.write('''output "live_web_url" {
  value = "http://${aws_lb.main.dns_name}"
}
output "ecr_repository_url" {
  value = aws_ecr_repository.web_app.repository_url
}
output "dynamodb_table_name" {
  value = aws_dynamodb_table.shipments.name
}
''')

    with open(TF_DIR / "terraform.tfvars", "w", encoding="utf-8") as f:
        f.write('aws_region = "us-east-1"\nproject_name = "cloudcart"\nvpc_cidr = "10.95.0.0/16"\ncontainer_port = 8080\ndesired_count = 2\n')

    # 1.7 Verification Script
    with open(SCRIPTS_DIR / "test_live_cloudcart.py", "w", encoding="utf-8") as f:
        f.write('''import sys, json, urllib.request
if len(sys.argv) < 2:
    print("Usage: python test_live_cloudcart.py <ALB_DNS_OR_URL>")
    sys.exit(1)
url = sys.argv[1] if sys.argv[1].startswith("http") else f"http://{sys.argv[1]}"
with urllib.request.urlopen(f"{url}/health", timeout=5) as r:
    print("Health:", json.loads(r.read().decode()))
req = urllib.request.Request(f"{url}/api/shipments", data=json.dumps({"sender_name":"LKS Bot","destination":"Surabaya, ID","weight_kg":2.0,"shipping_tier":"EXPRESS_AIR"}).encode(), headers={"Content-Type":"application/json"}, method="POST")
with urllib.request.urlopen(req, timeout=5) as r:
    print("Created:", json.loads(r.read().decode()))
''')

    print("Assets generated successfully.")

# ==============================================================================
# SECTION 2: HIGH-RESOLUTION ARCHITECTURE DIAGRAM (PILLOW)
# ==============================================================================
def generate_diagram():
    print(f"[2/3] Generating 1800x1150 architecture diagram at: {DIAGRAM_PATH}")
    w, h = 1800, 1150
    img = Image.new("RGB", (w, h), "#0A0F1D")
    draw = ImageDraw.Draw(img)

    def f(name, sz):
        try:
            return ImageFont.truetype(str(FONTS_DIR / name), sz)
        except Exception:
            return ImageFont.load_default()

    f_title = f("segoeuib.ttf", 25)
    f_sub   = f("segoeui.ttf", 13)
    f_hdr   = f("segoeuib.ttf", 14)
    f_cardh = f("segoeuib.ttf", 12)
    f_body  = f("segoeui.ttf", 10.5)
    f_mono  = f("consola.ttf", 9.5)
    f_badge = f("segoeuib.ttf", 11)

    for x in range(0, w, 40):
        draw.line([(x, 0), (x, h)], fill="#111B2E", width=1)
    for y in range(0, h, 40):
        draw.line([(0, y), (w, y)], fill="#111B2E", width=1)

    draw.rectangle([(0, 0), (w, 110)], fill="#0F172A", outline="#1E293B", width=2)
    draw.line([(0, 110), (w, 110)], fill="#38BDF8", width=3)

    draw.text((45, 20), "LKS CLOUD COMPUTING 2027  -  MODULE 13: GITHUB ACTIONS CI/CD & TERRAFORM", fill="#38BDF8", font=f_title)
    draw.text((45, 62), "CloudCart Express: Git Push -> GitHub Actions -> Amazon ECR -> Single-File Terraform -> ECS Fargate & DynamoDB", fill="#94A3B8", font=f_sub)

    draw.rounded_rectangle([(1455, 22), (1755, 52)], radius=6, fill="#1E3A8A", outline="#3B82F6", width=2)
    draw.text((1475, 29), "DURATION: 5 HOURS (300 MINS)", fill="#93C5FD", font=f_badge)

    draw.rounded_rectangle([(1455, 62), (1755, 92)], radius=6, fill="#065F46", outline="#10B981", width=2)
    draw.text((1495, 69), "TOTAL SCORE: 500 POINTS", fill="#6EE7B7", font=f_badge)

    layers = [
        {
            "num": "1", "title": "GIT & GITHUB", "sub": "Source Control & Secrets",
            "color": "#6366F1", "bg": "#0D1326", "x1": 35, "x2": 355,
            "cards": [
                {"title": "Local Git Workflow", "badge": "git push", "items": ["• git init & .gitignore", "• feature/v2 branch workflow", "• Pull Request & Merge", "• Push to origin main"]},
                {"title": "GitHub Repository", "badge": "cloudcart-app", "items": ["• Hosts src/web_app/ & .github/", "• Branch protection rules", "• Tracks commit SHA history", "• Triggers workflow on push"]},
                {"title": "GitHub Secrets", "badge": "Encrypted Vault", "items": ["• AWS_ACCESS_KEY_ID", "• AWS_SECRET_ACCESS_KEY", "• AWS_SESSION_TOKEN (Lab)", "• Never commit keys in code"]}
            ]
        },
        {
            "num": "2", "title": "GITHUB ACTIONS", "sub": "Automated CI/CD Pipeline",
            "color": "#EC4899", "bg": "#170E1E", "x1": 385, "x2": 705,
            "cards": [
                {"title": "CI: Lint & Unit Tests", "badge": "ubuntu-latest", "items": ["• actions/checkout@v4", "• flake8 syntax & quality check", "• pytest tests/ --cov-fail-under=80", "• Blocks merge if tests fail"]},
                {"title": "CD: Docker Packaging", "badge": "Multi-Stage", "items": ["• aws-actions/amazon-ecr-login", "• Build python:3.12-slim image", "• Tag with github.sha & :latest", "• Push image to Amazon ECR"]},
                {"title": "CD: ECS Deployment", "badge": "Auto Rollout", "items": ["• aws ecs update-service", "• --force-new-deployment", "• Zero-downtime rolling swap", "• Updates live web app on push"]}
            ]
        },
        {
            "num": "3", "title": "TERRAFORM IAC", "sub": "Single-File main.tf",
            "color": "#F59E0B", "bg": "#1A150A", "x1": 735, "x2": 1055,
            "cards": [
                {"title": "Student Worksheet", "badge": "main.tf", "items": ["• 6 TODO infrastructure blocks", "• variables.tf & outputs.tf", "• terraform validate check", "• terraform apply -auto-approve"]},
                {"title": "Amazon ECR Registry", "badge": "cloudcart-web-app", "items": ["• Private container registry", "• scan_on_push = true", "• Stores SHA-tagged releases", "• Integrated with LabRole"]},
                {"title": "Amazon DynamoDB", "badge": "cloudcart-shipments", "items": ["• Billing: PAY_PER_REQUEST", "• Hash Key: tracking_id (S)", "• Persistent shipment ledger", "• Accessed by ECS tasks"]}
            ]
        },
        {
            "num": "4", "title": "AWS NETWORK & ECS", "sub": "VPC, ALB & Fargate",
            "color": "#10B981", "bg": "#091B16", "x1": 1085, "x2": 1405,
            "cards": [
                {"title": "VPC (10.95.0.0/16)", "badge": "Multi-AZ", "items": ["• Public-1 (us-east-1a)", "• Public-2 (us-east-1b)", "• Internet Gateway & Route Table", "• ALB SG (80) & ECS SG (8080)"]},
                {"title": "Application Load Balancer", "badge": "Port 80 Ingress", "items": ["• cloudcart-alb (Internet-facing)", "• Target Group: cloudcart-tg", "• Health check: /health (15s)", "• Outputs live_web_url"]},
                {"title": "ECS Fargate Service", "badge": "2 Active Tasks", "items": ["• cloudcart-prod-cluster", "• 0.5 vCPU / 1GB RAM per task", "• Non-root container (UID 1001)", "• IAM Role: LabRole"]}
            ]
        },
        {
            "num": "5", "title": "LIVE WEB & OPS", "sub": "Storefront & CloudWatch",
            "color": "#3B82F6", "bg": "#0B1528", "x1": 1435, "x2": 1765,
            "cards": [
                {"title": "CloudCart Web Portal", "badge": "Live Browser UI", "items": ["• Create New Shipment form", "• Live DynamoDB table feed", "• Shows ECS container hostname", "• Updates after git push"]},
                {"title": "REST API Endpoints", "badge": "Flask + Gunicorn", "items": ["• GET / (HTML5 Storefront)", "• GET /health (200 OK JSON)", "• POST /api/shipments", "• GET /api/shipments"]},
                {"title": "CloudWatch Ops", "badge": "MissionControl", "items": ["• CloudCart-MissionControl", "• ALB RequestCount widget", "• ECS CPUUtilization widget", "• /ecs/cloudcart-web-app logs"]}
            ]
        }
    ]

    y_top, y_bot = 135, 1095
    for layer in layers:
        x1, x2, col = layer["x1"], layer["x2"], layer["color"]
        draw.rounded_rectangle([(x1, y_top), (x2, y_bot)], radius=10, fill=layer["bg"], outline=col, width=2)
        draw.rounded_rectangle([(x1 + 6, y_top + 6), (x2 - 6, y_top + 62)], radius=6, fill="#0F172A", outline=col, width=1)
        draw.rounded_rectangle([(x1 + 12, y_top + 14), (x1 + 42, y_top + 48)], radius=4, fill=col)
        draw.text((x1 + 22, y_top + 20), layer["num"], fill="#FFFFFF", font=f_hdr)
        draw.text((x1 + 52, y_top + 16), layer["title"], fill="#F8FAFC", font=f_hdr)
        draw.text((x1 + 52, y_top + 38), layer["sub"], fill="#94A3B8", font=f_body)

        cy, ch, gap = y_top + 76, 278, 18
        for card in layer["cards"]:
            draw.rounded_rectangle([(x1 + 12, cy), (x2 - 12, cy + ch)], radius=8, fill="#111827", outline="#1F2937", width=1)
            draw.line([(x1 + 12, cy + 34), (x2 - 12, cy + 34)], fill="#1F2937", width=1)
            draw.text((x1 + 22, cy + 10), card["title"], fill="#E2E8F0", font=f_cardh)
            tw = draw.textlength(card["badge"], font=f_mono)
            bx1, bx2 = x2 - 24 - tw - 12, x2 - 24
            draw.rounded_rectangle([(bx1, cy + 7), (bx2, cy + 26)], radius=4, fill="#1E293B", outline=col, width=1)
            draw.text((bx1 + 6, cy + 11), card["badge"], fill=col, font=f_mono)
            iy = cy + 48
            for item in card["items"]:
                draw.text((x1 + 24, iy), item, fill="#CBD5E1", font=f_body)
                iy += 53
            cy += ch + gap

    def draw_arrow(x_start, x_end, y_pos, label, color="#38BDF8"):
        draw.line([(x_start, y_pos), (x_end, y_pos)], fill=color, width=2)
        draw.polygon([(x_end, y_pos), (x_end - 8, y_pos - 4), (x_end - 8, y_pos + 4)], fill=color)
        tw = draw.textlength(label, font=f_mono)
        mx = (x_start + x_end) / 2
        draw.rounded_rectangle([(mx - tw/2 - 4, y_pos - 16), (mx + tw/2 + 4, y_pos - 3)], radius=3, fill="#0F172A", outline=color, width=1)
        draw.text((mx - tw/2, y_pos - 14), label, fill=color, font=f_mono)

    draw_arrow(355, 385, 270, "git push", "#6366F1")
    draw_arrow(705, 735, 270, "ECR push", "#EC4899")
    draw_arrow(1055, 1085, 270, "tf apply", "#F59E0B")
    draw_arrow(1405, 1435, 270, "HTTP 80", "#10B981")

    draw.rounded_rectangle([(35, 1105), (1765, 1138)], radius=4, fill="#0F172A", outline="#334155", width=1)
    draw.text((45, 1115), "GITHUB CI/CD WORKFLOW: Local Git -> GitHub Repo -> GitHub Actions (PyTest + Docker) -> Amazon ECR -> Terraform ECS Fargate -> Live Web & DynamoDB", fill="#38BDF8", font=f_mono)

    img.save(str(DIAGRAM_PATH), quality=95)
    print("Architecture diagram generated successfully.")

# ==============================================================================
# SECTION 3: STANDALONE EXAM PDF GENERATOR (REPORTLAB)
# ==============================================================================
class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super(NumberedCanvas, self).__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super(NumberedCanvas, self).showPage()
        super(NumberedCanvas, self).save()

    def draw_page_decorations(self, total_pages):
        self.saveState()
        pw, ph = A4
        if self._pageNumber > 1:
            self.setStrokeColor(HexColor("#CBD5E1"))
            self.setLineWidth(0.6)
            self.line(1.6 * cm, ph - 1.2 * cm, pw - 1.6 * cm, ph - 1.2 * cm)
            self.setFillColor(HexColor("#0284C7"))
            self.rect(1.6 * cm, ph - 1.15 * cm, 4, 8, fill=True, stroke=False)
            self.setFont("SGB", 8.5)
            self.drawString(1.6 * cm + 8, ph - 1.12 * cm, "Modul LKS Cloud Computing 2027 (Marathon)")
            self.setFont("SG", 8)
            self.setFillColor(HexColor("#475569"))
            self.drawRightString(pw - 1.6 * cm, ph - 1.12 * cm, "CloudCart Express — GitHub CI/CD & Terraform")
        self.setStrokeColor(HexColor("#CBD5E1"))
        self.setLineWidth(0.6)
        self.line(1.6 * cm, 1.25 * cm, pw - 1.6 * cm, 1.25 * cm)
        self.setFont("SG", 8)
        self.setFillColor(HexColor("#94A3B8"))
        self.drawString(1.6 * cm, 0.85 * cm, "Training Document — Not Official LKS Exam | Do Not Distribute")
        self.drawRightString(pw - 1.6 * cm, 0.85 * cm, f"Page {self._pageNumber} of {total_pages}")
        self.restoreState()

def build_pdf():
    print(f"[3/3] Building standalone exam PDF at: {PDF_OUTPUT}")
    doc = SimpleDocTemplate(str(PDF_OUTPUT), pagesize=A4, topMargin=1.4*cm, bottomMargin=1.4*cm, leftMargin=1.6*cm, rightMargin=1.6*cm)
    pw = A4[0] - 3.2 * cm
    story = []

    CN, CV, CGR, CGRL, CWH, CTX, CGRY, CDKBG, CDKTX = "#0F172A", "#7C3AED", "#059669", "#ECFDF5", "#FFFFFF", "#1E293B", "#F1F5F9", "#0F172A", "#34D399"

    def ps(name, font="SG", size=9.5, color=CTX, leading=14, align=TA_LEFT, sb=0, sa=3, li=0):
        return ParagraphStyle(name, fontName=font, fontSize=size, textColor=HexColor(color), leading=leading, alignment=align, spaceBefore=sb, spaceAfter=sa, leftIndent=li)

    S_BODY, S_BODYJ = ps("body"), ps("bodyj", align=TA_JUSTIFY)
    S_H2 = ps("h2", font="SGB", size=11, color=CWH, leading=16, align=TA_CENTER)
    S_TASK = ps("task", font="SGB", size=10, color=CWH, leading=15)
    S_SPEC = ps("spec", size=8.5, color=CTX, leading=12)
    S_SPECH = ps("spech", font="SGB", size=8.5, color=CWH, leading=12, align=TA_CENTER)

    def banner(text, fill):
        t = Table([[Paragraph(text, S_H2)]], colWidths=[pw])
        t.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,-1), HexColor(fill)), ("TOPPADDING",(0,0),(-1,-1),8), ("BOTTOMPADDING",(0,0),(-1,-1),8), ("LEFTPADDING",(0,0),(-1,-1),12), ("RIGHTPADDING",(0,0),(-1,-1),12)]))
        return t

    def code_box(code_lines):
        text = "<br/>".join(line.replace(" ", "&nbsp;").replace("<", "&lt;").replace(">", "&gt;") for line in code_lines)
        p = Paragraph(text, ps("codeinner", font="CON", size=8.1, color=CDKTX, leading=12.5))
        t = Table([[p]], colWidths=[pw])
        t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),HexColor(CDKBG)), ("TOPPADDING",(0,0),(-1,-1),8), ("BOTTOMPADDING",(0,0),(-1,-1),8), ("LEFTPADDING",(0,0),(-1,-1),12), ("RIGHTPADDING",(0,0),(-1,-1),12), ("BOX",(0,0),(-1,-1),1,HexColor("#10B981"))]))
        return t

    def spec_table(headers, rows, col_ratios=None):
        col_ratios = col_ratios or [1/len(headers)]*len(headers)
        col_w = [pw * r for r in col_ratios]
        data = [[Paragraph(h, S_SPECH) for h in headers]] + [[Paragraph(str(c), S_SPEC) for c in r] for r in rows]
        t = Table(data, colWidths=col_w, repeatRows=1)
        sty = TableStyle([("BACKGROUND",(0,0),(-1,0),HexColor(CN)), ("GRID",(0,0),(-1,-1),0.4,HexColor("#94A3B8")), ("VALIGN",(0,0),(-1,-1),"TOP"), ("TOPPADDING",(0,0),(-1,-1),4), ("BOTTOMPADDING",(0,0),(-1,-1),4), ("LEFTPADDING",(0,0),(-1,-1),5), ("RIGHTPADDING",(0,0),(-1,-1),5)])
        for i in range(1, len(data)):
            if i % 2 == 0:
                sty.add("BACKGROUND", (0, i), (-1, i), HexColor(CGRY))
        t.setStyle(sty)
        return t

    def task_header(num, title, points):
        hdr = Table([[Paragraph(f"TASK {num}  —  {title}", S_TASK), Paragraph(f"{points} pts", ps("pts", font="SGB", size=10, color=CWH, align=TA_RIGHT))]], colWidths=[pw*0.82, pw*0.18])
        hdr.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),HexColor(CV)), ("LEFTPADDING",(0,0),(-1,-1),10), ("RIGHTPADDING",(0,0),(-1,-1),10), ("TOPPADDING",(0,0),(-1,-1),6), ("BOTTOMPADDING",(0,0),(-1,-1),6)]))
        return hdr

    def svc_badge(services_str):
        t = Table([[Paragraph(f"<font name='CON' color='#059669'><b>SERVICES:</b> {services_str}</font>", ps("svcb", font="CON", size=8.3, color="#059669"))]], colWidths=[pw])
        t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),HexColor("#ECFDF5")), ("TOPPADDING",(0,0),(-1,-1),4), ("BOTTOMPADDING",(0,0),(-1,-1),4), ("LEFTPADDING",(0,0),(-1,-1),8), ("RIGHTPADDING",(0,0),(-1,-1),8), ("LINEBELOW",(0,0),(-1,-1),0.5,HexColor("#A7F3D0"))]))
        return t

    def sp(h=8):
        return Spacer(1, h)

    # HEADER
    t_header = Table([
        [Paragraph("LKS CLOUD COMPUTING 2027", ps("h_sub", font="SGB", size=11, color="#38BDF8", align=TA_CENTER))],
        [Paragraph("MARATHON MODULE 13: GITHUB ACTIONS CI/CD, TERRAFORM & LIVE WEB APP", ps("h_main", font="SGB", size=14.2, color=CWH, align=TA_CENTER, leading=19))],
        [Paragraph("CloudCart Express: Git Push Workflow, GitHub Actions CI/CD, Single-File Terraform & ECS Fargate Storefront", ps("h_desc", font="SGI", size=9, color="#94A3B8", align=TA_CENTER, leading=13))],
    ], colWidths=[pw])
    t_header.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),HexColor(CN)), ("TOPPADDING",(0,0),(-1,-1),9), ("BOTTOMPADDING",(0,0),(-1,-1),9)]))
    story += [t_header, sp(5)]

    t_meta = Table([[
        Paragraph("<b>Scenario:</b> CloudCart Express", ps("m1", size=8.3)),
        Paragraph("<b>Region:</b> us-east-1", ps("m2", size=8.3)),
        Paragraph("<b>Format:</b> Single-File main.tf", ps("m3", size=8.3)),
        Paragraph("<b>Duration:</b> 5 Hours (300 Mins)", ps("m4", size=8.3)),
        Paragraph("<b>Points:</b> 500 Pts", ps("m5", font="SGB", size=8.5, color="#0284C7", align=TA_RIGHT))
    ]], colWidths=[pw*0.25, pw*0.15, pw*0.22, pw*0.23, pw*0.15])
    t_meta.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),HexColor(CGRY)), ("GRID",(0,0),(-1,-1),0.4,HexColor("#CBD5E1")), ("TOPPADDING",(0,0),(-1,-1),4), ("BOTTOMPADDING",(0,0),(-1,-1),4), ("LEFTPADDING",(0,0),(-1,-1),5), ("RIGHTPADDING",(0,0),(-1,-1),5)]))
    story += [t_meta, sp(8)]

    # SECTION 1
    story += [
        banner("1. EXECUTIVE SUMMARY & ENTERPRISE SCENARIO", "#0284C7"), sp(5),
        Paragraph("<b>CloudCart Express</b> is a regional logistics and shipment dispatch platform. To accelerate software delivery, engineering requires a 100% automated <b>GitHub Actions CI/CD</b> pipeline coupled with <b>Single-File Terraform</b> infrastructure on AWS. Every <font name='CON'>git push</font> to the <font name='CON'>main</font> branch must automatically run unit tests, build a hardened Docker image, push it to Amazon ECR, and deploy the live web portal to <b>Amazon ECS Fargate</b> backed by <b>Amazon DynamoDB</b>.", S_BODYJ),
        sp(8),
        banner("2. END-TO-END SYSTEM ARCHITECTURE", "#0284C7"), sp(5),
    ]
    if DIAGRAM_PATH.exists():
        story += [RLImage(str(DIAGRAM_PATH), width=pw, height=pw * 0.638), sp(8)]

    # SECTION 3: 10 TASKS
    story += [banner("3. DETAILED EXAM TASKS & SPECIFICATIONS (500 POINTS)", "#0284C7"), sp(6)]

    tasks = [
        ("1", "GitHub Repository Setup, Branching & Secrets Configuration", 45, "Git | GitHub | GitHub Secrets | .gitignore",
         "Initialize a local Git repository, create a remote GitHub repository, and configure encrypted GitHub Secrets for AWS Academy Learner Lab credentials:",
         [["Component", "Required Configuration"],
          ["GitHub Repository", "Private or Public repo named cloudcart-express-2027"],
          ["Branch Strategy", "Default branch: main | Feature branch: feature/ui-v2 (for PR practice)"],
          ["GitHub Secrets", "AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, AWS_SESSION_TOKEN"]],
         ["git init", "git add .", "git commit -m 'feat: initial CloudCart Express codebase'", "git branch -M main", "git remote add origin https://github.com/<USERNAME>/cloudcart-express-2027.git", "git push -u origin main"]),

        ("2", "Terraform Networking: Multi-AZ VPC, Subnets & Internet Gateway", 45, "Terraform (main.tf) | Amazon VPC | Subnets | IGW",
         "Write the networking resources inside <font name='CON'>terraform/main.tf</font> across two Availability Zones:",
         [["Resource", "Required Configuration"],
          ["aws_vpc.main", "CIDR: 10.95.0.0/16 | enable_dns_hostnames: true | enable_dns_support: true"],
          ["aws_subnet.public_1 & 2", "10.95.1.0/24 (us-east-1a) & 10.95.2.0/24 (us-east-1b) | map_public_ip_on_launch: true"],
          ["aws_internet_gateway.igw", "Attached to aws_vpc.main.id | Public Route Table 0.0.0.0/0 -> IGW"]], None),

        ("3", "Terraform Security Groups & Application Load Balancer", 50, "Terraform (main.tf) | Security Groups | ALB | Target Group",
         "Declare least-privilege Security Groups and an internet-facing ALB forwarding HTTP Port 80 to an IP-type Target Group:",
         [["Resource", "Required Configuration"],
          ["aws_security_group.alb & ecs", "ALB SG: Port 80 from 0.0.0.0/0 | ECS SG: Port 8080 strictly from ALB SG"],
          ["aws_lb.main & listener", "Internet-facing ALB on public_1 & public_2 | Listener HTTP 80 -> Target Group"],
          ["aws_lb_target_group.web", "target_type: ip | port: 8080 | health_check path: /health (matcher 200)"]], None),

        ("4", "Terraform Amazon ECR & Amazon DynamoDB Provisioning", 45, "Terraform (main.tf) | Amazon ECR | Amazon DynamoDB",
         "Declare the private container registry and NoSQL shipment database in <font name='CON'>terraform/main.tf</font>:",
         [["Resource", "Required Configuration"],
          ["aws_ecr_repository.web_app", "Name: cloudcart-web-app | scan_on_push: true | MUTABLE tags"],
          ["aws_dynamodb_table.shipments", "Name: cloudcart-shipments | billing_mode: PAY_PER_REQUEST | hash_key: tracking_id (S)"]], None),

        ("5", "Terraform ECS Fargate Cluster, Task Definition & Service", 55, "Terraform (main.tf) | ECS Fargate | CloudWatch Logs | LabRole",
         "Declare the serverless ECS Fargate cluster, Task Definition (512 CPU / 1024 RAM, LabRole), and Service (desired_count = 2):",
         [["Resource", "Required Configuration"],
          ["aws_ecs_cluster.main", "Name: cloudcart-prod-cluster | containerInsights: enabled"],
          ["aws_ecs_task_definition.web_app", "FARGATE | 512/1024 | LabRole | Env: AWS_REGION, DYNAMODB_TABLE"],
          ["aws_ecs_service.web_app", "desired_count: 2 | assign_public_ip: true | Bound to ALB Target Group"]],
         ["cd terraform", "terraform init", "terraform validate", "terraform apply -auto-approve"]),

        ("6", "Terraform CloudWatch MissionControl Dashboard", 40, "Terraform (main.tf) | Amazon CloudWatch Dashboard",
         "Declare <font name='CON'>aws_cloudwatch_dashboard.main</font> named <font name='CON'>CloudCart-MissionControl</font> monitoring ALB RequestCount and ECS CPUUtilization.",
         [["Widget", "Metric"], ["Widget 1", "AWS/ApplicationELB RequestCount"], ["Widget 2", "AWS/ECS CPUUtilization"]], None),

        ("7", "GitHub Actions CI Gate: Flake8 Linting & PyTest Coverage", 55, "GitHub Actions | Flake8 | PyTest (>80% Coverage)",
         "Verify the <font name='CON'>test-and-lint</font> job in <font name='CON'>.github/workflows/deploy.yml</font> runs automatically on push and passes all 4 unit tests:",
         [["CI Step", "Success Criteria"],
          ["Flake8 Linter", "Zero critical syntax errors (E9, F63, F7, F82)"],
          ["PyTest Suite", "4/4 tests pass in tests/test_app.py with >= 80% code coverage"]], None),

        ("8", "GitHub Actions CD: Docker Build, ECR Push & ECS Deployment", 60, "GitHub Actions | Docker | Amazon ECR | ECS Update",
         "Confirm the <font name='CON'>build-and-deploy</font> job logs into ECR, pushes the SHA-tagged image, and triggers <font name='CON'>aws ecs update-service --force-new-deployment</font>.",
         [["CD Step", "Expected Result"],
          ["ECR Login & Push", "Image tagged with github.sha and :latest pushed to cloudcart-web-app"],
          ["ECS Rollout", "ECS Service replaces tasks cleanly with zero downtime"]], None),

        ("9", "Live Full-Stack Web Portal & DynamoDB Persistence Test", 55, "Live Browser UI | Flask API | Amazon DynamoDB",
         "Open <font name='CON'>terraform output live_web_url</font> in your browser, dispatch a new shipment, and verify persistence in DynamoDB:",
         [["Test", "Expected Result"],
          ["Browser Dispatch", "Submitting form creates CC-SHIP-XXXXXX and updates Live Shipments table"],
          ["Automated Probe", "python scripts/test_live_cloudcart.py <ALB_DNS> returns 200 OK & 201 Created"]],
         ["python scripts/test_live_cloudcart.py <ALB_DNS_NAME>"]),

        ("10", "Continuous Delivery Drill: Feature Branch -> PR -> Auto-Deploy", 50, "Git Branching | Pull Request | Auto-Redeploy",
         "Practice real-world GitHub collaboration: create branch <font name='CON'>feature/ui-v2</font>, update <font name='CON'>APP_VERSION</font> to <font name='CON'>2.0.0</font>, push, open a Pull Request, merge to <font name='CON'>main</font>, and verify the live website updates to <font name='CON'>v2.0.0</font>!",
         [["Step", "Verification"],
          ["Branch & PR", "Create feature/ui-v2 -> commit -> push -> Pull Request passes CI"],
          ["Merge & Live Check", "Merge to main -> GitHub Actions deploys v2.0.0 -> Browser shows v2.0.0"]], None)
    ]

    for num, title, pts, svcs, desc, tbl_rows, code in tasks:
        block = [task_header(num, title, pts), svc_badge(svcs), sp(4), Paragraph(desc, S_BODYJ), sp(4)]
        if tbl_rows:
            block += [spec_table(tbl_rows[0], tbl_rows[1:], [0.34, 0.66]), sp(4)]
        if code:
            block += [code_box(code), sp(4)]
        block.append(sp(4))
        story.append(KeepTogether(block[:3]))
        story += block[3:]

    # RUBRIC
    story += [banner("4. DETAILED EVALUATION RUBRIC (500 POINTS)", CGR), sp(5)]
    def rp(txt, bold=False, center=False):
        return Paragraph(txt, ParagraphStyle("rp", fontName=("SGB" if bold else "SG"), fontSize=7.5, leading=10.5, alignment=(TA_CENTER if center else TA_LEFT), leftIndent=2, rightIndent=2))

    rubric = [
        [Paragraph("<b>Criterion</b>", S_SPECH), Paragraph("<b>Full Credit</b>", S_SPECH), Paragraph("<b>Partial (50%)</b>", S_SPECH), Paragraph("<b>No Credit</b>", S_SPECH), Paragraph("<b>Pts</b>", S_SPECH)],
        [rp("T1: GitHub & Secrets", True), rp("Repo created, code pushed, all 3 AWS secrets configured"), rp("Repo pushed but secrets missing"), rp("No GitHub repo"), rp("45", center=True)],
        [rp("T2: Terraform VPC", True), rp("VPC 10.95.0.0/16, 2 public subnets, IGW & routes valid"), rp("VPC up but single AZ"), rp("VPC missing"), rp("45", center=True)],
        [rp("T3: SGs & ALB", True), rp("ALB SG 80, ECS SG 8080 from ALB, /health TG active"), rp("ALB up but ECS SG open to 0.0.0.0/0"), rp("ALB missing"), rp("50", center=True)],
        [rp("T4: ECR & DynamoDB", True), rp("ECR scanOnPush ON & DynamoDB PK tracking_id active"), rp("One resource missing"), rp("Both missing"), rp("45", center=True)],
        [rp("T5: ECS Fargate", True), rp("Cluster, TaskDef (LabRole), Service (2 tasks) InService"), rp("Service up with 1 task"), rp("ECS down"), rp("55", center=True)],
        [rp("T6: CloudWatch Ops", True), rp("CloudCart-MissionControl dashboard with 2 widgets"), rp("1 widget only"), rp("No dashboard"), rp("40", center=True)],
        [rp("T7: Actions CI", True), rp("Flake8 & PyTest (>80% cov) pass on GitHub Actions"), rp("Lint passes, tests skipped"), rp("CI failed"), rp("55", center=True)],
        [rp("T8: Actions CD", True), rp("Docker pushed to ECR & ECS service updated"), rp("ECR push works, ECS not updated"), rp("CD failed"), rp("60", center=True)],
        [rp("T9: Live Web & DB", True), rp("Browser dispatch saves to DynamoDB & probe passes"), rp("Web loads, DB save fails"), rp("Web unreachable"), rp("55", center=True)],
        [rp("T10: PR Auto-Deploy", True), rp("PR merged from feature/ui-v2 & live site shows v2.0.0"), rp("Merged but live version unchanged"), rp("Not done"), rp("50", center=True)],
        [Paragraph("<b>TOTAL</b>", ps("rtot", font="SGB", size=9, color="#FDE047", align=TA_CENTER)), Paragraph("", ps("e1")), Paragraph("", ps("e2")), Paragraph("", ps("e3")), Paragraph("<b>500</b>", ps("r500", font="SGB", size=9.5, color="#FDE047", align=TA_CENTER))]
    ]
    rub_tbl = Table(rubric, colWidths=[pw*0.17, pw*0.33, pw*0.26, pw*0.16, pw*0.08], repeatRows=1)
    rs = TableStyle([("BACKGROUND",(0,0),(-1,0),HexColor(CGR)), ("BACKGROUND",(0,-1),(-1,-1),HexColor(CN)), ("GRID",(0,0),(-1,-1),0.4,HexColor("#94A3B8")), ("VALIGN",(0,0),(-1,-1),"TOP"), ("TOPPADDING",(0,0),(-1,-1),3), ("BOTTOMPADDING",(0,0),(-1,-1),3), ("LEFTPADDING",(0,0),(-1,-1),4), ("RIGHTPADDING",(0,0),(-1,-1),4)])
    for r in range(1, len(rubric)-1):
        if r % 2 == 0:
            rs.add("BACKGROUND", (0, r), (-1, r), HexColor(CGRL))
    rub_tbl.setStyle(rs)
    story += [rub_tbl, sp(8)]

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"PDF built successfully. File size: {os.path.getsize(PDF_OUTPUT)} bytes")

if __name__ == "__main__":
    generate_all_assets()
    generate_diagram()
    build_pdf()
