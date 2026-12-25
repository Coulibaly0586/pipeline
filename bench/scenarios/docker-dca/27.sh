#!/usr/bin/env bash
# Chapitre 27 : un stockage objet compatible S3, un bucket, un objet
source "$(dirname "$0")/lib.sh"

aws() {
  docker run --rm -i --network host -e AWS_ACCESS_KEY_ID=nourri -e AWS_SECRET_ACCESS_KEY=nourri123 \
    -e AWS_DEFAULT_REGION=us-east-1 amazon/aws-cli:2.44.8 --endpoint-url http://localhost:8333 "$@"
}

docker run -d --name s3 -p 8333:8333 chrislusf/seaweedfs:4.59 server -s3 >/dev/null
wait_url http://localhost:8333/
aws s3 mb s3://uploads >/dev/null
echo "Bonjour Nourri" | aws s3 cp - s3://uploads/bonjour.txt >/dev/null
