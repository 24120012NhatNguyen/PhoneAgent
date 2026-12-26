# Đường chạy bốn cạnh

Kotlin/JVM 17, tọa độ tâm tính bằng dp từ góc trên trái màn hình. Thời gian tính bằng nano giây trên cùng đồng hồ đơn điệu. [Cách nối với app, công thức và nguồn](../../docs/co-san/duong-chay.md).

Từ thư mục gốc chạy `make test LOI=path`. Để sinh lại [12 hình](xem/) kể cả khi Gradle còn nhớ kết quả trước, chạy một lệnh sau.

```bash
(cd core/path && ./gradlew --no-daemon test --tests '*GalleryTest' --rerun-tasks)
```

## Lấy vị trí

```kotlin
val spec = SurfaceSpec(
    width = 390.0, height = 844.0,
    corners = CornerRadiiDp(36.0, 48.0, 24.0, 0.0),
    keyboard = KeyboardDp(844.0), petRadius = 20.0, padding = 4.0
)
val validated = SurfaceValidator.validate(spec)
if (validated is SurfaceBuild.Ready) {
    val result = RouteBuilder.build(validated.surface)
    if (result is RouteBuildContract.Ready) {
        val loop = result.route
        val motion = loop.demo(0L)
        val pose = MutableRouteSample()
        val bounds = FrameBounds()
        if (motion.sample(160_000_000L, pose)) loop.bounds(pose, bounds)
    }
}
```

Tạo `pose` và `bounds` một lần cho mỗi nơi vẽ. Mỗi lần chạm dùng `motion.capture(time)`, mỗi lần thả dùng `motion.resume(caught.time, time)` hoặc `loop.release(...)`. Đổi màn dùng `motion.resize(time, newLoop)`. Nếu đầu vào bị từ chối hoặc kết quả là `Hidden`, dừng vẽ và chờ thông số mới. Bàn phím chưa rõ vị trí dùng `KeyboardDp(null)`.
