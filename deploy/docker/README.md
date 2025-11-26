## Triển khai Docker

### 1. Chuẩn bị biến môi trường
- Sao chép `deploy/docker/env.example` thành `deploy/docker/.env`
- Thay đổi các giá trị cần thiết (password, API keys, domain public, v.v.)

### 2. Chuẩn bị dữ liệu PostgreSQL
- Tạo file backup từ môi trường hiện tại:
  - `pg_dump -U <user> -d <db> > backup.sql`
  - hoặc `pg_dumpall > backup.sql`
- Đặt file `backup.sql` (hoặc `.sql.gz`) vào `deploy/docker/postgres-init/`
- Lần đầu khởi động container (khi volume trống) Postgres sẽ tự import file này.
- Nếu muốn cập nhật dữ liệu vào volume đã có, chạy `docker compose exec postgres psql -U <user> -d <db> -f /backup/backup.sql` với bind mount phù hợp.

### 3. Chuẩn bị dữ liệu MongoDB
- Tạo backup:
  - `mongodump --uri "<uri>" --archive=mongo.dump.archive --gzip`
  - hoặc `mongodump --uri "<uri>" --out mongo-dump`
- Đặt file `mongo.dump.archive` hoặc thư mục `mongo-dump` vào `deploy/docker/mongo-init/`
- Script `restore.sh` sẽ tự chạy khi volume trống; để import lại về sau, dùng:
  - `docker compose exec mongo mongorestore --username ... --authenticationDatabase admin ...`

### 4. Khởi chạy
```bash
cd <repo-root>
docker compose -f deploy/docker/docker-compose.yml --env-file deploy/docker/.env up -d --build
```

### 5. Kiểm tra
- Backend: `http://localhost:5000`
- Admin portal: `http://localhost:8080`
- Postgres: `localhost:5432`
- Mongo: `localhost:27017`

### 6. Ghi chú
- `RUN_DB_MIGRATIONS=true` sẽ chạy `flask db upgrade` mỗi lần container backend start.
- Đặt `RUN_DB_SEED=true` nếu muốn chạy `scripts/seed.py`.
- Volumes `postgres_data` và `mongo_data` giữ dữ liệu bền vững; xoá volume nếu muốn import lại từ đầu.

