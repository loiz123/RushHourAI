# P01 — Rush Hour Puzzle Solver

Đồ án môn **Nhập môn Trí tuệ nhân tạo**: mô hình hóa trò chơi **Rush Hour** thành bài toán tìm kiếm không gian trạng thái và tự hiện thực, so sánh 4 chiến lược tìm kiếm **BFS**, **DFS**, **UCS** và **A\***.

---

## 1. Giới thiệu nhóm thực hiện

- **Thời gian thực hiện:** 02/12/2026 – 13/12/2026
- **Repository:** https://github.com/loiz123/RushHourAI
- **Ngôn ngữ:** Python

| Vai trò | Thành viên | Phụ trách chính |
| :--- | :--- | :--- |
| **Người 1 (N1)** | Trần Đại Phát | Mô hình hóa (`vehicle.py`, `state.py`), đọc/kiểm tra dữ liệu (`parser.py`, `validator.py`), Game Engine (`engine.py`), thuật toán `bfs.py` |
| **Người 2 (N2)** | Bành Phát Thịnh | Thuật toán `dfs.py`, `ucs.py`, `astar.py`, hàm đánh giá `heuristic.py` và chứng minh tính admissible |
| **Người 3 (N3)** | *(Đang cập nhật)* | CLI `main.py`, bộ test (`tests/`), tích hợp `verify_solution`, benchmark & biểu đồ (`experiments/`), `outputs/` |

---

## 2. Đặc tả bài toán (P01)

- Bảng lưới kích thước $N \times N$ ($N = 6$ hoặc $N = 7$), tọa độ đánh số từ `0`.
- Mỗi xe dài `2` hoặc `3` ô, nằm ngang (`"H"`) hoặc dọc (`"V"`), chỉ trượt theo trục cố định qua các ô trống liên tiếp, không xoay và không chồng lấp.
- Xe mục tiêu (mặc định `"X"`) nằm ngang trên hàng thoát (`exit.row`) có cổng thoát ở mép phải (`exit.edge = "right"`).
- Trạng thái thắng (`Goal`): xe mục tiêu thực hiện hành động `EXIT` ra khỏi bảng qua cổng thoát.

---

## 3. Cấu trúc dự án

```text
RushHourAI/
├── Source/
│   ├── vehicle.py              # VehicleSpec, BoardSpec (chuẩn hóa thứ tự ID)
│   ├── state.py                # State bất biến & canonical_key()
│   ├── validator.py            # Kiểm tra schema & luật hợp lệ (INVALID)
│   ├── parser.py               # Đọc & parse JSON thành (BoardSpec, State)
│   ├── engine.py               # actions(), result(), is_goal(), verify_solution()
│   ├── search_utils.py         # SearchLimits, SearchResult, action_cost(), ResourceTracker
│   └── algorithms/
│       ├── bfs.py              # Breadth-First Search (N1)
│       ├── dfs.py              # Depth-First Search chống chu trình & giới hạn độ sâu (N2)
│       ├── ucs.py              # Uniform Cost Search với heapq & đa chế độ cost (N2)
│       ├── astar.py            # A* Search hỗ trợ h(s) và h=0 (N2)
│       └── heuristic.py        # blocking_cars_heuristic & zero_heuristic (N2)
├── tests/
│   ├── sample_spec.json        # Cấu hình mẫu từ đề P01
│   ├── test_engine.py          # Unit test engine, parser, validator (6 tests)
│   ├── test_search_utils.py    # Unit test search_utils (3 tests)
│   ├── test_bfs.py             # Unit test BFS & đối chiếu 4 solver (6 tests)
│   └── test_n2_algorithms.py   # Unit test DFS, UCS, A*, Heuristic (7 tests)
├── docs/                       # Tài liệu tổng hợp tiến độ & kế hoạch
├── experiments/                # Kết quả đối chiếu & benchmark (sẽ cập nhật ở GĐ 3)
├── outputs/                    # Kết quả JSON chạy từ CLI (sẽ cập nhật ở GĐ 2–3)
├── main.py                     # CLI chạy thuật toán (N3 - đang hoàn thiện)
└── requirements.txt            # Thư viện phụ thuộc
```

---

## 4. Schema Input JSON

```json
{
  "size": 6,
  "target": "X",
  "exit": {"edge": "right", "row": 2},
  "vehicles": [
    {"id": "X", "orientation": "H", "row": 2, "col": 0, "length": 2},
    {"id": "B", "orientation": "V", "row": 1, "col": 2, "length": 2}
  ]
}
```

- `size`: số nguyên `6` hoặc `7`.
- `target`: ID xe mục tiêu (bắt buộc hướng `"H"` và nằm cùng hàng với `exit.row`).
- `exit`: `{"edge": "right", "row": <0..size-1>}`.
- `vehicles`: danh sách xe gồm `id`, `orientation` (`"H"`/`"V"`), `row`, `col`, `length` (`2`/`3`), không trùng ID, không vượt biên và không chồng lấp.

---

## 5. Chạy kiểm thử hiện tại

Từ thư mục `RushHourAI/`, chạy toàn bộ unit test hiện có:

```bash
python -m unittest discover -s tests -v
```

Trạng thái hiện tại: **22/22 unit tests PASSED** (bao gồm engine, validator, parser, search_utils, BFS, DFS, UCS, A* và heuristic).
