# The assignment explicitly requires MySQL 5.7 (amd64 only).
FROM mysql:5.7@sha256:4bc6bc963e6d8443453676cae56536f4b8156d78bae03c0145cbe47c2aad73bb

COPY tp.cnf /etc/mysql/conf.d/tp.cnf

HEALTHCHECK --interval=5s --timeout=5s --start-period=30s --retries=60 \
  CMD MYSQL_PWD="$MYSQL_PASSWORD" mysql --protocol=TCP --host=127.0.0.1 --user="$MYSQL_USER" "$MYSQL_DATABASE" --batch --skip-column-names --execute='SELECT 1' || exit 1
