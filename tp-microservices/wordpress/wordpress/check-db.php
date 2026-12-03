<?php
// Check the application user, schema and HTTP server, even before WP is installed.
mysqli_report(MYSQLI_REPORT_ERROR | MYSQLI_REPORT_STRICT);
try {
    $host = getenv('WORDPRESS_DB_HOST') ?: 'mysql:3306';
    [$hostname, $port] = array_pad(explode(':', $host, 2), 2, '3306');
    $db = new mysqli($hostname, getenv('WORDPRESS_DB_USER'),
        getenv('WORDPRESS_DB_PASSWORD'), getenv('WORDPRESS_DB_NAME'), (int)$port);
    if ($db->query('SELECT 1')->fetch_row()[0] != 1) {
        throw new RuntimeException('Database query failed');
    }
    $context = stream_context_create(['http' => ['timeout' => 3]]);
    $page = file_get_contents('http://127.0.0.1/wp-admin/install.php', false, $context);
    if ($page === false || strlen($page) < 100) {
        throw new RuntimeException('WordPress HTTP check failed');
    }
    $db->close();
} catch (Throwable $error) {
    fwrite(STDERR, "WordPress/database health check failed\n");
    exit(1);
}
