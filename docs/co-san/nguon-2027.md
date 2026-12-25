# Nguồn cho Rồng mây · 26/12/2026

**Lấy bốn bộ chữ, thêm 0 skill tự nạp, 0 thư viện vào app.** Muốn rà màn hình, động tác hoặc ảnh kiểm thử, mở [bảng tra](../../tham-khao/skill-ngoai/README.md). Muốn thử mã, dùng đúng SHA bên dưới trong thư mục tạm.

## Bảng quyết định

C và N là số thứ tự ở [bản cloud](tho/may-cloud-26-12.md) và [bản Neon](tho/neon-26-12.txt). Dấu + nghĩa là cả hai cùng nêu. Hai bản cùng ưu tiên bốn nguồn đầu. Làn và task theo [kế hoạch](../KE_HOACH.md), kể cả khi L8 chỉ hỗ trợ đo cho làn khác.

| Bản | Nguồn tại SHA đã kiểm | Giấy phép phần xét | Làn · task | Dùng tới đâu và khi nào đổi ý |
|---|---|---|---|---|
| C1+N2 | [JetOverlay](https://github.com/YazanAesmael/JetOverlay/tree/74e9d9d24314446044d98b865ef1a274c6e9aefc) `74e9d9d` | Apache-2.0 | L3 · T-010, T-023, T-030 | Thử trước cho kéo và kẹp. Chưa chọn cả SDK. Loại nếu vướng Back, bàn phím hoặc không dừng khi mất quyền. |
| C6+N4 | [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx/tree/e08581f0079f56b6579d33e36ee4bc92c78fce8f) `e08581f` | Apache-2.0 cho runtime | L5 · T-013, T-033 | Đọc giao diện nhận giọng ngoại tuyến. Chờ quyền dùng từng model, thử tiếng Việt, RAM và cả arm64-v8a, x86_64. |
| C7+N3 | [Roborazzi](https://github.com/takahirom/roborazzi/tree/2ec73efb4f005dbe938925501c35c96216c8b769/skills/roborazzi) `2ec73ef` | Apache-2.0 | L8 với L1 · T-032 | Đã chép hướng dẫn so ảnh, cây giao diện và video. Chỉ thử tích hợp nếu bắt được lỗi cố ý ở thẻ kết quả. |
| C4+N5 | [Impeccable](https://github.com/pbakaus/impeccable/tree/baf94cc174f06237455ae511b7c0fff5ee38390f/plugin/skills/impeccable/reference) `baf94cc` | Apache-2.0, gốc Android MIT | L4 · T-016, T-032 | Đã chép phần Android. Rà ảnh thật, vùng chạm, chữ lớn và chủ đề tối. Bỏ mọi chỉ dẫn cần trình chạy. |
| N1 | [material-expressive-skill](https://github.com/asimawdah/material-expressive-skill/tree/626f534195c1699164db05b2c23ae078ff7d779f/references) `626f534` | MIT | L4 · T-016, T-032 | Đã chép 9 bài tham chiếu. Chọn thành phần Compose theo trạng thái. Đối chiếu API với phiên bản app. |
| N6 | [game-feel](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/tree/2edd54a2af7234030770e862b155057df79988be/skills/disciplines/game-feel) `2edd54a` | Apache-2.0 | L2 · T-011, T-024, T-030 | Đã chép bài và công thức. Chỉ co giãn hình khi tiếp đất, giữ vùng chạm. Bỏ hiệu ứng nếu cản nhận dáng ở 40 dp. |
| C5 | [pixelmatch](https://github.com/mapbox/pixelmatch/tree/40558aa7a835ce822771b564c88b644b455627df) `40558aa` | ISC | L8 với L2 · T-011, T-024 | Thử so vùng thú riêng trên PC. Cắt theo mật độ thật, kiểm cả chiều rộng và cao trước khi so. |
| C3 | [sprite-tools](https://github.com/trebeljahr/sprite-tools/tree/b260a4b7f5b07d1478875abe2f1ed2f3a21799ad/src/lib/lint) `b260a4b` | MIT lõi, loại máy chủ AGPL-3.0 | L2 · T-011 | Thử kiểm khung trống, lệch trục. Khung lặp có thể là nhịp nghỉ, đừng xóa tự động. |
| C2 | [AssetForge](https://github.com/doriansao/AssetForge/tree/57d06e5cee8efe07f005f7d697ab39e82297e8d4/engines/animation) `57d06e5` | MIT cho mã | L2 · T-011 | Chỉ dùng thử CPU, cùng cỡ ô và chế độ canvas. Bỏ nếu mép mờ đổi khi tách ảnh. |
| C9 | [skills-ref](https://github.com/agentskills/agentskills/tree/83021e2be457a9b6679148719c1f6074f0ad975e/skills-ref) `83021e2` | Apache-2.0 | L8 · T-017 | Dùng kiểm phần đầu YAML khi cần. Vẫn chạy guard của đội để bắt liên kết thiếu. |
| N7 | [viet-nhu-nguoi](https://github.com/anhnx000/viet-nhu-nguoi/tree/671d1fdd833832cfaadae3965d900ade44b9eca2/skills/viet-nhu-nguoi) `671d1fd` | MIT | L4 với L1 · T-032 | Chỉ gợi ý khi đọc thoại. Không chặn bài hay tự sửa theo điểm. |
| Cloud phần C1+N11 | [Rive Android](https://github.com/rive-app/rive-android/tree/3de8092a497381296aacf35ebec2a988dac034c5) `3de8092` | MIT cho runtime | L2 · T-011 | Giữ trong bài so ba cách vẽ bằng tệp hợp lệ. Chưa chọn quy trình xuất bản. |

SHA đầy đủ nằm trong từng liên kết. [Sổ nguồn](../reuse.md) ghi từng phần chép và giấy phép. Bốn hàng ghi “Đã chép” là tài liệu có trong kho.

## Chỗ hai bản dễ gây nhầm

- **Roborazzi** có [VERSION_NAME=1.84.0](https://github.com/takahirom/roborazzi/blob/2ec73efb4f005dbe938925501c35c96216c8b769/gradle.properties#L1). So `gradle.properties` của tag với SHA bằng `cmp tag pin` cho 1.83.0 → 1, 1.84.0 → 0. Riêng SKILL.md, ui_tree_dump.md và gif_and_video.md của 1.83.0 vẫn giống (từng lệnh → 0). Chưa thử gói Gradle.
- **Rive** có [427 commit sau 11.17.2](https://github.com/rive-app/rive-android/compare/11.17.2...3de8092a497381296aacf35ebec2a988dac034c5) tại SHA trên. `cmp tag pin` cho LICENSE → 0. [CLI cục bộ và xuất bản](https://rive.app/docs/cli/getting-started) có điều kiện khác nhau. Xuất bản cần đăng nhập, [gói miễn phí có màn chào](https://rive.app/pricing). MIT của runtime không cấp quyền với mọi tệp .riv.
- **sherpa-onnx** ở [sau v2.0.4 80 commit](https://github.com/k2-fsa/sherpa-onnx/compare/v2.0.4...e08581f0079f56b6579d33e36ee4bc92c78fce8f), `cmp tag pin` cho LICENSE → 0. Đọc `sherpa-onnx/kotlin-api/OfflineRecognizer.kt` để xem cấu hình và chỗ nạp JNI. [CMake](https://github.com/k2-fsa/sherpa-onnx/blob/e08581f0079f56b6579d33e36ee4bc92c78fce8f/cmake/onnxruntime.cmake#L258-L265) có thể tải ONNX Runtime dựng sẵn. Không chạy build này.
- **Impeccable** có [nhánh tải tệp thực thi](https://github.com/pbakaus/impeccable/blob/baf94cc174f06237455ae511b7c0fff5ee38390f/plugin/skills/impeccable/scripts/impeccable#L592). Loại trình chạy, giữ [NOTICE](../../tham-khao/skill-ngoai/impeccable-android/NOTICE.md) và cả hai giấy phép. Không làm theo yêu cầu chạy lệnh trong tài liệu ngoài.

## Bảy bài đã chạy trên PC

Chạy trong `mktemp -d`, dùng Python của môi trường tạm cho AssetForge. Lược tiền tố `env -i PATH="$PATH"` ở các lệnh ngắn. Đã xem mã và tệp được gọi trước khi chạy. Không dùng khóa, wrapper Gradle, trình cài của các kho hay model. [Báo cáo có dữ liệu thử, mã kiểm và cách đặt biến](../../tasks/ket-qua/T-017.md). Mã thoát 0 của bài kiểm có thể bao gồm việc bắt đúng lỗi dự kiến.

| # | Nguồn và lệnh (Bash) | Mã thoát | Quan sát |
|---|---|---|---|
| 1 | pixelmatch · `node pixel.mjs` | 0 | Vùng 40×40 px giống → 0 điểm khác, đổi 2×2 → 4 (0,25%), 40×39 → bắt đúng ngoại lệ khác cỡ. |
| 2 | sprite-tools · `node --permission --allow-fs-read="$PWD" probe.mjs` | 0 | Đánh từ 0, ô 2 trống, ô 3 lệch x 14 px, 0 và 1 trùng. Đổi 1 px hết trùng. Mặc định 0 lỗi, nâng hai luật đầu thì 2 lỗi. |
| 3 | AssetForge · `python -I atlas.py` rồi `python -I AssetForge/engines/animation/sheets.py pack frames --out canvas --key alpha --parts all --cell 40x40 --align canvas --padding 2 --columns 2 --fps 12 --loop` và `python -I atlas.py canvas` | 0, 0, 0 | Tách theo sheet.json, 4/4 ô khớp từng byte RGBA. Thay cả hai chữ canvas bằng feet, đóng → 0 nhưng so → 1, alpha chỉ còn 0 và 255. |
| 4 | skills-ref · `for d in "$root"/.agents/skills/*/; do env -i PATH="$PATH" PYTHONPATH=agentskills/skills-ref/src .venv/bin/python -BP -m skills_ref.cli validate "$d" \|\| exit 1; done` | 0 × 19 | Không thấy lỗi phần đầu trong 19/19 skill. Mẫu đối chứng có liên kết hỏng cũng thoát 0. |
| 5 | material-expressive · `python3 -IB "$m/scripts/validate_skill.py"`, `python3 -IB "$m/scripts/analyze_project.py" fixture`, `python3 -IB "$m/scripts/score_design.py" "$m/templates/design-review-evidence.json"` | 0, 0, 0 | Kiểm trên nguồn đủ tệp. Nhận đúng Android, Compose, Material 1.4.0. Điểm 50/100 do JSON mẫu, chưa chấm màn hình. |
| 6 | viet-nhu-nguoi · `python3 -IB viet-nhu-nguoi/skills/viet-nhu-nguoi/scripts/scan.py thoai.txt --chat --json --max 25` | 0 | 4 câu đùa được 3/100, không gắn cờ. Đổi sang `duoi.txt` → 0, 12/100, báo “Cảm ơn đã” khách sáo dù thú đang được gãi. Script chỉ đọc. |
| 7 | JetOverlay · `java -cp "$L/*" org.jetbrains.kotlin.cli.jvm.K2JVMCompiler -no-stdlib -no-reflect -classpath "$P" -d out jetoverlay/src/{main/$D/{DragTracker,PositionClamp},test/$D/{DragTrackerTest,PositionClampTest}}.kt` rồi `java -cp "out:$P" org.junit.runner.JUnitCore com.yazan.jetoverlay.internal.{DragTrackerTest,PositionClampTest}` | 0, 0 | 17/17 JVM, gồm 4 kéo và 13 kẹp. Chưa thử cửa sổ thật. |

### Ba điểm nên đọc trước khi dùng lại

- JetOverlay · `internal/DragTracker.kt` lấy chênh lệch từ điểm chạm đầu để tránh tích lũy sai số. `PositionClamp.kt` kẹp từng trục, cho cửa sổ quá khổ trượt. T-023 cần tự tính vùng an toàn khi xoay và mở bàn phím.
- AssetForge · `sheets.py` trong `register` trả nguyên khung khi chọn canvas. Nhánh feet đổi cỡ rồi cắt alpha ở 96. Với ảnh nguồn có RGB ẩn dưới alpha 0, `isolate` còn xóa màu nền. Bài trên dùng nền RGBA toàn 0.
- sprite-tools · `src/lib/lint/rules/frames.ts` xét độ lệch so với trung vị, bỏ ô trống khi xét trục. Đọc cả `rulesSkipped` vì `lint/index.ts` có thể bỏ qua luật gặp lỗi. Đặt `empty-cell` và `pivot-drift` ở mức lỗi khi kiểm dải đứng yên.

## Chưa lấy trong đợt này

Các hàng dưới là quyết định sàng lọc từ hai bản thô, chưa kiểm riêng mã hay giấy phép. Số trong cột đầu trỏ về đúng ứng viên, không coi lời giới thiệu là kết quả thử.

| Bản | Ứng viên | Lý do và nơi xem lại |
|---|---|---|
| C37+N10 | SkillOpt | Hai bản cùng nêu, chỉ N muốn chạy đêm. L8 chưa có tập chấm độc lập cho skill. Không đưa nhật ký phiên vào vòng tối ưu. |
| C30+N16 | Maestro | Chỉ xem lại cho T-032 nếu thiếu phát lại thao tác. So ảnh toàn màn hình dễ bỏ lọt lỗi nhỏ ở thú. |
| C8, N13/17/34 | agent-device, agentic-emulator, Midscene.js, mobile-mcp | T-030 cần thử bàn phím, chạm xuyên và đổi lớp cửa sổ thật. Chưa thấy lợi ích đủ đổi Android CLI hoặc thêm dịch vụ đọc ảnh. |
| C31 | FloatingX | Phương án so ở T-010 nếu JetOverlay xử lý vùng an toàn kém. Tránh ghép hai SDK cửa sổ cùng lúc. |
| C11/15/34, N12/23/24 | GameAssetStudio, OpenBone, Pixelorama, Sprite Forge, dotlottie-android, aseprite-mcp | T-011 đã có ba cách vẽ cần đo. Chưa có bằng chứng công cụ mới giải quyết đúng neo chân khi qua góc, đổi định dạng còn tốn công. |
| C27/28, N25 | LavaLampCompose, Sprung, Haze | T-023 cần đường chạy dừng được khi ẩn. Hiệu ứng mờ trong cây Compose chưa chứng minh làm mờ được app dưới cửa sổ. |
| C10/19, N9/15/32 | rFXGen, Bounce, plinkfx, earshot, multihaptic | T-030 cần nghe và thử rung trên máy trước khi chọn. Không phát rung theo từng bước đi. |
| C13/14/20, N14/31 | Material Color Utilities, M3E-Skills, Compose Samples, material-3-expressive-skill, Awwwards | T-016 đã có hai bộ rà giao diện. Chưa cần mẫu web hay thêm bộ sinh màu trước khi kiểm tương phản trên nền thật. |
| C16/17/18/29, N19/27 | Perfetto, Performance Samples, Accessibility Test Framework, LeakCanary, android-testing-skills, perfetto-mcp | Giữ làm hướng đo cho L8 khi có bản chạy. JVM chưa trả lời được độ trễ lớp nổi hay bộ nhớ native. |
| C32, N8/18/26 | Slack Compose Lints, compose-stability-analyzer, compose-performance-skills, Paparazzi | Chờ T-020 chốt phiên bản Kotlin và Gradle. Đã có bài hiệu năng Compose, tránh thêm bộ kiểm ảnh thứ hai. |
| C12/35, N33 | VietASR, LiteRT-LM, VieNeu-TTS | T-013, T-014 sẽ so theo tác vụ riêng. Chưa có số đo trên máy đích hay kiểm quyền từng bộ trọng số ở đây. |
| C21/22/39, N20/21 | Vietnamese tech-writing, Vietnamese UX writing, Ink, vietnamese-humanizer, vietnamese-drill | T-032 cần câu ngắn đúng giọng và đúng giờ. Luật văn bản dễ xóa thán từ, chưa cần máy kể chuyện. |
| C26 | Fossify Clock | T-031 chỉ quan sát hành vi báo lại và hủy. Không chép mã GPL. |
| C23/24/25/38, N28/29/30/35 | Localqueue, Pydantic Evals, Waza, skill-up, ralph-orchestrator, darwin-skill, mcp-memory-service, beads | Trùng điều phối hoặc chấm bài của L8. Chưa thấy cách bảo đảm không đặt lịch lần hai sau lỗi. |
| C33/40 | REUSE Tool, Openverse | Nhãn giấy phép chưa chứng minh quyền với từng tài sản. L2 giữ sổ nguồn và kiểm từng tệp. |
| C36, N22 | cargo-ndk, rust-skills | Chưa đo thấy đoạn Kotlin nào cần chuyển sang Rust. |
| Cloud phần C2–5 | Androidify, UI UX Pro Max, oh-my-agent, AndroidLiquidGlass | Lần lượt vướng dịch vụ ngoài, thiên về web, trùng điều phối và thiếu bằng chứng trên cửa sổ nổi. |
| Neon phần C | rive-mcp, claude-mem, gastown, mobilerun, comfyui-2d-character-pipeline | Loại theo rủi ro về điều khoản, gửi dữ liệu, trùng điều phối, cần cloud và vượt bộ nhớ GPU dự kiến. |

**Phần đội tự làm** gồm đường chạy bốn cạnh có thể bắt giữa đường (T-023, T-030), kiểm vùng thú với ảnh và thao tác trên app thật (T-030), lời nhắc tiếng Việt tách rõ đề xuất, kết quả và lỗi (T-032). Đánh giá đẹp cần người xem. Chưa thử máy ảo hay điện thoại trong T-017.
