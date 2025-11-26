Đặt file backup PostgreSQL (ví dụ `backup.sql` hoặc `backup.sql.gz`) vào thư mục này trước khi chạy `docker compose up`.

Postgres image sẽ tự động chạy tất cả các file `.sql`, `.sql.gz`, `.sh` trong thư mục khi database trống. Nếu bạn đã mount volume với dữ liệu sẵn có, các file này sẽ bị bỏ qua.

