# Kết quả đối chiếu & kiểm chứng thuật toán (N2)

- **Số file test hợp lệ đã chạy:** 5 (easy_01.json, easy_02.json, easy_03.json, easy_04.json, sample_spec.json)
- **Số file test INVALID bỏ qua khi chạy solver:** 0

## 1. Đối chiếu `BFS ≡ UCS` (`cost_mode = uniform`)

| Test case | BFS status | BFS len/cost | UCS status | UCS len/cost | Khớp tối ưu |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `easy_01.json` | SOLVED | 2 / 2 | SOLVED | 2 / 2 | Đạt |
| `easy_02.json` | SOLVED | 3 / 3 | SOLVED | 3 / 3 | Đạt |
| `easy_03.json` | SOLVED | 3 / 3 | SOLVED | 3 / 3 | Đạt |
| `easy_04.json` | SOLVED | 4 / 4 | SOLVED | 4 / 4 | Đạt |
| `sample_spec.json` | SOLVED | 3 / 3 | SOLVED | 3 / 3 | Đạt |

**Kết luận:** BFS và UCS (uniform) cho cùng độ dài và tổng chi phí tối ưu trên toàn bộ test.

## 2. So sánh `A*(h)` vs `A*(h=0)` vs `UCS`

| Test case | Cost mode | UCS cost (exp/gen) | A*(h=0) cost (exp/gen) | A*(h) cost (exp/gen) | Admissible & Giảm mở rộng |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `easy_01.json` | `uniform` | 2 (5/5) | 2 (5/5) | 2 (5/5) | Tối ưu & <= expanded |
| `easy_01.json` | `distance` | 4 (5/5) | 4 (5/5) | 4 (5/5) | Tối ưu & <= expanded |
| `easy_01.json` | `vehicle_length` | 3 (5/5) | 3 (5/5) | 3 (5/5) | Tối ưu & <= expanded |
| `easy_02.json` | `uniform` | 3 (21/25) | 3 (21/25) | 3 (8/21) | Tối ưu & <= expanded |
| `easy_02.json` | `distance` | 5 (19/23) | 5 (19/23) | 5 (13/23) | Tối ưu & <= expanded |
| `easy_02.json` | `vehicle_length` | 5 (19/23) | 5 (19/23) | 5 (10/21) | Tối ưu & <= expanded |
| `easy_03.json` | `uniform` | 3 (49/91) | 3 (49/91) | 3 (10/45) | Tối ưu & <= expanded |
| `easy_03.json` | `distance` | 7 (72/92) | 7 (72/92) | 7 (52/78) | Tối ưu & <= expanded |
| `easy_03.json` | `vehicle_length` | 5 (31/77) | 5 (31/77) | 5 (16/49) | Tối ưu & <= expanded |
| `easy_04.json` | `uniform` | 4 (117/161) | 4 (117/161) | 4 (13/74) | Tối ưu & <= expanded |
| `easy_04.json` | `distance` | 8 (137/160) | 8 (137/160) | 8 (92/172) | Tối ưu & <= expanded |
| `easy_04.json` | `vehicle_length` | 8 (93/144) | 8 (93/144) | 8 (32/105) | Tối ưu & <= expanded |
| `sample_spec.json` | `uniform` | 3 (21/25) | 3 (21/25) | 3 (8/21) | Tối ưu & <= expanded |
| `sample_spec.json` | `distance` | 6 (19/23) | 6 (19/23) | 6 (12/21) | Tối ưu & <= expanded |
| `sample_spec.json` | `vehicle_length` | 5 (17/23) | 5 (17/23) | 5 (9/21) | Tối ưu & <= expanded |

## 3. Phân tích `UCS` qua 3 chế độ chi phí

| Test case | `uniform` (len/cost) | `distance` (len/cost) | `vehicle_length` (len/cost) |
| :--- | :--- | :--- | :--- |
| `easy_01.json` | 2 / 2 | 2 / 4 | 2 / 3 |
| `easy_02.json` | 3 / 3 | 3 / 5 | 3 / 5 |
| `easy_03.json` | 3 / 3 | 3 / 7 | 3 / 5 |
| `easy_04.json` | 4 / 4 | 4 / 8 | 4 / 8 |
| `sample_spec.json` | 3 / 3 | 3 / 6 | 3 / 5 |

## 4. Nhận xét `DFS` (tính không tối ưu & giới hạn `max_depth`)

| Test case | Cost mode | DFS status | DFS len/cost | Optimal cost (UCS) | Ghi chú |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `easy_01.json` | `uniform` | SOLVED | 2 / 2 | 2 | Bằng tối ưu |
| `easy_02.json` | `uniform` | SOLVED | 8 / 8 | 3 | Không tối ưu (+5) |
| `easy_03.json` | `uniform` | SOLVED | 21 / 21 | 3 | Không tối ưu (+18) |
| `easy_04.json` | `uniform` | SOLVED | 42 / 42 | 4 | Không tối ưu (+38) |
| `sample_spec.json` | `uniform` | SOLVED | 6 / 6 | 3 | Không tối ưu (+3) |
