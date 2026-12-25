---
title: Lancer un stockage objet et y déposer un fichier
points: 40
checks:
  - name: "Le serveur de stockage objet s3 tourne"
    run: |-
      docker inspect -f '{{.State.Running}}' s3
    expect:
      equals: "true"
  - name: "Le bucket uploads contient bonjour.txt (vu par l'API S3)"
    run: |-
      docker run --rm --network host -e AWS_ACCESS_KEY_ID=nourri -e AWS_SECRET_ACCESS_KEY=nourri123 \
        -e AWS_DEFAULT_REGION=us-east-1 amazon/aws-cli:2.44.8 \
        --endpoint-url http://localhost:8333 s3 ls s3://uploads/
    expect:
      exit_code: 0
      contains: "bonjour.txt"
hints:
  - "--endpoint-url dit à l'outil aws de parler à TON serveur au lieu d'Amazon."
  - "Les identifiants sont obligatoires pour l'outil aws, même si ce serveur de formation ne les vérifie pas."
---

On utilise **SeaweedFS**, un stockage objet libre compatible S3, et l'outil officiel **`aws`** pour lui parler. Les versions sont épinglées.

```bash
docker run -d --name s3 -p 8333:8333 chrislusf/seaweedfs:4.59 server -s3
```

Pour ne pas retaper les options à chaque commande, un alias :

```bash
alias aws='docker run --rm -i --network host -e AWS_ACCESS_KEY_ID=nourri -e AWS_SECRET_ACCESS_KEY=nourri123 -e AWS_DEFAULT_REGION=us-east-1 amazon/aws-cli:2.44.8 --endpoint-url http://localhost:8333'

aws s3 mb s3://uploads                                  # créer un bucket
echo "Bonjour Nourri" | aws s3 cp - s3://uploads/bonjour.txt   # y déposer un objet
aws s3 ls s3://uploads/
```

> Pourquoi pas MinIO, comme dans beaucoup de tutoriels ? Son image Docker publique n'est plus distribuée. L'API S3, elle, est la même partout : ce que tu apprends ici fonctionne avec AWS, Scaleway, OVH ou un serveur interne.
