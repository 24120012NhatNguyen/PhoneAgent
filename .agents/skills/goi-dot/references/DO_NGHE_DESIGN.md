# Đồ nghề thiết kế cho sáu con của Dot

S1 dựng ở vòng V0, một lần, cả nhóm dùng chung trong `_trao-doi/cong-cu/`. Ghi tên, phiên bản, mã băm vào `_trao-doi/CAI_THEM.md`. Cái nào cài không được sau ba cách thì ghi lại rồi dùng đường dự phòng, **không dừng cả nhóm**.

## MCP: nối được thì nối

Nền tảng cho gắn MCP thì khai theo khuôn dưới, ghim phiên bản lúc cài. Không cho gắn thì mọi thứ đều có đường dòng lệnh tương đương ở bảng sau. Chưa ai xác nhận Dot gắn được MCP: thử một lần, ghi kết quả thật.

```json
{
  "mcpServers": {
    "trinh-duyet": { "command": "npx", "args": ["-y", "@playwright/mcp@<phiên bản đã ghim>", "--headless", "--viewport-size=412,915"] },
    "tai-lieu": { "command": "npx", "args": ["-y", "@upstash/context7-mcp@<phiên bản đã ghim>"] }
  }
}
```

Không gắn MCP nào đòi tài khoản, thẻ, hay gửi hình của dự án ra dịch vụ ngoài. Đọc mã script cài trước khi chạy.

## Bộ dòng lệnh

| Để làm gì | Dùng | Ghi chú |
|---|---|---|
| Chụp, quay, bấm thử mẫu | Playwright + Chromium, viết `chup.py`: nhận trang, ra ảnh ở 412 × 915 hai mật độ điểm, sáng và tối, chữ 100% và 200%, giảm chuyển động | Quay clip bằng `recordVideo`, đổi sang `.webp` bằng `ffmpeg` |
| Đo khung hình của mẫu | `do_khung.py`: chạy cử chỉ mẫu, lấy `requestAnimationFrame` và Performance trace, in khung trễ, bộ nhớ | Giảm tốc CPU 4 lần cho giống máy tầm trung |
| Bày bảng so mù | `bay_mu.py`: nhận thư mục ảnh, đưa về cùng khung máy, che tên, xáo theo hạt giống, cất đáp án riêng | V0c commit bản chung |
| Tiếp cận | `axe-core` cho mẫu web, script tính tương phản WCAG và APCA trên điểm ảnh thật | |
| Đọc kho ứng dụng | Gói đọc trang công khai của Google Play, lấy điểm, lượt tải, đánh giá theo sao | Chậm nhịp lại, không lấy tên người viết |
| Vẽ đường cong chuyển động | `ve_cong.py`: vị trí, vận tốc theo thời gian của mẫu, tìm chỗ gãy | |
| Dựng thử trên Android | Gradle 8.9, JDK 17, SDK 35. Chụp màn Compose trên JVM bằng Roborazzi | Tải Gradle bị chặn thì lấy từ `github.com/gradle/gradle-distributions`, so SHA-256 `d725d707bfabd4dfdc958c624003b3c80accc03f7037b5122c4b1d0ef15cecab` |
| Âm và rung | Sinh âm ngắn bằng mã (Python `wave`), khai rung bằng danh sách biên độ và thời lượng | Không lấy âm có bản quyền |

## Khung máy và nền thử

Mỗi ảnh chụp đều đặt thú lên **năm nền**: trang tin trắng nhiều chữ, trang tối, khung video, màn chính đầy biểu tượng, ô chat có bàn phím mở. Vẽ các nền này bằng HTML của mình, không dùng ảnh chụp app có thương hiệu.

## Hình rồng

Chỉ dùng bộ đã duyệt trong `art/phac-thao/`. Cần tư thế khác thì cắt, xoay, bóp nhẹ từ các ảnh đó, hoặc dựng rối cắt giấy từ các phần (đầu, tai, mí, cánh, đuôi). Không vẽ con khác, không sinh con khác.
