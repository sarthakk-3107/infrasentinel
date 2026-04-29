resource "aws_instance" "web_server" {
  ami           = "ami-0c55b159cbfafe1f0"
  instance_type = "m5.4xlarge"
  tags          = "Production"
}

resource "aws_instance" "worker" {
  ami           = "ami-0c55b159cbfafe1f0"
  instance_type = "t3.small"
  tags          = "Worker"
}

resource "aws_s3_bucket" "data_lake" {
  bucket = "company-data-lake-prod"
  acl    = "public-read"
}

resource "aws_db_instance" "main_db" {
  identifier        = "main-db"
  engine            = "postgres"
  instance_class    = "db.m5.large"
  allocated_storage = 100
  multi_az          = "false"
}

resource "aws_security_group" "web_sg" {
  name        = "web-sg"
  description = "Allow web traffic"
  ingress     = "0.0.0.0/0"
}

resource "aws_lambda_function" "processor" {
  function_name = "data-processor"
  runtime       = "python3.11"
  handler       = "main.handler"
}
