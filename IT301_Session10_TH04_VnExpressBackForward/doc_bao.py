"""Module nghiệp vụ VnExpress Back Forward CLI."""

from collections import deque
from typing import Deque, List


def check_code(code: str) -> str:
    """Chuẩn hóa và kiểm tra mã bài báo (dạng A + 3 chữ số, ví dụ A100)."""
    if not isinstance(code, str):
        raise ValueError("mã bài không hợp lệ")
    cleaned = code.strip().upper()
    if len(cleaned) != 4 or cleaned[0] != "A" or not cleaned[1:].isdigit():
        raise ValueError("mã bài không hợp lệ")
    return cleaned


class Reader:
    """Lớp quản lý trạng thái đọc báo với lịch sử Quay lại và Tiến tới."""

    def __init__(self, initial_code: str = "A100") -> None:
        self.current: str = check_code(initial_code)
        self.back: Deque[str] = deque(maxlen=5)
        self.forward: List[str] = []


def view_current(reader: Reader) -> str:
    """Chức năng 1: Trả về thông tin bài báo đang đọc."""
    return f"Đang đọc: {reader.current}"


def open_article(reader: Reader, raw_code: str) -> str:
    """Chức năng 2: Mở một bài báo mới theo mã nhập vào."""
    try:
        code = check_code(raw_code)
    except ValueError:
        return "Lỗi: Mã bài không hợp lệ (phải có dạng A + 3 chữ số)."

    if code == reader.current:
        return f"Lỗi: Bạn đang đọc bài {reader.current}"

    reader.back.append(reader.current)
    reader.current = code
    reader.forward.clear()
    return f"Đang đọc: {reader.current}"


def go_back(reader: Reader) -> str:
    """Chức năng 3: Quay lại bài vừa đọc trước đó."""
    if not reader.back:
        return "Lỗi: Không có bài để quay lại"

    reader.forward.append(reader.current)
    reader.current = reader.back.pop()
    return f"Đang đọc: {reader.current}"


def go_forward(reader: Reader) -> str:
    """Chức năng 4: Tiến tới bài vừa rời đi bằng thao tác Quay lại."""
    if not reader.forward:
        return "Lỗi: Không có bài để tiến tới"

    reader.back.append(reader.current)
    reader.current = reader.forward.pop()
    return f"Đang đọc: {reader.current}"


def view_history(reader: Reader, sub_choice: str) -> str:
    """Chức năng 5: Xem danh sách quay lại (1) hoặc tiến tới (2), bài tới trước đứng trước."""
    choice = sub_choice.strip()
    if choice == "1":
        if not reader.back:
            return "Lịch sử quay lại: (trống)"
        items = " -> ".join(reversed(reader.back))
        return f"Lịch sử quay lại: {items}"

    if choice == "2":
        if not reader.forward:
            return "Lịch sử tiến tới: (trống)"
        items = " -> ".join(reversed(reader.forward))
        return f"Lịch sử tiến tới: {items}"

    return "Lỗi: Lựa chọn lịch sử không hợp lệ. Vui lòng chọn 1 hoặc 2."
