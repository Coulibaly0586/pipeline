#!/bin/sh
id -un > /dev/null 2>&1 || echo "eleve:x:$(id -u):$(id -g)::/tmp:/bin/sh" >> /etc/passwd
exec "$@"
