"""Domain tags exposed by this addon — one entry per `domain:*` value its commands use."""

from __future__ import annotations


class DomainTag:
    """Functional domain this addon's commands touch."""

    CONFIG = "domain:config"
    DB = "domain:db"
    DB_CLICKHOUSE = "domain:db-clickhouse"
    DB_ELASTICSEARCH = "domain:db-elasticsearch"
    DB_MONGO = "domain:db-mongo"
    DB_MYSQL = "domain:db-mysql"
    DB_NEO4J = "domain:db-neo4j"
    DB_POSTGRES = "domain:db-postgres"
    DB_REDIS = "domain:db-redis"
    DB_SQLSERVER = "domain:db-sqlserver"
    SERVICE = "domain:service"
