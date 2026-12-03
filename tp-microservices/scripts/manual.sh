#!/usr/bin/env bash
# Exercise 2.1: Dockerfiles, docker network, docker volume, docker run.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
if [[ -f "$ROOT/.env" ]]; then
  set -a
  source "$ROOT/.env"
  set +a
fi
: "${MYSQL_ROOT_PASSWORD:=local-root-demo}"
: "${MYSQL_DATABASE:=wordpress}"
: "${MYSQL_USER:=wordpress}"
: "${WORDPRESS_DB_PASSWORD:=local-wordpress-demo}"
: "${MANUAL_WORDPRESS_PORT:=8082}"

wait_healthy() {
  local name="$1" state
  for ((attempt=0; attempt<120; attempt++)); do
    state="$(docker inspect --format '{{.State.Status}}:{{if .State.Health}}{{.State.Health.Status}}{{end}}' "$name")"
    if [[ "$state" == 'running:healthy' ]]; then return 0; fi
    if [[ "$state" == exited:* || "$state" == dead:* || "$state" == *:unhealthy ]]; then
      docker logs --tail 40 "$name"
      return 1
    fi
    sleep 2
  done
  echo "Timed out waiting for $name" >&2
  return 1
}

case "${1:-up}" in
  up)
    docker build --platform linux/amd64 -t tp-ms-mysql:5.7 "$ROOT/wordpress/mysql"
    docker build -t tp-ms-wordpress:6.8.3 "$ROOT/wordpress/wordpress"
    docker network inspect tp-ms-manual >/dev/null 2>&1 || docker network create tp-ms-manual
    docker volume create tp-ms-manual-mysql >/dev/null
    docker volume create tp-ms-manual-wordpress >/dev/null
    if docker container inspect tp-ms-manual-mysql >/dev/null 2>&1; then
      docker start tp-ms-manual-mysql >/dev/null
    else
      docker run -d --name tp-ms-manual-mysql --platform linux/amd64 \
        --network tp-ms-manual --network-alias mysql --restart unless-stopped \
        -e MYSQL_ROOT_PASSWORD="$MYSQL_ROOT_PASSWORD" -e MYSQL_DATABASE="$MYSQL_DATABASE" \
        -e MYSQL_USER="$MYSQL_USER" -e MYSQL_PASSWORD="$WORDPRESS_DB_PASSWORD" \
        -v tp-ms-manual-mysql:/var/lib/mysql tp-ms-mysql:5.7
    fi
    wait_healthy tp-ms-manual-mysql
    if docker container inspect tp-ms-manual-wordpress >/dev/null 2>&1; then
      docker start tp-ms-manual-wordpress >/dev/null
    else
      docker run -d --name tp-ms-manual-wordpress \
        --network tp-ms-manual --restart unless-stopped \
        -p "127.0.0.1:$MANUAL_WORDPRESS_PORT:80" \
        -e WORDPRESS_DB_HOST=mysql:3306 -e WORDPRESS_DB_NAME="$MYSQL_DATABASE" \
        -e WORDPRESS_DB_USER="$MYSQL_USER" -e WORDPRESS_DB_PASSWORD="$WORDPRESS_DB_PASSWORD" \
        -v tp-ms-manual-wordpress:/var/www/html tp-ms-wordpress:6.8.3
    fi
    wait_healthy tp-ms-manual-wordpress
    echo "WordPress installation: http://127.0.0.1:$MANUAL_WORDPRESS_PORT/wp-admin/install.php"
    ;;
  down)
    for name in tp-ms-manual-wordpress tp-ms-manual-mysql; do
      if docker container inspect "$name" >/dev/null 2>&1; then
        docker stop "$name" >/dev/null
        docker rm "$name" >/dev/null
      fi
    done
    if docker network inspect tp-ms-manual >/dev/null 2>&1; then
      docker network rm tp-ms-manual >/dev/null
    fi
    echo 'Manual containers removed; both data volumes preserved.'
    ;;
  *) echo 'Usage: bash scripts/manual.sh [up|down]' >&2; exit 2 ;;
esac
