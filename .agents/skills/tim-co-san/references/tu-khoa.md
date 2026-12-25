# Từ khóa và lệnh tìm

## Lệnh

```bash
gh search repos "desktop pet android" --license mit,apache-2.0 --sort updated --limit 30 --json fullName,description,stargazersCount,pushedAt,license
gh search code "TYPE_APPLICATION_OVERLAY VelocityTracker" --language java --limit 30
gh api repos/<chủ>/<repo> --jq '[.license.spdx_id,.pushed_at,.size]'
gh api repos/<chủ>/<repo>/contents/<đường dẫn> --jq .content | base64 -d | sed -n '1,120p'
```

Đọc vài file lõi qua `gh api` trước khi tải cả repo. `gh search code` giới hạn số lần mỗi phút, gặp lỗi 403 thì nghỉ một phút.

## Theo mảng

| Mảng | Tiếng Anh | Tiếng Trung, Nhật, Hàn |
|---|---|---|
| Thú nổi | floating pet, desktop pet, shimeji android, overlay mascot | 桌宠, 悬浮宠物, 桌面宠物, デスクトップマスコット, 데스크톱 펫 |
| Hất và bám mép | fling, snap to edge, bubble, chat head, spring physics | 悬浮球 吸边, 贴边 |
| Hình nền động | live wallpaper engine, WallpaperService compose | 动态壁纸 |
| Rig và hoạt ảnh | skeletal 2d, rive, spine alternative, procedural animation, squash stretch | 骨骼动画 |
| Nuôi thú | tamagotchi, virtual pet, idle pet | 电子宠物, 育成ゲーム |
| Đọc giờ tiếng Việt | vietnamese datetime parser, duckling vietnamese, underthesea | — |
| ASR tiếng Việt | zipformer vietnamese, sherpa-onnx vi, whisper vietnamese, PhoWhisper | — |
| Gọi tên | wake word open vocabulary, keyword spotting custom, openWakeWord, microWakeWord | 自定义唤醒词 |
| Gọi hàm trên máy | on-device function calling, FunctionGemma, LiteRT-LM, constrained decoding | 端侧 函数调用 |
| Tìm ảnh | mobileclip android, on-device semantic photo search, multilingual clip | 以文搜图 本地 |
| Màu chủ đạo | palette extraction, dominant color oklab, k-means color rust | 主题色 提取 |
| Báo thức bền | exact alarm reboot reschedule, setAlarmClock, alarm OEM battery | 闹钟 保活 |

Thêm từ khóa nào ra kết quả tốt thì ghi vào bảng này.
