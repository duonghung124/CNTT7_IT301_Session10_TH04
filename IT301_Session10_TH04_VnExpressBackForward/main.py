"""Chương trình CLI mô phỏng nút Quay lại / Tiến tới của ứng dụng VnExpress."""

from doc_bao import (
    Reader,
    go_back,
    go_forward,
    open_article,
    view_current,
    view_history,
)


def print_main_menu() -> None:
    """In menu chức năng chính."""
    print("===== VNEXPRESS - ĐỌC BÁO =====")
    print("1. Xem bài đang đọc")
    print("2. Mở bài")
    print("3. Quay lại")
    print("4. Tiến tới")
    print("5. Xem lịch sử")
    print("6. Thoát")


def run_cli() -> None:
    """Vòng lặp điều khiển menu chính và menu phụ."""
    reader = Reader()
    first_round = True

    while True:
        if first_round:
            print_main_menu()
            first_round = False
        else:
            print()
            print("[menu chính]")

        choice = input("Chọn chức năng (1-6): ").strip()

        if choice == "1":
            print(view_current(reader))
        elif choice == "2":
            raw_code = input("Mã bài: ")
            print(open_article(reader, raw_code))
        elif choice == "3":
            print(go_back(reader))
        elif choice == "4":
            print(go_forward(reader))
        elif choice == "5":
            print("1. Danh sách quay lại")
            print("2. Danh sách tiến tới")
            sub_choice = input("Chọn loại lịch sử (1-2): ")
            print(view_history(reader, sub_choice))
        elif choice == "6":
            break
        else:
            print("Lỗi: Lựa chọn không hợp lệ. Vui lòng chọn từ 1 đến 6.")


if __name__ == "__main__":
    run_cli()
