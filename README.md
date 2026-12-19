# Công cụ chuyển đổi prefix – Nhóm 18

Bài tập lớn môn **Mạng máy tính căn bản (NEES330380)**, nhóm 18, đề 18: *Khoa CNTT trường đại học* (Packet Tracer).
Phần **công cụ lập trình (CLO4)**: nhập prefix thì ra subnet mask và số host, và ngược lại; chạy trên bảng quy hoạch IP của nhóm.

## Chạy

Cần Python 3.8 trở lên, chỉ dùng thư viện chuẩn, không phải cài thêm gì.

```bash
python prefix_tool.py --prefix 26                       # prefix -> subnet mask, số host
python prefix_tool.py --mask 255.255.255.192            # subnet mask -> prefix, số host
python prefix_tool.py --hosts 50                        # số host -> prefix (cộng 20% dự phòng)
python prefix_tool.py --hosts 50 --khong-du-phong       # không cộng dự phòng
python prefix_tool.py --bang 16 30                      # bảng tra /16 đến /30
python prefix_tool.py --kiem-tra du_lieu_nhom18.csv     # kiểm tra bảng quy hoạch của nhóm
python prefix_tool.py                                   # không tham số: mở menu
```

Trên macOS/Linux có thể phải gõ `python3` thay cho `python`.

## Quy tắc tính (theo đề)

- Số host dùng được của subnet: `2^(32 − prefix) − 2`.
- Cộng 20% dự phòng, làm tròn lên: 12 × 1,2 = 14,4 → 15 host; 50 → 60 host.
- Chọn prefix nhỏ nhất đủ chỗ: 60 host → /27 chỉ có 30 (không đủ) → chọn /26 (62 host).
- Gateway nằm trong phần dự phòng, không cộng thêm.

## Dữ liệu

| File | Nội dung |
|---|---|
| `du_lieu_nhom18.csv` | Bảng quy hoạch IPv4 của nhóm 18 từ khối `10.18.0.0/23` (Lab1–4, Giảng viên, Server, link R1–R2) |
| `du_lieu_thu/bang_co_loi.csv` | Bảng cố ý sai để thử chức năng báo lỗi (thiếu host, sai địa chỉ mạng, chưa tối ưu, ngoài khối, chồng lấn) |

Cột của file CSV: `mang, vlan, so_host, du_phong (co/khong), network, prefix, gateway`.

Lệnh `--kiem-tra` kiểm tra từng dòng: đủ host sau dự phòng, prefix tối ưu, network đúng là địa chỉ mạng, nằm trong khối được cấp, gateway thuộc dải host; và kiểm tra các subnet không chồng lấn nhau.

## Kiểm thử

```bash
python -m unittest -v
```

7 ca kiểm thử, gồm các ví dụ trong đề (12 → 15 host, 25 → 30 host → /27) và bảng của nhóm.

## Kết quả trên dữ liệu nhóm

```
$ python prefix_tool.py --kiem-tra du_lieu_nhom18.csv
...
  Khối 10.18.0.0/23: dùng 356/512 địa chỉ, còn trống 156
  => Cả 7 subnet đều ĐẠT, không chồng lấn, nằm trong khối được cấp.
```
