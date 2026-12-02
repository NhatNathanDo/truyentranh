# Tủ Truyện Ngôn Tình (Next.js App Router + Vercel)

Web đọc truyện chữ tiếng Việt xây dựng bằng **Next.js App Router**, hỗ trợ nhiều bộ truyện, tự động lưu chương đang đọc dở (`localStorage`) và tối ưu cho cả điện thoại lẫn máy tính.

## Bộ truyện hiện có
- **Gửi Em Một Bức Thư Tình** (*港岛情书* — Lý Mộ Tịch): Đủ **100/100 phần** (Văn án + 99 chương & ngoại truyện), đã dịch tiếng Việt tại `public/data/novels/gui-em-mot-buc-thu-tinh/`.

## Cấu trúc dự án
- `src/app/page.tsx`: Trang chủ tủ truyện (tìm kiếm truyện, nút **Đọc tiếp** theo tiến độ đã lưu).
- `src/app/novel/[slug]/page.tsx`: Trang thông tin truyện & mục lục đầy đủ (đánh dấu chương đã đọc / đang đọc).
- `src/app/novel/[slug]/[chapter]/page.tsx`: Trình đọc truyện (3 nền *Giấy ấm / Sáng / Ban đêm*, đổi cỡ chữ, đổi font *Serif/Sans*, mục lục trượt ngang, phím `←`/`→`).
- `public/data/novels.json`: Danh sách các bộ truyện hiển thị trên trang chủ.
- `public/data/novels/<slug>/`: Dữ liệu từng bộ (`index.json` và `chapters/0.json`..`N.json`).

## Chạy local (cần Node.js >= 18)
```powershell
npm install
npm run dev
```

## Deploy lên Vercel
1. Commit toàn bộ thư mục lên GitHub (lưu ý `data/` chứa bản thô tiếng Trung đã được bỏ qua trong `.gitignore`, chỉ đẩy `public/data/` và `src/`).
2. Vào [vercel.com](https://vercel.com) → **Add New Project** → chọn repo GitHub → **Deploy** (Vercel tự nhận Next.js).

## Nâng cấp bản dịch văn phong ngôn tình bằng Gemini (tùy chọn)
```powershell
& "C:\Users\nhat.do\AppData\Local\Programs\Python\Python313\python.exe" translate_novel.py --gemini-key "YOUR_GEMINI_API_KEY"
```
