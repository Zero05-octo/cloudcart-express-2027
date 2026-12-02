output "live_web_url" {
  value = "http://${aws_lb.main.dns_name}"
}
output "ecr_repository_url" {
  value = aws_ecr_repository.web_app.repository_url
}
output "dynamodb_table_name" {
  value = aws_dynamodb_table.shipments.name
}
