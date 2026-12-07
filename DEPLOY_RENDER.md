# Triển khai LinguaAI lên GitHub (`phujohncena-hash`) & Render

Dự án đã được đóng gói gọn theo mô hình **1 Container duy nhất (`Dockerfile` + `render.yaml`)**: FastAPI phục vụ cả API (`/api/v1/*`), `/api/tts` lẫn giao diện Next.js static export trên cùng 1 cổng — triển khai miễn phí trên **Render Free Tier** chỉ mất vài phút.

---

## Bước 1: Đẩy code lên GitHub (`phujohncena-hash/lingua-ai`)
Remote `origin` đã được trỏ sẵn tới `https://github.com/phujohncena-hash/lingua-ai.git` và đồng bộ lịch sử nhánh `main` (không cần `--force`).
Mở PowerShell tại thư mục `lingua-ai` và chạy:
```powershell
git push -u origin main
```
*(Nếu bạn muốn đẩy sang một repository mới khác, hãy tạo repo trống trên https://github.com/new rồi đổi remote bằng `git remote set-url origin https://github.com/phujohncena-hash/<ten-repo>.git` trước khi push.)*

---

## Bước 2: Triển khai 1-Click trên Render (Blueprint)
1. Đăng nhập https://dashboard.render.com bằng tài khoản GitHub **`phujohncena-hash`**.
2. Chọn **New +** → **Blueprint**.
3. Chọn repository **`phujohncena-hash/lingua-ai`** → Render sẽ tự đọc file [`render.yaml`](./render.yaml).
4. Nhấn **Apply** để Render tự động build Docker và triển khai!
   - Hệ thống tự chạy ngay **không bắt buộc điền API key hay Database ngoài** (dùng SQLite tích hợp + 48 bài lộ trình HSK + 12.400+ từ vựng).
   - Sau khi build xong (~3–5 phút), truy cập URL dạng `https://lingua-ai-xxxx.onrender.com`.

---

## Bước 3 (Khuyên dùng): Gắn Database miễn phí để giữ tiến độ học lâu dài
Trên gói **Render Free**, ổ đĩa tạm sẽ reset mỗi khi container ngủ đông hoặc deploy lại. Để giữ mãi **chuỗi ngày học (Streak), tiến độ 12 Chặng & Flashcard FSRS**:
1. Tạo 1 database PostgreSQL miễn phí tại **Neon** (https://neon.tech) hoặc **Supabase**.
2. Copy chuỗi **Connection String** (`postgresql://...`).
3. Vào **Render Dashboard → Service `lingua-ai` → Environment**, dán vào biến `DATABASE_URL` rồi bấm **Save Changes** (tự động redeploy).
4. *(Tùy chọn)* Dán khóa Google AI Studio vào `GEMINI_API_KEY` nếu muốn bật hội thoại AI nâng cao bằng Gemini.

---

## Tài khoản đăng nhập nhanh
- Nhấn nút **1-Click Demo Login** ngay trên trang đăng nhập (hoặc `learner@lingua.ai` / `LinguaAI@2026`).
- Bạn cũng có thể đăng ký tài khoản cá nhân mới ngay trên màn hình Đăng nhập.
