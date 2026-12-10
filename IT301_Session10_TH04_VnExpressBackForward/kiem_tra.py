"""Tệp kiểm thử tự động 5 mục cho VnExpress Back Forward CLI."""

import subprocess
import sys

from doc_bao import (
    Reader,
    check_code,
    go_back,
    go_forward,
    open_article,
    view_current,
    view_history,
)


def test_muc_1_init_and_check_code() -> None:
    """Mục 1: Kiểm tra khởi tạo Reader và hàm check_code."""
    reader = Reader()
    assert reader.current == "A100"
    assert reader.back.maxlen == 5
    assert len(reader.back) == 0
    assert reader.forward == []
    assert view_current(reader) == "Đang đọc: A100"

    assert check_code("a201") == "A201"
    assert check_code("  A999 ") == "A999"

    for bad in ["", "B100", "A12", "A1234", "A12X", "1234"]:
        try:
            check_code(bad)
            assert False, f"Mong đợi ValueError với mã: {bad!r}"
        except ValueError:
            pass


def test_muc_2_sample_screen_flow() -> None:
    """Mục 2: Kiểm tra luồng màn hình mẫu và thứ tự Quay lại / Tiến tới (Bẫy 3)."""
    reader = Reader()

    assert go_back(reader) == "Lỗi: Không có bài để quay lại"
    assert open_article(reader, "a201") == "Đang đọc: A201"
    assert open_article(reader, "A202") == "Đang đọc: A202"
    assert open_article(reader, "A202") == "Lỗi: Bạn đang đọc bài A202"

    # Bẫy 3: Quay lại lấy bài gần nhất trước, Tiến tới lấy bài vừa rời đi trước
    assert go_back(reader) == "Đang đọc: A201"
    assert go_back(reader) == "Đang đọc: A100"
    assert go_back(reader) == "Lỗi: Không có bài để quay lại"

    assert go_forward(reader) == "Đang đọc: A201"
    assert go_forward(reader) == "Đang đọc: A202"
    assert go_forward(reader) == "Lỗi: Không có bài để tiến tới"


def test_muc_3_trap_1_and_trap_2() -> None:
    """Mục 3: Kiểm tra Bẫy 1 (mở bài mới xóa forward) và Bẫy 2 (giới hạn 5 bài của back)."""
    reader = Reader()
    # Mở lần lượt A101 -> A106 (tổng 6 lần mở, đẩy A100..A105 vào back -> A100 rơi ra)
    for code in ["A101", "A102", "A103", "A104", "A105", "A106"]:
        assert open_article(reader, code) == f"Đang đọc: {code}"

    # Bẫy 2: back chỉ giữ 5 bài gần nhất A101..A105, bài cũ nhất A100 đã rơi khỏi lịch sử
    assert list(reader.back) == ["A101", "A102", "A103", "A104", "A105"]
    assert reader.current == "A106"

    # Quay lại 2 bước: A106 -> A105 -> A104 (forward có [A106, A105])
    assert go_back(reader) == "Đang đọc: A105"
    assert go_back(reader) == "Đang đọc: A104"
    assert reader.forward == ["A106", "A105"]

    # Bẫy 1: Mở bài mới A999 sau khi quay lại -> forward bị xóa sạch
    assert open_article(reader, "A999") == "Đang đọc: A999"
    assert reader.forward == []
    assert go_forward(reader) == "Lỗi: Không có bài để tiến tới"


def test_muc_4_history_non_mutating_and_bad_inputs() -> None:
    """Mục 4: Kiểm tra Bẫy 4 (xem lịch sử không làm đổi back/forward) và Bẫy 5 (nhập sai)."""
    reader = Reader()
    assert view_history(reader, "1") == "Lịch sử quay lại: (trống)"
    assert view_history(reader, "2") == "Lịch sử tiến tới: (trống)"

    open_article(reader, "A201")
    open_article(reader, "A202")
    open_article(reader, "A203")
    go_back(reader)  # current = A202, back = [A100, A201], forward = [A203]

    before_back = list(reader.back)
    before_forward = list(reader.forward)
    before_current = reader.current

    # Bẫy 4: Xem lịch sử 2 lần liên tiếp, bài tới trước đứng trước, không đổi trạng thái
    assert view_history(reader, "1") == "Lịch sử quay lại: A201 -> A100"
    assert view_history(reader, "1") == "Lịch sử quay lại: A201 -> A100"
    assert view_history(reader, "2") == "Lịch sử tiến tới: A203"
    assert view_history(reader, "2") == "Lịch sử tiến tới: A203"

    assert list(reader.back) == before_back
    assert list(reader.forward) == before_forward
    assert reader.current == before_current

    # Bẫy 5: Mã sai dạng, mở lại bài đang đọc (chữ thường), menu phụ sai
    assert open_article(reader, "XYZ").startswith("Lỗi:")
    assert open_article(reader, "a202") == "Lỗi: Bạn đang đọc bài A202"
    assert view_history(reader, "9").startswith("Lỗi:")


def test_muc_5_run_main_cli_subprocess() -> None:
    """Mục 5: Tự chạy main.py với chuỗi thao tác gồm cả dữ liệu sai và kiểm tra thông báo."""
    script_inputs = "\n".join(
        [
            "3",      # quay lại khi chưa có -> Lỗi: Không có bài để quay lại
            "9",      # menu chính sai
            "2",      # mở bài a201
            "a201",
            "2",      # mở bài A202
            "A202",
            "2",      # mở lại A202 -> Lỗi: Bạn đang đọc bài A202
            "A202",
            "2",      # mở bài sai mã
            "B999",
            "5",      # xem lịch sử quay lại
            "1",
            "5",      # menu phụ sai
            "7",
            "3",      # quay lại -> A201
            "4",      # tiến tới -> A202
            "4",      # tiến tới khi rỗng -> Lỗi: Không có bài để tiến tới
            "1",      # xem bài đang đọc
            "6",      # thoát
        ]
    ) + "\n"

    result = subprocess.run(
        [sys.executable, "main.py"],
        input=script_inputs,
        text=True,
        capture_output=True,
        timeout=10,
        check=False,
    )

    assert result.returncode == 0, f"main.py lỗi: {result.stderr}"
    out = result.stdout
    assert "Lỗi: Không có bài để quay lại" in out
    assert "Đang đọc: A201" in out
    assert "Đang đọc: A202" in out
    assert "Lỗi: Bạn đang đọc bài A202" in out
    assert "Lịch sử quay lại: A201 -> A100" in out
    assert "Lỗi: Không có bài để tiến tới" in out


def main() -> None:
    test_muc_1_init_and_check_code()
    print("[PASS] Mục 1: Khởi tạo Reader & check_code")
    test_muc_2_sample_screen_flow()
    print("[PASS] Mục 2: Màn hình mẫu & thứ tự Quay lại / Tiến tới")
    test_muc_3_trap_1_and_trap_2()
    print("[PASS] Mục 3: Bẫy 1 (xóa forward) & Bẫy 2 (deque maxlen=5)")
    test_muc_4_history_non_mutating_and_bad_inputs()
    print("[PASS] Mục 4: Bẫy 4 (xem không đổi) & Bẫy 5 (nhập sai)")
    test_muc_5_run_main_cli_subprocess()
    print("[PASS] Mục 5: Chạy thực tế main.py & kiểm tra thông báo")
    print("TẤT CẢ 5 MỤC KIỂM TRA ĐỀU ĐẠT!")


if __name__ == "__main__":
    main()
