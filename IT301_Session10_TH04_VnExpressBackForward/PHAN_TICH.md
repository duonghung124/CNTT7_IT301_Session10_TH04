# PHÂN TÍCH VÀ THIẾT KẾ — VNEXPRESS BACK FORWARD CLI

## 1. Input / Output của từng chức năng

### Cấu trúc dữ liệu `Reader`
- **`current`**: `str` — mã bài báo đang đọc, khởi tạo mặc định là `"A100"` (trang chủ).
- **`back`**: `collections.deque(maxlen=5)` — hàng đợi hai đầu giới hạn tối đa 5 bài gần nhất để quay lại (đỉnh/gần nhất nằm ở cuối `deque`, cũ nhất nằm ở đầu `deque`).
- **`forward`**: `list` — ngăn xếp lưu các bài đã rời đi bằng thao tác Quay lại (đỉnh nằm ở cuối `list`).
- **`check_code(code)`**: Chuẩn hóa `code.strip().upper()`, kiểm tra khớp mẫu `A` + đúng 3 chữ số (`len == 4`, `code[0] == "A"`, `code[1:].isdigit()`). Trả về mã chuẩn hóa (ví dụ `"a201"` -> `"A201"`) hoặc raise `ValueError("mã bài không hợp lệ")` nếu sai định dạng.

### Chức năng 1 — Xem bài đang đọc
- **Input**: Không.
- **Trường hợp thường**: Trả về `Đang đọc: <current>` (ví dụ lúc mới khởi động: `Đang đọc: A100`).

### Chức năng 2 — Mở bài
- **Input**: Chuỗi mã bài người dùng nhập (`Mã bài: <mã>`).
- **Trường hợp thường**: Mã hợp lệ và khác bài đang đọc (`code != current`). Đẩy `current` hiện tại vào cuối `back` (nếu `back` đã đủ 5 phần tử, phần tử cũ nhất ở đầu `back` tự động bị đẩy ra), cập nhật `current = code`, xóa sạch `forward` (`forward.clear()`), trả về `Đang đọc: <current>`.
- **Bẫy 1 (Mở bài mới sau khi quay lại)**: `forward` bị xóa sạch hoàn toàn (`forward.clear()`), các lần bấm Tiến tới sau đó sẽ báo `Lỗi: Không có bài để tiến tới`.
- **Bẫy 2 (Đủ 5 bài trong `back`)**: Khi mở bài thứ 6 trở đi, `back.append(current)` tự động đẩy phần tử đầu tiên (cũ nhất) ra khỏi `deque(maxlen=5)` và luôn giữ lại bài vừa đọc ở cuối.
- **Bẫy 5 (Nhập sai / mở lại bài đang đọc)**:
  - Nhập chữ thường hợp lệ (như `"a201"`): tự động chuẩn hóa thành `"A201"` và mở bình thường.
  - Nhập mã sai định dạng (rỗng, `"B100"`, `"A12"`, `"A1234"`, `"A12b"`, có khoảng trắng...): trả về `Lỗi: Mã bài không hợp lệ (phải có dạng A + 3 chữ số).`, không đổi `current`, `back`, `forward`.
  - Mở lại đúng bài đang đọc (`code == current`, kể cả gõ thường như `"a202"` khi đang đọc `"A202"`): trả về `Lỗi: Bạn đang đọc bài <current>`, không đổi trạng thái.

### Chức năng 3 — Quay lại
- **Input**: Không.
- **Trường hợp thường & Bẫy 3 (Thứ tự LIFO)**: Nếu `back` không rỗng, đẩy `current` hiện tại vào đỉnh `forward` (`forward.append(current)`), lấy bài gần nhất ở cuối `back` (`current = back.pop()`), trả về `Đang đọc: <current>`.
- **Bẫy 5 (Quay lại khi không có bài)**: `back` rỗng -> trả về `Lỗi: Không có bài để quay lại`.

