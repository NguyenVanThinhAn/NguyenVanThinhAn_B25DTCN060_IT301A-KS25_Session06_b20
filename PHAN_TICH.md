# Phân tích và thiết kế: tối ưu báo cáo cuối ca

## 1. Input / Output

| Hàm / phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `summary_fast` | `trips` (`list[tuple[str, str, int]]`), `top` (`int`) | Bộ `(total, cancelled, latest)` với `latest` chứa tối đa `top` mã cuốc hợp lệ mới nhất trước (không sửa `trips`) | `trips = []` → `(0, 0, [])`; `top = 0` → `latest = []`; `top > số cuốc hợp lệ` → lấy toàn bộ cuốc hợp lệ; trạng thái `"PENDING"` vẫn cộng tiền và vào `latest`; cuốc trùng hệt nhau vẫn tính đủ như `summary_slow` |
| `shift_report` | `trips` (`list[tuple[str, str, int]]`), `top` (`int`) | `Thu <tiền>đ, hủy <số> cuốc, gần nhất: <danh sách mã>` | Không có cuốc hợp lệ hoặc `top = 0`: `Thu <tiền>đ, hủy <số> cuốc, gần nhất: (không có)` |

## 2. Các đoạn của summary_slow

| Đoạn | Việc làm | Thao tác list | Số tham chiếu chép / dịch | Big-O |
|---|---|---|---|---|
| 1 (`done = done + [trip]`) | Sao chép toàn bộ `trips` vào `done` | `+` nối list trong vòng lặp | $1 + 2 + \dots + n = \frac{n(n+1)}{2}$ tham chiếu chép | $O(n^2)$ |
| 2 (`done.remove(trip)`) | Lọc bỏ các cuốc `"CANCELLED"` | `list(done)` ($n$) + `remove(trip)` ($O(n)$ tìm và dồn mảng mỗi lần) | Tối đa $\approx n + k \cdot n$ tham chiếu dịch (với $k$ cuốc hủy) | $O(n^2)$ |
| 3 (`queue.pop(0)`) | Cộng tổng tiền từ `queue` | `list(done)` + `pop(0)` lấy đầu list | $\frac{m(m+1)}{2}$ tham chiếu dịch (với $m$ cuốc còn lại) | $O(n^2)$ |
| 4 (`latest.insert(0, trip[0])`) | Đảo thứ tự đưa cuốc mới nhất lên đầu rồi cắt `[:top]` | `insert(0, ...)` chèn đầu list | $\frac{m(m-1)}{2}$ tham chiếu dịch + `top` cắt lát | $O(n^2)$ |

Đoạn tốn nhất: Cả 4 đoạn đều đạt $O(n^2)$, trong đó đoạn 1 (`done = done + [trip]`) và đoạn 3 (`queue.pop(0)`) / đoạn 4 (`latest.insert(0, ...)`) tốn nhiều nhất vì phải chép/dịch lại khoảng $\frac{n^2}{2}$ tham chiếu với mọi tập dữ liệu (kể cả khi ít cuốc hủy).

## 3. remove với cuốc giống hệt nhau

- Khi có hai cuốc giống hệt nhau:
  - Nếu là cuốc `"DONE"` (hoặc `"PENDING"`): `done.remove(trip)` không chạy trên chúng, nên cả hai đều được giữ lại và tính đủ.
  - Nếu là hai cuốc `"CANCELLED"` giống hệt nhau: `done.remove(trip)` xóa phần tử đầu tiên khớp ở lần gặp thứ nhất, rồi xóa tiếp phần tử thứ hai ở lần gặp thứ hai — tổng cộng vẫn xóa hết cả hai và tăng `cancelled` lên `2`.
- Cách `summary_fast` bảo đảm khớp: `summary_fast` duyệt từng chỉ số `i` từ `len(trips) - 1` về `0`, gặp `"CANCELLED"` thì tăng `cancelled += 1`, gặp cuốc khác thì cộng `trip[2]` và `.append(trip[0])` nếu chưa đủ `top` — mỗi phần tử được xử lý độc lập theo đúng vị trí nên hai cuốc giống hệt nhau vẫn cho kết quả khớp tuyệt đối với `summary_slow`.

## 4. Thiết kế summary_fast

- Thay đoạn 1 + 2 (`+` và `remove`): duyệt trực tiếp `trips` bằng chỉ số `for i in range(len(trips) - 1, -1, -1):`, kiểm tra `trip[1] == "CANCELLED"` ngay tại chỗ mà không tạo list trung gian `done`.
- Thay đoạn 3 (`pop(0)`): cộng dồn `total += trip[2]` trực tiếp trong cùng vòng lặp.
- Thay đoạn 4 (`insert(0, ...)`): nhờ duyệt ngược từ cuối về đầu nên cuốc mới nhất gặp trước, chỉ cần `latest.append(trip[0])` ($O(1)$ khấu hao) khi `len(latest) < top`.

## 5. Độ phức tạp

| Bản | Thời gian | Bộ nhớ phụ |
|---|---|---|
| summary_slow | $O(n^2)$ | $O(n)$ (lưu `done`, `queue`, `latest`) |
| summary_fast | $O(n)$ | $O(\text{top})$ (chỉ lưu tối đa `top` mã trong `latest`) |

## Nghiên cứu mở rộng

tracemalloc: Thư viện chuẩn của Python dùng để theo dõi lượng bộ nhớ do Python cấp phát; `tracemalloc.get_traced_memory()` trả về cặp `(current, peak)` tính bằng byte, trong đó `peak` là đỉnh bộ nhớ cấp phát trong khoảng thời gian theo dõi.

| n | Thời gian chậm | Thời gian nhanh | Bộ nhớ đỉnh chậm | Bộ nhớ đỉnh nhanh |
|---|---|---|---|---|
| 2.000 | `0.010940s` | `0.000267s` | `32.056 B` | `32 B` |
| 4.000 | `0.045833s` | `0.000535s` | `64.056 B` | `32 B` |
| 8.000 | `0.191514s` | `0.001094s` | `128.056 B` | `32 B` |

Phiên bản Python và máy đo: Python `3.14.5`, macOS (`Darwin x86_64`).

Giải thích gửi nhóm sản phẩm: Khi `n` tăng gấp đôi (`2.000 → 4.000 → 8.000`), thời gian của bản cũ (`summary_slow`) tăng xấp xỉ **4 lần** mỗi bước (`0.011s → 0.046s → 0.192s`), khớp đúng với độ phức tạp $O(n^2)$, và bộ nhớ đỉnh tăng gấp **2 lần** (`32 KB → 64 KB → 128 KB`), khớp với $O(n)$. Ngược lại, bản mới (`summary_fast`) có thời gian chỉ tăng **2 lần** (`0.00027s → 0.00054s → 0.00109s`, đúng $O(n)$) và bộ nhớ đỉnh giữ nguyên ở mức hằng số `32 B` (đúng $O(\text{top}) = O(1)$ khi `top = 3`). Do đó với `200.000` cuốc, bản cũ mất hàng chục giây gây treo máy, còn bản mới hoàn thành trong vài phần trăm giây và hầu như không tốn thêm RAM.

Nguồn đã đọc:

1. Tài liệu Python chuẩn — `tracemalloc` (Trace memory allocations): https://docs.python.org/3/library/tracemalloc.html
2. Tài liệu Python chuẩn — `timeit` (Measure execution time of small code snippets): https://docs.python.org/3/library/timeit.html
