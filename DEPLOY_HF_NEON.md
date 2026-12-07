# Hướng dẫn triển khai LinguaAI miễn phí lên Hugging Face Spaces + Neon PostgreSQL

Triển khai theo cách này cho bạn **0 USD vĩnh viễn, không cần thẻ ngân hàng**, cấu hình miễn phí **2 vCPU / 16 GB RAM**, tự có **HTTPS + WebSocket (`wss://`)** để bật Micro luyện nói ngay trên **điện thoại Android / iPhone**, và đồng bộ toàn bộ tiến độ học (**12.407 từ HSK 1–9 + 5 bộ chuyên đề, 22 bài lộ trình, 13 bài nghe, 11 bài đọc, 80 chữ Hán, 12 đề thi thử**) vĩnh viễn qua **Neon PostgreSQL**.

---

## Bước 1: Tạo Database miễn phí trên Neon PostgreSQL (2 phút)

1. Truy cập https://neon.tech -> bấm **Sign Up** -> chọn đăng nhập nhanh bằng tài khoản **GitHub** (không cần thẻ ngân hàng).
2. Bấm **Create a project**:
   - **Project name:** `linguaai`
   - **Postgres version:** giữ mặc định (16 hoặc 17)
   - **Region:** chọn **Asia Pacific (Singapore) – `aws-ap-southeast-1`** để truy cập từ Việt Nam nhanh nhất.
   - Bấm **Create project**.
3. Tại màn hình Project Dashboard, bấm nút **Connect**:
   - Chọn **Pooled connection** (mặc định có `-pooler` trong tên máy chủ — code đã xử lý sẵn tương thích PgBouncer).
   - Copy chuỗi kết nối có dạng:
     `postgresql://neondb_owner:npg_xxxx@ep-...-pooler.ap-southeast-1.aws.neon.tech/neondb?sslmode=require`
   - *(Mẹo: Kể cả bạn có lỡ copy luôn chữ `psql '...'` ở đầu, LinguaAI vẫn tự lọc sạch và tự bật SSL chuẩn `asyncpg`.)*

---

## Bước 2: Tạo Space miễn phí trên Hugging Face (2 phút)

1. Truy cập https://huggingface.co -> đăng nhập (hoặc đăng ký miễn phí không cần thẻ).
2. Bấm biểu tượng **+ New** ở góc trên bên phải -> chọn **Space**:
   - **Space name:** đặt tên ngắn gọn, ví dụ `linguaai`
   - **License:** chọn `mit`
   - **Select the Space SDK:** chọn **Docker** -> chọn template **Blank**
   - **Space hardware:** giữ nguyên **CPU basic · 2 vCPU · 16 GB · FREE**
   - **Visibility:** chọn **Public** (gói miễn phí)
   - Bấm **Create Space**.

---

## Bước 3: Dán biến môi trường (Secrets) trên Hugging Face Space

Trong trang Space vừa tạo, vào tab **Settings** -> kéo xuống mục **Variables and secrets** -> bấm **New secret** để thêm lần lượt:

| Tên Secret | Giá trị | Bắt buộc? |
| :--- | :--- | :--- |
| `DATABASE_URL` | Dán chuỗi kết nối PostgreSQL từ **Bước 1 (Neon)** | **Bắt buộc** (để lưu tiến độ vĩnh viễn) |
| `JWT_SECRET_KEY` | Tự gõ 1 chuỗi ngẫu nhiên dài 30+ ký tự (VD: `LinguaAI_Secret_2026_MyPrivateKey9876`) | **Khuyên đặt** |
| `DISABLE_DEMO_AUTO_LOGIN` | `true` *(chỉ thêm SAU KHI bạn đã tạo tài khoản cá nhân ở Bước 5)* | Tùy chọn bảo mật |
| `GEMINI_API_KEY` | Khóa Google Gemini (nếu muốn Gia sư AI hội thoại mở bằng LLM) | Tùy chọn |
| `OPENAI_API_KEY` | Hoặc khóa OpenAI + thêm `LLM_PROVIDER=openai` | Tùy chọn |

---

## Bước 4: Đẩy mã nguồn lên Hugging Face Space

Thư mục đóng gói siêu nhẹ (chỉ **~3 MB** nhờ nén gzip kho từ vựng `12.407 từ`, **không chứa file `.exe`, `.db`, `.venv`, `node_modules`** nên push trực tiếp GitHub / Hugging Face không cần Git LFS) đã được đồng bộ sẵn lên GitHub `https://github.com/phujohncena-hash/lingua-ai` và lưu tại:
`c:\Users\abcxyz\Downloads\web_chinese\lingua-ai\deploy\hf_space`

*(Mỗi khi bạn sửa code sau này, chỉ cần chạy lại `.\apps\api\.venv\Scripts\python.exe .\prepare_hf_space.py` để làm mới thư mục này.)*

