FROM alpine:3.22
RUN apk add --no-cache git git-daemon
CMD ["sh", "-c", "[ -d /srv/git/memo.git ] || git init -q --bare -b main /srv/git/memo.git; exec git daemon --reuseaddr --base-path=/srv/git --export-all --enable=receive-pack /srv/git"]
