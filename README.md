---
title: LinguaAI - Gia sư Tiếng Trung HSK & Tiếng Anh
emoji: 🗣️
colorFrom: green
colorTo: blue
sdk: docker
app_port: 7860
pinned: false
short_description: Gia sư AI luyện nói, 12.407 từ HSK 1-9 & Thành ngữ/BCT, 22 bài lộ trình & 12 đề thi
---

# LinguaAI – Gia sư Tiếng Trung (HSK 1–9, Thành ngữ, BCT) & Tiếng Anh (IELTS/TOEIC)

Ứng dụng học ngoại ngữ đa thiết bị (Máy tính & Điện thoại / PWA), đóng gói siêu nhẹ (~3 MB, nén gzip kho 12.407 từ vựng HSK 1–9 & chuyên đề) trong 1 Docker Container (FastAPI + WebSocket + Next.js Static Export) và lưu tiến độ vĩnh viễn trên **Neon PostgreSQL**.

## Cấu hình Secrets trong Hugging Face Space (Settings → Variables and secrets)
- `DATABASE_URL` *(khuyên dùng)*: Chuỗi kết nối PostgreSQL từ **Neon** (`postgresql://...neon.tech/neondb?sslmode=require`).
- `JWT_SECRET_KEY`: Một chuỗi bí mật ngẫu nhiên dài bất kỳ (ví dụ 32 ký tự).
- `DISABLE_DEMO_AUTO_LOGIN` *(tùy chọn)*: Đặt `true` nếu bạn muốn bắt buộc đăng nhập bằng tài khoản riêng của bạn.
- `GEMINI_API_KEY` hoặc `OPENAI_API_KEY` *(tùy chọn)*: Điền thêm nếu muốn Gia sư AI hội thoại tự do bằng LLM.