### Chức năng 4 — Tiến tới
- **Input**: Không.
- **Trường hợp thường & Bẫy 3 (Thứ tự LIFO)**: Nếu `forward` không rỗng, đẩy `current` hiện tại vào cuối `back` (`back.append(current)`), lấy bài vừa rời đi ở đỉnh `forward` (`current = forward.pop()`), trả về `Đang đọc: <current>`.
- **Bẫy 5 (Tiến tới khi không có bài)**: `forward` rỗng -> trả về `Lỗi: Không có bài để tiến tới`.

### Chức năng 5 — Xem lịch sử (Menu phụ)
- **Input**: Lựa chọn menu phụ (`1` — Danh sách quay lại, `2` — Danh sách tiến tới).
- **Trường hợp thường & Bẫy 3 (Bài sẽ tới trước đứng trước)**:
  - Chọn `1`: Hiển thị các phần tử trong `back` theo thứ tự từ cuối về đầu (`reversed(back)`), ngăn cách bởi ` -> ` (ví dụ: `Lịch sử quay lại: A201 -> A100`). Nếu `back` rỗng: `Lịch sử quay lại: (trống)`.
  - Chọn `2`: Hiển thị các phần tử trong `forward` theo thứ tự từ đỉnh về đáy (`reversed(forward)`), ngăn cách bởi ` -> ` (ví dụ: `Lịch sử tiến tới: A202 -> A203`). Nếu `forward` rỗng: `Lịch sử tiến tới: (trống)`.
- **Bẫy 4 (Xem không làm đổi)**: Chỉ duyệt bản sao đảo ngược (`reversed(...)`), tuyệt đối không `pop()` hay làm thay đổi `back`, `forward`, `current`.
- **Bẫy 5 (Menu phụ sai)**: Nhập khác `1` hoặc `2` -> trả về `Lỗi: Lựa chọn lịch sử không hợp lệ. Vui lòng chọn 1 hoặc 2.`.

### Chức năng 6 — Thoát & Nhập menu chính sai (Bẫy 5)
- Chọn `6`: Thoát chương trình an toàn.
- Nhập sai lựa chọn menu chính (không thuộc `1`–`6`): in `Lỗi: Lựa chọn không hợp lệ. Vui lòng chọn từ 1 đến 6.` và tiếp tục vòng lặp.

---

## 2. Luồng chương trình (Mã giả)

```text
Khởi tạo reader = Reader()  # current = "A100", back = deque(maxlen=5), forward = []

Lặp vô hạn:
    In menu chính (1..6)
    Đọc choice = input("Chọn chức năng (1-6): ").strip()
    Nếu choice == "1":
        In "Đang đọc: " + reader.current
    Ngược lại nếu choice == "2":
        Đọc raw_code = input("Mã bài: ")
        Gọi open_article(reader, raw_code) -> In kết quả hoặc thông báo lỗi
    Ngược lại nếu choice == "3":
        Gọi go_back(reader) -> In kết quả hoặc "Lỗi: Không có bài để quay lại"
    Ngược lại nếu choice == "4":
        Gọi go_forward(reader) -> In kết quả hoặc "Lỗi: Không có bài để tiến tới"
    Ngược lại nếu choice == "5":
        In menu phụ:
            1. Danh sách quay lại
            2. Danh sách tiến tới
        Đọc sub_choice = input("Chọn loại lịch sử (1-2): ").strip()
        Gọi view_history(reader, sub_choice) -> In danh sách hoặc lỗi menu phụ
    Ngược lại nếu choice == "6":
        Thoát vòng lặp
    Ngược lại:
        In "Lỗi: Lựa chọn không hợp lệ. Vui lòng chọn từ 1 đến 6."
```

---

## 3. Trạng thái `current`, `back`, `forward` sau từng thao tác của màn hình mẫu

Quy ước biểu diễn:
- `back`: `[cũ nhất, ..., gần nhất]` (bên phải là phần tử sẽ quay lại trước).
- `forward`: `[đáy, ..., đỉnh]` (bên phải là phần tử sẽ tiến tới trước).

