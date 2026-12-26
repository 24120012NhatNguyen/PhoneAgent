# T-023 và T-045 · Đường chạy bốn cạnh

Làm sao để Lượm ôm mép, qua góc liền mạch và bắt được đúng chỗ khi máy bỏ một khung hình? Lõi chạy độc lập trên JVM. Chỉ dựng vòng khi thông số màn hình đổi. Chỉ lập lịch chuyển động khi nhận sự kiện.

## Những cách đã xét

| Nguồn | Điều dùng được | Giới hạn và lựa chọn |
|---|---|---|
| [JetOverlay 74e9d9d](https://github.com/YazanAesmael/JetOverlay/tree/74e9d9d24314446044d98b865ef1a274c6e9aefc), Apache-2.0 | `DragTracker` lấy chênh lệch từ chỗ nhấn, `PositionClamp` kẹp theo trục. [Đội đã kiểm 17 ca JVM](nguon-2027.md) | Giữ cách kéo ở `PetMotion`. Kẹp riêng hai trục chưa giải quyết được lỗ camera |
| [Godot PathFollow2D](https://docs.godotengine.org/en/stable/classes/class_pathfollow2d.html) | Đi theo quãng đường, vòng lại đầu, lưu tỷ lệ | Nội suy giữa điểm lấy sẵn có thể cắt góc. Dùng công thức cung tròn cho đoạn cong |
| [Android PathMeasure](https://developer.android.com/reference/android/graphics/PathMeasure) | Lấy vị trí và tiếp tuyến theo độ dài, ghi vào vùng nhớ có sẵn | Lõi cần chạy được trên JVM thuần. Dùng chung ý tưởng, không kéo Android vào |
| [WPILib, vận tốc hình thang](https://docs.wpilib.org/en/stable/docs/software/advanced-controls/controllers/trapezoidal-profiles.html) | Ghép tăng tốc, giữ tốc độ, giảm tốc với vận tốc hai đầu đã biết | Tự tính thời gian theo từng động tác và quãng đường thật |

Không chép mã ngoài hoặc thêm thư viện. Hai hướng hình học được cân nhắc là lùi đa giác rồi chọn đường biên kín, và tham số hóa từng cạnh. Chọn cách thứ hai vì đoạn thẳng và một phần tư đường tròn có độ dài, tiếp tuyến và phép chiếu gần nhất tính trực tiếp. Xét lại đa giác nếu gặp nhiều miền lõm khiến khoảng lùi hình chữ nhật bỏ phí chỗ chạy.

## Hình học và an toàn

- `SurfaceValidator.validate` kiểm đầu vào và chụp danh sách vùng khoét. Kích thước phải dương. Số không hữu hạn, hình chữ nhật đảo chiều hoặc rỗng, phép tính tràn và kích thước phi thực tế trên 10 triệu dp bị từ chối. `RouteBuilder.build` nhận `ValidatedSurface`.
- Tâm lùi vào `m = petRadius + padding` cộng phần lớn nhất của lề hệ thống, vùng cử chỉ và phần chừa cho góc vật lý. Lề tính từ cùng một mép. Góc bán kính R chừa `R × (1 − 1/√2)` trên hai trục, đủ cho cả đỉnh ngoài của hình vuông bao thú. Nếu tổng hai bán kính vượt chiều cạnh, thu đồng tỷ lệ cho vừa màn.
- Nở từng chỗ khoét và bàn phím nổi thêm m ở bốn phía. Nối hai vai bằng bốn cung có tiếp tuyến chung và một đoạn ngang trong hệ trục của cạnh. Gộp các lỗ gần nhau. Chừa thêm 6 dp ở đáy. Khi độ sâu đường vòng tới 72 dp, thú vỗ hai nhịp trên đoạn ngang. Khe sâu hơn thì men theo. Độ cao đo vuông góc mặt kính, dùng cho dáng, bóng và độ nổi trong khung vẽ. Không cộng vào x hoặc y.
- Mỗi đoạn đơn điệu theo cả x và y. Hộp hai đầu mút bao cả đoạn, nên kiểm giao của hộp với vật cản đã nở che được cả khoảng giữa mẫu. Nếu vướng ở góc, bản lề hoặc lối vòng, thử các hình chữ nhật còn lại theo diện tích giảm dần. Ưu tiên an toàn nên có thể lùi cả cạnh. Nếu không còn vùng tâm tối thiểu 2 × 2 dp, trả `Hidden`. Bàn phím không rõ trả `Hidden(KEYBOARD_UNKNOWN)`.
- Tọa độ theo chiều kim đồng hồ, cạnh 0, 1, 2, 3 lần lượt là trên, phải, dưới, trái. Mỗi cạnh gồm đoạn vòng tránh và cung ở cuối cạnh. `EdgeLocation` lưu tỷ lệ độ dài trên cạnh. Với độ dài s trên cung bán kính có dấu r, quay tiếp tuyến một góc s/r. Pháp tuyến vào trong là `(−ty, tx)`. Vận tốc thật là `(vx, vy)`, có dấu theo chiều chạy.
- `nearest` so điểm chiếu trên từng đoạn thẳng và cung, kể cả hai đầu. Thả trong màn thì hạ xuống điểm gần nhất bằng `3t² − 2t³` với thời lượng đủ để tốc độ đỉnh không vượt 1.100 dp/giây. Nếu hộp quét vướng, đổi chỗ bằng mờ dần. Điểm thả đã nằm ngoài vùng an toàn được chiếu ngay.

## Thời gian và cử chỉ

- `Loop.release` lấy tích vô hướng của vận tốc thả và tiếp tuyến. Dưới hoặc bằng ngưỡng máy thì đậu. Hất thì kẹp trị tuyệt đối vào 700–1.100 dp/giây. `Loop.fling` nhận trực tiếp vận tốc dọc cạnh. Quãng dự kiến là tốc độ đầu nhân 1,2 giây, tối đa một vòng, chọn điểm dừng tránh cắt giữa cú bật. `Loop.demo` diễn trọn một vòng.
- Cách cung 40 dp thì thu chân 80 ms, qua cả cung 220 ms, đáp nảy một lần 80 ms. Trên cạnh ngắn chừa chỗ đáp và dùng tối đa 75% chiều dài cho thu chân. Nếu bắt đầu ngay giữa động tác, tính phần đường còn lại. Nếu còn dưới 16 ms trước đoạn tiếp thì chỉ giữ đà khi tốc độ đã đạt 100 dp/giây. Bắt đầu giữa đoạn bay thì thời gian bay tính theo tỷ lệ quãng còn lại.
- `redirect` trong lúc về mép giữ nguyên đường hạ cánh và đồng hồ, lấy vận tốc mới dọc theo tiếp tuyến ở đích. Khi đã lên vòng, hất ngược thì hãm qua 0 trong 80 ms. Nếu thú đang trên không, nội suy độ cao và nhịp cánh từ mẫu vừa bắt sang động tác mới trong 80 ms bằng `3t² − 2t³`. Hạ biên độ theo tỷ lệ thời gian của cú bật ngắn hơn 80 ms để tránh nhấp nháy.
- `resize` với cùng thông số trả nguyên chuyển động và phép chiếu dài 0 ns. Khi màn đổi thật, phép chiếu kết thúc đoạn về mép. Kế hoạch mới giữ tốc độ đích có dấu của cú hất, kể cả lúc đang hãm ngược. Tính quãng còn lại từ vị trí thực đến đích trên đường chưa lấy phần dư, hoặc từ điểm quay đầu nếu đang hãm. Chỉ lập lại tối đa một vòng mới. Giữ nguyên nhịp dừng trong 88 dp cuối (1.100 dp/giây × 80 ms) hoặc đoạn hãm cuối dài tối đa 250 dp, dịch điểm đầu theo phép chiếu.
- Trong mỗi pha, tốc độ biến thiên tuyến tính ở hai đầu, giữ đều ở giữa. Với mỗi đầu chiếm tỷ lệ k thời gian, tốc độ giữa là `(s/T − k(v0+v1)/2)/(1−k)`. Trên đoạn chạy đều, lấy tốc độ hất làm tốc độ giữa, nên thời gian bằng `s / (0,85 × |v| + 0,075 × (v0 + v1))`. Đoạn dừng ngắn có đủ đà thì hãm đều trong `2s/v0`. Tích phân từng đoạn cho quãng đường tại thời điểm bất kỳ. Tìm nhị phân pha rồi tìm đoạn trên vòng. Dùng lại `MutableRouteSample` và `FrameBounds` qua các khung hình.
- `Motion.sample` trả false và giữ bộ đệm khi thời gian trước lúc bắt đầu hoặc trừ bị tràn. Có thể hỏi lại mốc cũ trong cùng chuyển động. Các sự kiện `capture`, `redirect` và `resize` cần một mẫu hợp lệ, truyền mốc trước lúc bắt đầu sẽ nhận `IllegalArgumentException`. Dùng `MotionClock.accept` riêng ở biên nhận sự kiện nếu cần phát hiện sai thứ tự.
- `Loop.bounds` giữ hình chạm trong hình vẽ, cắt bớt mép ngoài theo pháp tuyến. Mặc định không xin ngoại lệ. Khi thật cần, loại vùng bắt buộc, đưa riêng các hình xin cho mỗi cạnh vào `exclusions`. Hàm hợp các khoảng chồng nhau, cắt cả danh sách lẫn tổng ở 200 dp. Đây là giới hạn chiều dài [ngoại lệ cử chỉ](https://developer.android.com/reference/android/view/View#setSystemGestureExclusionRects(java.util.List)), khác với độ rộng lề đầu vào.

## Thay RoundedPath trong app

1. Dự án gốc tự nhận `:core:path`. Khi ghép T-030, thêm `implementation(project(":core:path"))` cho app và dùng lớp bọc `PetPath` giữ `Loop`, `Motion`, một mẫu và một bộ hình chữ nhật. Chỉ đổi lớp khởi tạo sau khi có đủ dữ liệu bên dưới.
2. Đưa kích thước cửa sổ đầy đủ và mọi hình về dp trong cùng hệ trục. Từ [WindowInsets](https://developer.android.com/reference/android/view/WindowInsets) lấy riêng lề thanh hệ thống, [systemGestures và ime](https://developer.android.com/reference/android/view/WindowInsets.Type). Đọc [DisplayCutout.boundingRects](https://developer.android.com/reference/android/view/DisplayCutout) và bốn [RoundedCorner.radius](https://developer.android.com/reference/android/view/RoundedCorner) khi API hỗ trợ. Với bàn phím đóng, truyền `KeyboardDp(height)`. Khi sát đáy, truyền mép trên. Khi biết hình nổi chính xác, truyền `KeyboardDp(rect.top, rect)`. Khi không chắc, truyền null cho mép trên.
3. `PetPath.resize(w,h)` hiện chỉ nhận khoảng đi được của tâm. Lớp bọc phải nhận thêm bộ thông số hình học từ nơi đọc insets, kể cả khi w và h giữ nguyên. Gốc cũ là tâm hợp lệ trên trái. Cộng tọa độ gốc đó trước `release`, trừ sau `sample`. Không trừ lề hai lần. Nếu `Rejected` hoặc `Hidden`, tháo vùng chạm và ngừng cập nhật.
4. Lần đầu dùng `distanceAt(EdgeLocation(1, .62))` rồi `fling(time, d, 0.0)`. Những lần đổi màn sau thay đoạn nhân tỷ lệ x,y và gọi lại release trong `PetMotion.resize` bằng một lần `motion.resize(time, newLoop)`. Giữ `Reflow.motion`, chỉ diễn động tác né một lần khi `projection.durationNanos > 0`. Hai đầu có x,y và cạnh, tỷ lệ. Nếu chỗ cũ bị che, chỉ hiện dần tại đầu mới. Không vẽ xuyên bàn phím.
5. Giữ ngưỡng kéo và nhận biết chạm của `PetMotion`. Dùng vận tốc dp/giây đã tính ở đó hoặc lấy [VelocityTracker](https://developer.android.com/reference/android/view/VelocityTracker) với `computeCurrentVelocity(1000)` rồi chia cho mật độ. Truyền x,y,vx,vy,threshold ở dạng Double, cờ giảm chuyển động và thời gian vào `loop.release`. Hất tiếp khi đang chạy dùng `motion.redirect`. Khi nhấn lưu `motion.capture(time)`, tiếp tục sau khi giữ bằng `motion.resume(caught.time, time)`.
6. Đổi mili giây của [MotionEvent](https://developer.android.com/reference/android/view/MotionEvent) và `PetPath` sang nano giây bằng cách nhân 1.000.000. Dùng [Choreographer.FrameCallback](https://developer.android.com/reference/android/view/Choreographer.FrameCallback) cùng mốc thời gian, cập nhật cửa sổ tối đa một lần mỗi khung. Dừng khi đậu, tắt màn hoặc bị tháo.
7. Ghi x,y,vx,vy vào `Pose` bằng Float. Đổi cạnh bằng `Edge.entries[p.edge]`. Lưu `edgeFraction` riêng vì `Pose.fraction` cũ là x/w hoặc y/h, ngược chiều ở cạnh dưới và trái. Giữ `HELD`, `DRAG` ở app. Ánh xạ `PARKED/BIND → PERCH`, `DOCK → DOCK`, `RUN → RUN`, `RETRACT/LAUNCH/LAND/FLY → CORNER`, `FADE → FADE`. Chuyển pha chi tiết, tiến độ, độ cao, bóng và nhịp cánh cho bên vẽ. Khi mờ dần vẽ nguồn ở `fadeFromX/Y` với độ đậm `1-alpha` và đích với `alpha`. Không lật mặt khi đi cạnh trên.
8. Kiểm UX02 và UX03 trên máy với cả Back trái, Back phải, Home, bàn phím, xoay, hất và bắt giữa đường. Số đo JVM chỉ bao gồm lõi hình học và chuyển động.

## Tái hiện

`make test LOI=path` từ gốc. Bộ ngẫu nhiên mặc định dùng hạt 230045, kiểm 10.000 màn dựng được vòng và 10.000 chuỗi, mỗi chuỗi 8 thao tác. Từng thao tác được thử đến lúc đỗ trước khi chọn thời điểm can thiệp tiếp theo. Bài kiểm đòi mỗi loại thao tác gặp đủ chín pha hiển thị, gồm cả mờ dần. Khi ẩn thì không có vòng để nhận cử chỉ. Lượt sâu tăng lên 24 thao tác và 10.000 lần hất lại sát lúc dừng. Gradle theo dõi cả hai biến môi trường để đổi hạt thì chạy lại bài kiểm.

```bash
ROUTE_SEED=771204914 ROUTE_DEEP=1 make test LOI=path LOC='*RandomRoutePropertyTest'
make test LOI=path LOC='*T045ReproTest'
```

[Lệnh dựng lại 12 SVG](../../core/path/README.md) dùng chính các mẫu cách nhau 16 ms. Đọc `PerformanceTest` trong `core/path/build/test-results/test/` để xem số đo từng lượt.
