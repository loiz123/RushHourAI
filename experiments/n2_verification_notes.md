# Kết quả đối chiếu & kiểm chứng thuật toán (N2)

- **Số file test hợp lệ đã chạy:** 15 (easy_01.json, easy_02.json, easy_03.json, easy_04.json, hard_01.json, hard_02.json, hard_03.json, hard_04.json, medium_01.json, medium_02.json, medium_03.json, medium_04.json, sample_spec.json, unsolvable_01.json, unsolvable_02.json)
- **Số file test INVALID bỏ qua khi chạy solver:** 2

Các file `INVALID`:
- `invalid_01.json`: Vehicle 'A' overlaps with 'X' at (2, 2).
- `invalid_02.json`: Target vehicle 'X' is on row 1, but exit is on row 2.

## 1. Đối chiếu `BFS ≡ UCS` (`cost_mode = uniform`)

| Test case | BFS status | BFS len/cost | UCS status | UCS len/cost | Khớp tối ưu |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `easy_01.json` | SOLVED | 2 / 2 | SOLVED | 2 / 2 | Đạt |
| `easy_02.json` | SOLVED | 3 / 3 | SOLVED | 3 / 3 | Đạt |
| `easy_03.json` | SOLVED | 3 / 3 | SOLVED | 3 / 3 | Đạt |
| `easy_04.json` | SOLVED | 4 / 4 | SOLVED | 4 / 4 | Đạt |
| `hard_01.json` | SOLVED | 8 / 8 | SOLVED | 8 / 8 | Đạt |
| `hard_02.json` | SOLVED | 20 / 20 | SOLVED | 20 / 20 | Đạt |
| `hard_03.json` | SOLVED | 11 / 11 | SOLVED | 11 / 11 | Đạt |
| `hard_04.json` | SOLVED | 6 / 6 | SOLVED | 6 / 6 | Đạt |
| `medium_01.json` | SOLVED | 5 / 5 | SOLVED | 5 / 5 | Đạt |
| `medium_02.json` | SOLVED | 4 / 4 | SOLVED | 4 / 4 | Đạt |
| `medium_03.json` | SOLVED | 5 / 5 | SOLVED | 5 / 5 | Đạt |
| `medium_04.json` | SOLVED | 5 / 5 | SOLVED | 5 / 5 | Đạt |
| `sample_spec.json` | SOLVED | 3 / 3 | SOLVED | 3 / 3 | Đạt |
| `unsolvable_01.json` | UNSOLVABLE | 0 / 0 | UNSOLVABLE | 0 / 0 | Đạt |
| `unsolvable_02.json` | UNSOLVABLE | 0 / 0 | UNSOLVABLE | 0 / 0 | Đạt |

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
| `hard_01.json` | `uniform` | 8 (2312/2922) | 8 (2312/2922) | 8 (497/1087) | Tối ưu & <= expanded |
| `hard_01.json` | `distance` | 18 (3241/3452) | 18 (3241/3452) | 18 (2459/3024) | Tối ưu & <= expanded |
| `hard_01.json` | `vehicle_length` | 18 (1910/2598) | 18 (1910/2598) | 18 (1094/1769) | Tối ưu & <= expanded |
| `hard_02.json` | `uniform` | 20 (1575/1663) | 20 (1575/1663) | 20 (1418/1699) | Tối ưu & <= expanded |
| `hard_02.json` | `distance` | 35 (1563/1626) | 35 (1563/1626) | 35 (1494/1556) | Tối ưu & <= expanded |
| `hard_02.json` | `vehicle_length` | 47 (1568/1642) | 47 (1568/1642) | 47 (1508/1596) | Tối ưu & <= expanded |
| `hard_03.json` | `uniform` | 11 (2121/2298) | 11 (2121/2298) | 11 (1363/2095) | Tối ưu & <= expanded |
| `hard_03.json` | `distance` | 20 (2229/2410) | 20 (2229/2410) | 20 (2020/2147) | Tối ưu & <= expanded |
| `hard_03.json` | `vehicle_length` | 25 (2037/2193) | 25 (2037/2193) | 25 (1850/2036) | Tối ưu & <= expanded |
| `hard_04.json` | `uniform` | 6 (3610/5874) | 6 (3610/5874) | 6 (46/296) | Tối ưu & <= expanded |
| `hard_04.json` | `distance` | 10 (4932/7602) | 10 (4932/7602) | 10 (699/2227) | Tối ưu & <= expanded |
| `hard_04.json` | `vehicle_length` | 12 (2195/4371) | 12 (2195/4371) | 12 (318/1105) | Tối ưu & <= expanded |
| `medium_01.json` | `uniform` | 5 (144/177) | 5 (144/177) | 5 (27/107) | Tối ưu & <= expanded |
| `medium_01.json` | `distance` | 11 (141/162) | 11 (141/162) | 11 (134/144) | Tối ưu & <= expanded |
| `medium_01.json` | `vehicle_length` | 10 (138/158) | 10 (138/158) | 10 (77/135) | Tối ưu & <= expanded |
| `medium_02.json` | `uniform` | 4 (411/569) | 4 (411/569) | 4 (19/127) | Tối ưu & <= expanded |
| `medium_02.json` | `distance` | 7 (407/569) | 7 (407/569) | 7 (99/345) | Tối ưu & <= expanded |
| `medium_02.json` | `vehicle_length` | 9 (214/411) | 9 (214/411) | 9 (64/248) | Tối ưu & <= expanded |
| `medium_03.json` | `uniform` | 5 (349/475) | 5 (349/475) | 5 (29/117) | Tối ưu & <= expanded |
| `medium_03.json` | `distance` | 11 (469/568) | 11 (469/568) | 11 (270/398) | Tối ưu & <= expanded |
| `medium_03.json` | `vehicle_length` | 10 (226/379) | 10 (226/379) | 10 (89/220) | Tối ưu & <= expanded |
| `medium_04.json` | `uniform` | 5 (2414/3568) | 5 (2414/3568) | 5 (58/409) | Tối ưu & <= expanded |
| `medium_04.json` | `distance` | 9 (2588/3367) | 9 (2588/3367) | 9 (747/2262) | Tối ưu & <= expanded |
| `medium_04.json` | `vehicle_length` | 12 (1387/2672) | 12 (1387/2672) | 12 (483/1454) | Tối ưu & <= expanded |
| `sample_spec.json` | `uniform` | 3 (21/25) | 3 (21/25) | 3 (8/21) | Tối ưu & <= expanded |
| `sample_spec.json` | `distance` | 6 (19/23) | 6 (19/23) | 6 (12/21) | Tối ưu & <= expanded |
| `sample_spec.json` | `vehicle_length` | 5 (17/23) | 5 (17/23) | 5 (9/21) | Tối ưu & <= expanded |
| `unsolvable_01.json` | `uniform` | 0 (6/5) | 0 (6/5) | 0 (6/5) | Tối ưu & <= expanded |
| `unsolvable_01.json` | `distance` | 0 (6/5) | 0 (6/5) | 0 (6/5) | Tối ưu & <= expanded |
| `unsolvable_01.json` | `vehicle_length` | 0 (6/5) | 0 (6/5) | 0 (6/5) | Tối ưu & <= expanded |
| `unsolvable_02.json` | `uniform` | 0 (2/1) | 0 (2/1) | 0 (2/1) | Tối ưu & <= expanded |
| `unsolvable_02.json` | `distance` | 0 (2/1) | 0 (2/1) | 0 (2/1) | Tối ưu & <= expanded |
| `unsolvable_02.json` | `vehicle_length` | 0 (2/1) | 0 (2/1) | 0 (2/1) | Tối ưu & <= expanded |