- **Khởi tạo ban đầu**:
  - `current`: `"A100"`
  - `back`: `[]`
  - `forward`: `[]`

1. **Chọn `3` (Quay lại)**:
   - `back` đang rỗng -> Output: `Lỗi: Không có bài để quay lại`
   - `current`: `"A100"`
   - `back`: `[]`
   - `forward`: `[]`

2. **Chọn `2`, nhập `a201` (Mở bài)**:
   - Chuẩn hóa thành `"A201"`, đẩy `"A100"` vào `back`, cập nhật `current = "A201"`, xóa `forward`.
   - Output: `Đang đọc: A201`
   - `current`: `"A201"`
   - `back`: `["A100"]`
   - `forward`: `[]`

3. **Chọn `2`, nhập `A202` (Mở bài)**:
   - Đẩy `"A201"` vào `back`, cập nhật `current = "A202"`, xóa `forward`.
   - Output: `Đang đọc: A202`
   - `current`: `"A202"`
   - `back`: `["A100", "A201"]`
   - `forward`: `[]`

4. **Chọn `2`, nhập `A202` (Mở lại bài đang đọc)**:
   - Trùng với `current` (`"A202"`) -> Output: `Lỗi: Bạn đang đọc bài A202`
   - `current`: `"A202"`
   - `back`: `["A100", "A201"]`
   - `forward`: `[]`

---

## 4. Vì sao xóa phần tử đầu `list` mỗi lần đầy là chậm và dễ sai; cơ chế của `deque(maxlen=5)` và Big-O

### Vì sao xóa phần tử đầu `list` (`pop(0)`) chậm và dễ sai?
1. **Chậm (`O(n)`)**: Python `list` là mảng động lưu trữ liên tiếp trong bộ nhớ. Khi gọi `list.pop(0)`, toàn bộ `n - 1` phần tử phía sau phải dịch sang trái 1 vị trí để lấp chỗ trống, tốn thời gian tuyến tính **O(n)** (dù `n = 5` nhỏ về hằng số nhưng về mặt cấu trúc dữ liệu là kém tối ưu và không mở rộng được khi tăng giới hạn lịch sử).
2. **Dễ sai logic**: Lập trình viên tự quản lý ngưỡng độ dài dễ mắc lỗi lệch chỉ số (off-by-one: kiểm tra `>` thay vì `>=`), xóa nhầm cuối danh sách (`pop()` thay vì `pop(0)` — làm mất chính bài vừa đọc thay vì bài cũ nhất), hoặc quên xóa khi thêm từ nhánh `go_forward` sang `back`.

### `deque(maxlen=5)` làm gì khi `append` lúc đã đủ 5 phần tử?
- `collections.deque` được cài đặt dưới dạng danh sách liên kết đôi các khối bộ nhớ (doubly-linked list of blocks / circular buffer).
- Khi `len(deque) == 5` và gọi `deque.append(x)`, `deque` **tự động loại bỏ (pop) phần tử ở đầu trái (`popleft`)** và chèn `x` vào đầu phải trong một thao tác nguyên tử ở tầng C, đảm bảo độ dài không bao giờ vượt quá `5` và bài mới nhất luôn nằm ở cuối.

### Bảng độ phức tạp thời gian (Big-O) các thao tác
- `back.append(x)` trên `deque(maxlen=5)`: **O(1)**
- `back.pop()` trên `deque(maxlen=5)`: **O(1)**
- `forward.append(x)` trên `list`: **O(1)** (amortized)
- `forward.pop()` trên `list`: **O(1)**
- `forward.clear()` trên `list`: **O(1)** (hoặc **O(k)** theo số phần tử giải phóng tham chiếu, với `k <= 5` là **O(1)**)
- `check_code(code)`: **O(1)** (chuỗi cố định 4 ký tự)
- Xem lịch sử (`reversed(back)` / `reversed(forward)`): **O(k)** với `k` là số phần tử hiện có trong danh sách.
