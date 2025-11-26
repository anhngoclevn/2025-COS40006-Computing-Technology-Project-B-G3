# Swinburne Admission Chatbot

Hệ thống hỗ trợ tuyển sinh đa kênh cho Swinburne Vietnam, kết hợp **chatbot văn bản**, **voice chat với TTS/voice avatar**, và **cổng admin quản trị nội dung tuyển sinh**.

---

## Kiến trúc tổng quan

- `backend-services/`: Flask + Starlette API
  - Quản lý user, vai trò, nội dung tuyển sinh
  - Tích hợp Pinecone, SentenceTransformers, Gemini/Ollama để sinh câu trả lời
  - Dịch vụ Text-to-Speech (Edge TTS) streaming cho voice chat
- `admission-admin-portal/`: Admin portal (React + Vite + Ant Design) để nhập/sửa nội dung tuyển sinh
- `chatbox-js-modules/`: Chat widget (text/voice, avatar 3D) nhúng vào website bất kỳ
- CSDL: PostgreSQL (user & role), MongoDB (hội thoại, admission data), Pinecone (semantic search)

---

## Yêu cầu hệ thống

- Python 3.10+ (khuyến nghị 3.10)
- Node.js 18+
- PostgreSQL, MongoDB
- Pinecone account (hoặc điều chỉnh để chạy cục bộ)
- (Tuỳ chọn) Ollama server nếu muốn thay Gemini
- Edge TTS yêu cầu kết nối internet

---

## Khởi chạy backend

```bash
cd backend-services
python -m venv venv310
venv\Scripts\activate        # Windows
# source venv310/bin/activate   # macOS/Linux
pip install --upgrade pip
pip install -r requirements.txt
```

### Biến môi trường chính

- `SQLALCHEMY_DATABASE_URI` – chuỗi kết nối PostgreSQL
- `MONGO_URI`, `MONGO_DBNAME`
- `JWT_SECRET_KEY`
- `GEMINI_API_KEY` hoặc cấu hình Ollama
- `PINECONE_API_KEY`

Tạo file `.env` trong `backend-services/` (hoặc export env) để tiện quản lý.

### Chạy API

```bash
venv\Scripts\activate
uvicorn main:app --host 0.0.0.0 --port 5000 --reload
```

Mặc định:
- REST endpoints chạy qua Flask (WSGI, mount vào Starlette)
- `/tts` sử dụng streaming audio (audio/mpeg)

---

## Khởi chạy admin portal

```bash
cd admission-admin-portal
npm install
npm run dev   # http://localhost:5173
```

**Environment**: cấu hình API backend trong `src/config.jsx` (hoặc biến môi trường Vite).

Các chức năng chính:
- Quản lý nội dung tuyển sinh (CRUD, lock/unlock, bulk delete)
- Quản lý user, role, thông báo (tuỳ module)

---

## Nhúng chat widget

`chatbox-js-modules/index.html` có thể chạy độc lập hoặc nhúng vào site:

- Nhấn nút 💬 để mở chat
- Nhập thông tin liên hệ → tạo conversation
- Text chat hoặc chuyển sang voice:
  - Voice có toggle VN/EN, tự chuyển khi phát hiện ngôn ngữ người dùng
  - TTS streaming bằng `edge-tts`, avatar 3D điều khiển bằng WebGL + Three.js

Khi nhúng vào trang khác, chú ý chỉnh URL backend `http://127.0.0.1:5000` theo môi trường deploy.

---

## Pinecone & AI workflow

1. Người dùng gửi câu hỏi
2. Backend sinh embedding bằng `SentenceTransformer`
3. Truy vấn Pinecone (category & detail vectors) để lấy ngữ cảnh
4. Dựng prompt (`prompt_utils.build_admission_chat_prompt`), gọi Gemini (hoặc Ollama) tạo câu trả lời
5. Lưu hội thoại vào MongoDB, gửi phản hồi
6. Nếu đang ở voice mode, frontend gọi `/tts` phát âm câu trả lời

Caching:
- `_response_cache`: lưu câu hỏi đã trả lời trong 2 giờ
- `_embedding_cache`: cache embedding cho câu hỏi lặp lại

---

## Bộ phụ trợ khác

- `scripts/seed.py`: nạp dữ liệu mẫu (users, roles, admission data)
- `migrations/`: Alembic migration cho PostgreSQL
- `app/utils/email_utils.py`: tiện ích gửi email
- `app/services/notification_service.py`: thông báo realtime

---

## Docker hóa

- Đã cung cấp `deploy/docker/docker-compose.yml` kèm Dockerfile cho backend & admin portal.
- Sao chép `deploy/docker/env.example` thành `deploy/docker/.env`, chỉnh thông số DB/API keys, sau đó chạy:
  ```bash
  docker compose -f deploy/docker/docker-compose.yml --env-file deploy/docker/.env up -d --build
  ```
- Thư mục `deploy/docker/postgres-init` và `deploy/docker/mongo-init` dùng để đặt backup PostgreSQL/Mongo; dữ liệu sẽ được import tự động khi volume trống.
- Xem thêm hướng dẫn chi tiết trong `deploy/docker/README.md`.

---

## Lộ trình phát triển

- Tối ưu latency chatbot (giảm query Pinecone, tận dụng FAQ)
- Bổ sung Redis/cache bền vững cho câu hỏi phổ biến
- Docker hóa & CI/CD
- Mở rộng mô hình AI (Ollama, Azure OpenAI, v.v.)
- Cải thiện UX voice (progress hiển thị, fallback autoplay)

---

## Giấy phép

Dự án phục vụ mục đích nội bộ Swinburne Vietnam (chưa khai báo license). Cần trao đổi với nhóm pháp lý trước khi công khai/triển khai thương mại.