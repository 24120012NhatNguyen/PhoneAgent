---
name: day-gpu
description: Dùng khi PhoneAgent cần GPU để tinh chỉnh model nhỏ, luyện nhận câu gọi, chuyển đổi hay lượng tử hóa model, đo nhiều cấu hình cùng lúc, hoặc khi nghe "đẩy Kaggle", "dùng 10 token", "chạy Colab A100", "train".
---
# Chạy GPU

Phần lớn dự án không cần GPU. Trước khi train, trả lời: luật và model có sẵn sai ở đâu, sai bao nhiêu câu. Chưa có số đó thì quay lại `ai-tren-may`.

## Có gì

| Nơi | Sức | Ai bấm | Hợp với |
|---|---|---|---|
| PC, RTX 5060 Ti 16 GB | Một job | Agent | Thử nhanh, chuyển đổi model, job ngắn |
| Kaggle, 10 token, GPU T4 | 10 job cùng lúc | Agent | Quét nhiều cấu hình, mỗi job độc lập |
| Colab A100, 100 giờ | Một job lớn | **Chủ** bấm trên web | Lần train cuối, khi đã biết cấu hình tốt |

10 token là của nhân viên chủ, chủ đã cho phép dùng song song. Cả 10 đăng nhập được, thử ngày 26/12. **Chưa** chạy job thật nào.

## Giữ token kín

Token nằm ở `~/.kaggle/tokens/`, mỗi file một token, nạp qua biến `KAGGLE_API_TOKEN` cho đúng một tiến trình. Không in ra, không chép vào repo, notebook, nhật ký hay prompt. Trong sổ chỉ ghi số thứ tự `k01`…`k10`, không ghi tên tài khoản. Notebook và dữ liệu đẩy lên luôn để **riêng tư**. Không đẩy bộ câu đo để dành.

## Kaggle

```bash
python3 ops/kaggle_day.py thu  jobs/thu-router.json   # xem sẽ đẩy gì, không gửi
python3 ops/kaggle_day.py day  jobs/thu-router.json   # chỉ đẩy MỘT job đầu để thử
python3 ops/kaggle_day.py day  jobs/thu-router.json --tat-ca   # job thử tốt rồi thì đẩy hết, chia cho token còn rảnh
python3 ops/kaggle_day.py xem                         # trạng thái mọi job
python3 ops/kaggle_day.py lay  thu-router             # tải kết quả về _bang-chung/gpu/
python3 ops/kaggle_day.py dung thu-router             # bỏ các job còn chờ. Job đang chạy thì Kaggle không cho dừng từ dòng lệnh
```

File đợt (`jobs/<tên>.json`) tự tạo theo mẫu mà lệnh `thu` in ra khi thiếu.

1. Một notebook, nhiều cấu hình. Mỗi job một dòng cấu hình, có hạt giống ngẫu nhiên cố định.
2. Chạy thử **một** job nhỏ trước. Mười job sai giống nhau là phí mười phần hạn mức.
3. Job tự lưu checkpoint và ghi `ket_qua.json` ở cuối. Bị cắt giữa chừng thì chạy tiếp được.
4. Hạn mức giờ GPU mỗi tuần của từng tài khoản: xem trên Kaggle, đừng tin con số nhớ sẵn.

## PC

`nvidia-smi` trước. Có chương trình người khác đang chạy thì chờ, không tắt. Khai `resources: {exclusive: ["gpu-pc"]}`. Chạy tách khỏi phiên, ghi nhật ký ra file, nói chủ giờ dự kiến xong để không tắt máy.

## Colab

Chỉ khi đã chọn được cấu hình từ Kaggle. Soạn một notebook bấm "Run all" là xong: tự kiểm có phải A100 không, tự dừng khi hết giờ dự kiến, tự lưu lên Drive. Báo chủ: bấm ở đâu, mất mấy giờ, xong thì có gì. Ghi số giờ đã dùng vào sổ.

## Sổ

`docs/gpu.md`, mỗi đợt một dòng: ngày, để trả lời câu hỏi gì, nơi chạy, số job, giờ GPU, kết quả, quyết định. Không có quyết định đi kèm thì lần đó phí.
