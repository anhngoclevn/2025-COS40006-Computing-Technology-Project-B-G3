#!/usr/bin/env bash
set -euo pipefail

DUMP_ARCHIVE="/docker-entrypoint-initdb.d/mongo.dump.archive"
DUMP_DIR="/docker-entrypoint-initdb.d/mongo-dump"

if [ -f "$DUMP_ARCHIVE" ]; then
  echo ">> Restoring MongoDB from archive"
  mongorestore \
    --username "$MONGO_INITDB_ROOT_USERNAME" \
    --password "$MONGO_INITDB_ROOT_PASSWORD" \
    --authenticationDatabase admin \
    --db "$MONGO_DBNAME" \
    --archive="$DUMP_ARCHIVE" \
    --gzip
elif [ -d "$DUMP_DIR" ]; then
  echo ">> Restoring MongoDB from dump directory"
  mongorestore \
    --username "$MONGO_INITDB_ROOT_USERNAME" \
    --password "$MONGO_INITDB_ROOT_PASSWORD" \
    --authenticationDatabase admin \
    --db "$MONGO_DBNAME" \
    "$DUMP_DIR"
else
  echo ">> No Mongo dump provided. Skipping restore step."
fi

