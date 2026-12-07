# LinguaAI – Học Tiếng Trung HSK theo Lộ trình & Tiếng Anh Song ngữ

**LinguaAI** là nền tảng học ngoại ngữ theo **Lộ trình từng ngày (Guided Roadmap)** tích hợp kiểm tra định kỳ sau mỗi chặng, Flashcard FSRS 12.400+ từ vựng, luyện 4 kỹ năng và phòng thi thử HSK / IELTS / TOEIC.

## Tính năng nổi bật
- **Lộ trình Tiếng Trung 12 Chặng – 48 Bài (Chuẩn HSK Standard Course 1–4 & HSK 3.0):**
  - Chu kỳ tạo động lực cố định: **3 bài học chuyên đề → 1 Bài Kiểm Tra Chặng** (đạt `>= 80%` để mở khóa chặng mới & nhận XP).
  - Trang chủ **Hôm nay** hiển thị bài học hôm nay, tiến độ 4 bước của chặng, đếm ngược tới bài kiểm tra và 3 **Nhiệm vụ hôm nay**.
  - Chế độ chuyển đổi linh hoạt giữa **Khóa tuần tự theo kiểm tra** và **Mở khóa học tự do**.
- **Kho 12.400+ từ vựng HSK 1–9 (đối chiếu HSK 2.0 & 3.0):** Pinyin, âm Hán-Việt, mẹo nhớ nét chữ, Flashcard 20 từ, bài tập điền câu & thuật toán ôn tập giãn cách FSRS v4.5.
- **Luyện 4 kỹ năng & Phòng thi thử:** Nghe chép chính tả, Đọc hiểu chạm từ tra nghĩa, Viết & Tập nét chữ Hán, Luyện nói AI & Đề thi thử HSK 1–6 / HSK 3.0 / HSKK / TOEIC / IELTS.

## Chạy nhanh trên máy (Windows)
- Chạy [`start.bat`](./start.bat) để khởi động Backend FastAPI (`http://localhost:8000`) và Frontend Next.js (`http://localhost:3000`).
- Chạy [`stop.bat`](./stop.bat) để dừng dịch vụ.
- Chạy [`verify_all.bat`](./verify_all.bat) để chạy kiểm thử E2E & kiểm tra biên dịch TypeScript.

## Triển khai lên Render
Xem hướng dẫn từng bước tại **[`DEPLOY_RENDER.md`](./DEPLOY_RENDER.md)** (đã cấu hình sẵn [`Dockerfile`](./Dockerfile) và [`render.yaml`](./render.yaml) cho Render Free Tier).

## Cấu trúc dự án
```text
lingua-ai/
├── Dockerfile               # Single-container build cho Render (Next.js static + FastAPI)
├── render.yaml              # Render Blueprint 1-click deploy
├── DEPLOY_RENDER.md         # Hướng dẫn đẩy GitHub & deploy Render
├── apps/
│   ├── api/                 # FastAPI, Async SQLAlchemy 2.0, HSK 48-lesson roadmap & 12,400+ vocab
│   └── web/                 # Next.js 14 (App Router), TypeScript Strict, Tailwind CSS
├── start.bat / stop.bat     # Script khởi chạy nhanh local trên Windows
└── verify_all.bat           # Kiểm thử E2E toàn diện + TypeScript check
```