### Cách A – Đẩy nhanh bằng Git (khuyên dùng, mất ~20 giây)
1. Vào https://huggingface.co/settings/tokens -> **Create new token** -> chọn quyền **Write** -> copy token (dạng `hf_xxxx...`).
2. Mở PowerShell và chạy 5 dòng lệnh sau (thay `<TEN_HF>` bằng username Hugging Face của bạn, `<TEN_SPACE>` bằng `linguaai`):

```powershell
cd "c:\Users\abcxyz\Downloads\web_chinese\lingua-ai\deploy\hf_space"
git init
git checkout -b main
git add .
git commit -m "Deploy LinguaAI to Hugging Face Spaces"
git remote add origin https://huggingface.co/spaces/<TEN_HF>/<TEN_SPACE>
git push -f origin main
```

3. Khi Git hỏi tài khoản đăng nhập:
   - **Username:** nhập `<TEN_HF>`
   - **Password:** dán **Token `hf_xxxx...`** (không phải mật khẩu đăng nhập web).
4. Quay lại tab **App** trên Hugging Face Space -> chờ khoảng **2–4 phút** cho hệ thống tự build Docker lần đầu (stage Next.js + stage Python). Khi thấy trạng thái chuyển sang **Running** là xong!

### Cách B – Upload trực tiếp trên web (nếu không muốn dùng lệnh Git)
1. Vào tab **Files** trong Space -> bấm **+ Contribute** -> **Upload files**.
2. Kéo thả toàn bộ các tệp và thư mục bên trong `deploy\hf_space\` vào và bấm **Commit changes to main**.

---

## Bước 5: Mở dùng trên Điện thoại như ứng dụng thật (PWA)

1. Lấy **link trực tiếp** của Space có dạng:
   `https://<TEN_HF>-<TEN_SPACE>.hf.space`
   *(Ví dụ: nếu Space là `huggingface.co/spaces/phujohncena/linguaai`, link trực tiếp là `https://phujohncena-linguaai.hf.space` — mở link trực tiếp này trên điện thoại sẽ toàn màn hình, nhanh và mượt hơn mở trong khung Hugging Face.)*
2. **Cài ra màn hình chính điện thoại:**
   - **Android (Chrome):** Mở link trực tiếp -> bấm dấu **3 chấm (⋮)** góc trên phải -> **Thêm vào màn hình chính (Install app / Add to Home screen)**.
   - **iPhone (Safari):** Mở link trực tiếp bằng **Safari** -> bấm nút **Chia sẻ (ô vuông có mũi tên lên)** -> **Thêm vào Màn hình chính (Add to Home Screen)**.
3. **Bật Micro luyện nói:** Khi vào mục **Luyện nói** lần đầu trên điện thoại và bấm nút Micro, trình duyệt sẽ hỏi quyền Micro -> chọn **Cho phép (Allow)**. Vì link có sẵn HTTPS nên Micro và phát âm đều hoạt động trơn tru.

---

## Bước 6: Tạo tài khoản cá nhân để giữ riêng tiến độ học (Khuyên làm)

Vì Space miễn phí có đường link công khai:
1. Sau khi web chạy, bấm vào biểu tượng **Cài đặt (⚙)** hoặc **Thêm -> Tài khoản** -> chuyển sang trang `/login/` -> bấm tab **Đăng ký** để tạo tài khoản email + mật khẩu riêng của bạn.
2. Đăng nhập cùng tài khoản đó trên cả điện thoại và máy tính -> mọi thẻ từ FSRS, điểm thi và bài học đều đồng bộ qua **Neon PostgreSQL**.
3. *(Tùy chọn)* Nếu muốn khóa tài khoản demo công khai, vào **Settings -> Secrets** trên Hugging Face Space, thêm Secret `DISABLE_DEMO_AUTO_LOGIN` = `true` -> từ lúc đó ai không có mật khẩu sẽ tự chuyển về trang `/login/`.

---

## Câu hỏi thường gặp
- **Space có bị ngủ không?** Sau **48 giờ liên tục** không ai truy cập Space mới ngủ (tức là nếu bạn vào học mỗi ngày 1 lần thì gần như **thức 24/7**). Nếu lỡ ngủ sau hơn 2 ngày, bấm mở link chờ ~20–30 giây là tự dậy và toàn bộ dữ liệu trên Neon vẫn còn nguyên 100%.
- **Sau này muốn chuyển sang Render hoặc Northflank thì sao?** Chỉ cần đẩy repo gốc (có sẵn `Dockerfile`) lên Render/Northflank và dán **đúng chuỗi `DATABASE_URL` của Neon** — toàn bộ dữ liệu học được mang sang ngay lập tức mà không mất một từ vựng nào!