## 3. Phân tích `UCS` qua 3 chế độ chi phí

| Test case | `uniform` (len/cost) | `distance` (len/cost) | `vehicle_length` (len/cost) |
| :--- | :--- | :--- | :--- |
| `easy_01.json` | 2 / 2 | 2 / 4 | 2 / 3 |
| `easy_02.json` | 3 / 3 | 3 / 5 | 3 / 5 |
| `easy_03.json` | 3 / 3 | 3 / 7 | 3 / 5 |
| `easy_04.json` | 4 / 4 | 4 / 8 | 4 / 8 |
| `hard_01.json` | 8 / 8 | 8 / 18 | 8 / 18 |
| `hard_02.json` | 20 / 20 | 21 / 35 | 20 / 47 |
| `hard_03.json` | 11 / 11 | 12 / 20 | 11 / 25 |
| `hard_04.json` | 6 / 6 | 6 / 10 | 6 / 12 |
| `medium_01.json` | 5 / 5 | 5 / 11 | 5 / 10 |
| `medium_02.json` | 4 / 4 | 4 / 7 | 4 / 9 |
| `medium_03.json` | 5 / 5 | 5 / 11 | 5 / 10 |
| `medium_04.json` | 5 / 5 | 5 / 9 | 5 / 12 |
| `sample_spec.json` | 3 / 3 | 3 / 6 | 3 / 5 |
| `unsolvable_01.json` | 0 / 0 | 0 / 0 | 0 / 0 |
| `unsolvable_02.json` | 0 / 0 | 0 / 0 | 0 / 0 |

## 4. Nhận xét `DFS` (tính không tối ưu & giới hạn `max_depth`)

| Test case | Cost mode | DFS status | DFS len/cost | Optimal cost (UCS) | Ghi chú |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `easy_01.json` | `uniform` | SOLVED | 2 / 2 | 2 | Bằng tối ưu |
| `easy_02.json` | `uniform` | SOLVED | 8 / 8 | 3 | Không tối ưu (+5) |
| `easy_03.json` | `uniform` | SOLVED | 21 / 21 | 3 | Không tối ưu (+18) |
| `easy_04.json` | `uniform` | SOLVED | 42 / 42 | 4 | Không tối ưu (+38) |
| `hard_01.json` | `uniform` | SOLVED | 80 / 80 | 8 | Không tối ưu (+72) |
| `hard_02.json` | `uniform` | SOLVED | 80 / 80 | 20 | Không tối ưu (+60) |
| `hard_03.json` | `uniform` | SOLVED | 80 / 80 | 11 | Không tối ưu (+69) |
| `hard_04.json` | `uniform` | SOLVED | 80 / 80 | 6 | Không tối ưu (+74) |
| `medium_01.json` | `uniform` | SOLVED | 24 / 24 | 5 | Không tối ưu (+19) |
| `medium_02.json` | `uniform` | SOLVED | 80 / 80 | 4 | Không tối ưu (+76) |
| `medium_03.json` | `uniform` | SOLVED | 80 / 80 | 5 | Không tối ưu (+75) |
| `medium_04.json` | `uniform` | SOLVED | 80 / 80 | 5 | Không tối ưu (+75) |
| `sample_spec.json` | `uniform` | SOLVED | 6 / 6 | 3 | Không tối ưu (+3) |
| `unsolvable_01.json` | `uniform` | UNSOLVABLE | 0 / 0 | 0 | UNSOLVABLE |
| `unsolvable_02.json` | `uniform` | UNSOLVABLE | 0 / 0 | 0 | UNSOLVABLE |
