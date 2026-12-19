#!/usr/bin/env python3
"""Công cụ chuyển đổi prefix - Nhóm 18, đề 18 (Mạng máy tính căn bản).

Chuyển đổi qua lại giữa prefix, subnet mask và số host, rồi kiểm tra
bảng quy hoạch IP của nhóm.

Cách dùng:
    python prefix_tool.py --prefix 26
    python prefix_tool.py --mask 255.255.255.192
    python prefix_tool.py --hosts 50
    python prefix_tool.py --hosts 50 --khong-du-phong
    python prefix_tool.py --bang 16 30
    python prefix_tool.py --kiem-tra du_lieu_nhom18.csv
    python prefix_tool.py            (không tham số: mở menu)

Chỉ dùng thư viện chuẩn của Python 3 (không cần cài thêm).
"""

import argparse
import csv
import ipaddress
import math
import sys

TI_LE_DU_PHONG = 0.2  # đề yêu cầu cộng 20% dự phòng, làm tròn lên


# ---------------------------------------------------------------- chuyển đổi

def doc_prefix(chuoi):
    """Nhận '26' hoặc '/26', trả về số nguyên 0..32."""
    chuoi = str(chuoi).strip().lstrip("/")
    if not chuoi.isdigit():
        raise ValueError(f"Prefix không hợp lệ: {chuoi!r}")
    p = int(chuoi)
    if not 0 <= p <= 32:
        raise ValueError(f"Prefix phải nằm trong 0..32, nhận được /{p}")
    return p


def prefix_sang_mask(p):
    """/26 -> '255.255.255.192'."""
    gia_tri = (0xFFFFFFFF << (32 - p)) & 0xFFFFFFFF if p else 0
    return str(ipaddress.IPv4Address(gia_tri))


def mask_sang_prefix(mask):
    """'255.255.255.192' -> 26. Báo lỗi nếu các bit 1 không liền nhau."""
    try:
        gia_tri = int(ipaddress.IPv4Address(mask.strip()))
    except ipaddress.AddressValueError:
        raise ValueError(f"Subnet mask không hợp lệ: {mask!r}")
    nhi_phan = format(gia_tri, "032b")
    if "01" in nhi_phan:
        raise ValueError(f"Subnet mask không hợp lệ (bit 1 không liền nhau): {mask}")
    return nhi_phan.count("1")


def so_host_dung_duoc(p):
    """Số host dùng được = 2^(32-p) - 2. /31 và /32 không có host theo cách tính của đề."""
    return max(2 ** (32 - p) - 2, 0)


def thong_tin_prefix(p):
    """Mọi thông số của một prefix, dùng chung cho các lệnh."""
    mask = prefix_sang_mask(p)
    wildcard = str(ipaddress.IPv4Address(int(ipaddress.IPv4Address(mask)) ^ 0xFFFFFFFF))
    return {
        "prefix": p,
        "mask": mask,
        "wildcard": wildcard,
        "nhi_phan": ".".join(format(int(o), "08b") for o in mask.split(".")),
        "tong_dia_chi": 2 ** (32 - p),
        "host": so_host_dung_duoc(p),
    }


def host_sau_du_phong(so_host, du_phong=True):
    """50 -> 60 (cộng 20%, làm tròn lên). Ví dụ của đề: 12 -> 15, 25 -> 30."""
    if so_host < 1:
        raise ValueError("Số host phải lớn hơn 0")
    if not du_phong:
        return so_host
    # round(…, 6) tránh lỗi số thực: 25 * 1.2 = 30.000000000000004
    return math.ceil(round(so_host * (1 + TI_LE_DU_PHONG), 6))


def prefix_cho_so_host(so_host):
    """Prefix lớn nhất (subnet nhỏ nhất) có số host dùng được >= so_host."""
    for p in range(30, -1, -1):
        if so_host_dung_duoc(p) >= so_host:
            return p
    raise ValueError(f"Không có subnet IPv4 nào chứa được {so_host} host")


# ---------------------------------------------------------------- kiểm tra bảng nhóm

def doc_csv(duong_dan):
    with open(duong_dan, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def kiem_tra_bang(dong_du_lieu, khoi_cap):
    """Kiểm tra từng subnet trong bảng quy hoạch.

    Mỗi dòng cần các cột: mang, so_host, du_phong (co/khong), network, prefix, gateway.
    Trả về (danh sách kết quả từng dòng, danh sách lỗi chung).
    """
    khoi = ipaddress.ip_network(khoi_cap)
    ket_qua, loi_chung, cac_subnet = [], [], []
    for dong in dong_du_lieu:
        ten = dong["mang"].strip()
        so_host = int(dong["so_host"])
        co_du_phong = dong.get("du_phong", "co").strip().lower() in ("co", "có", "yes", "1")
        p = doc_prefix(dong["prefix"])
        loi = []
        try:
            net = ipaddress.ip_network(f'{dong["network"].strip()}/{p}')
        except ValueError:
            net = ipaddress.ip_network(f'{dong["network"].strip()}/{p}', strict=False)
            loi.append(f"{dong['network']} không phải địa chỉ mạng của /{p} (phải là {net.network_address})")
        can = host_sau_du_phong(so_host, co_du_phong)
        p_toi_uu = prefix_cho_so_host(can)
        if so_host_dung_duoc(p) < can:
            loi.append(f"/{p} chỉ có {so_host_dung_duoc(p)} host, cần {can}")
        elif p != p_toi_uu:
            loi.append(f"đủ chỗ nhưng chưa tối ưu, nên dùng /{p_toi_uu}")
        if not net.subnet_of(khoi):
            loi.append(f"nằm ngoài khối được cấp {khoi}")
        hosts = (net.network_address + 1, net.broadcast_address - 1) if p <= 30 else (None, None)
        gw = dong.get("gateway", "").strip()
        if gw and gw not in ("-", "–"):
            gw_ip = ipaddress.ip_address(gw)
            if not (hosts[0] <= gw_ip <= hosts[1]):
                loi.append(f"gateway {gw} không thuộc dải host")
        cac_subnet.append((ten, net))
        ket_qua.append({
            "mang": ten,
            "so_host": so_host,
            "can": can,
            "network": dong["network"].strip(),
            "prefix": p,
            "mask": prefix_sang_mask(p),
            "dai_host": f"{hosts[0]} - {hosts[1]}",
            "broadcast": str(net.broadcast_address),
            "dung_duoc": so_host_dung_duoc(p),
            "gateway": gw or "-",
            "loi": loi,
        })
    for i in range(len(cac_subnet)):
        for j in range(i + 1, len(cac_subnet)):
            (a, na), (b, nb) = cac_subnet[i], cac_subnet[j]
            if na.overlaps(nb):
                loi_chung.append(f"{a} ({na}) chồng lấn với {b} ({nb})")
    da_dung = sum(n.num_addresses for _, n in cac_subnet)
    loi_chung_tt = {"tong": khoi.num_addresses, "da_dung": da_dung, "con_trong": khoi.num_addresses - da_dung}
    return ket_qua, loi_chung, loi_chung_tt


# ---------------------------------------------------------------- in kết quả

def in_thong_tin(tt):
    print(f"  Prefix          : /{tt['prefix']}")
    print(f"  Subnet mask     : {tt['mask']}")
    print(f"  Dạng nhị phân   : {tt['nhi_phan']}")
    print(f"  Wildcard mask   : {tt['wildcard']}")
    print(f"  Tổng số địa chỉ : {tt['tong_dia_chi']}")
    print(f"  Số host dùng được (2^(32-p) - 2): {tt['host']}")


def lenh_prefix(gia_tri):
    print(f"== Đổi prefix /{doc_prefix(gia_tri)} sang subnet mask")
    in_thong_tin(thong_tin_prefix(doc_prefix(gia_tri)))


def lenh_mask(gia_tri):
    p = mask_sang_prefix(gia_tri)
    print(f"== Đổi subnet mask {gia_tri} sang prefix")
    in_thong_tin(thong_tin_prefix(p))


def lenh_hosts(so_host, du_phong=True):
    can = host_sau_du_phong(so_host, du_phong)
    p = prefix_cho_so_host(can)
    print(f"== Tìm prefix cho {so_host} host")
    if du_phong:
        print(f"  Cộng 20% dự phòng: {so_host} x 1,2 = {format(round(so_host * 1.2, 6), 'g').replace('.', ',')} -> làm tròn lên {can} host")
    nho_hon = p + 1
    if nho_hon <= 30:
        print(f"  /{nho_hon} chỉ có {so_host_dung_duoc(nho_hon)} host dùng được -> không đủ")
    print(f"  /{p} có {so_host_dung_duoc(p)} host dùng được >= {can} -> chọn /{p}")
    in_thong_tin(thong_tin_prefix(p))


def lenh_bang(tu, den):
    print(f"== Bảng chuyển đổi prefix /{tu} đến /{den}")
    print(f"  {'Prefix':<7}{'Subnet mask':<18}{'Tổng địa chỉ':>13}{'Host dùng được':>16}")
    for p in range(tu, den + 1):
        tt = thong_tin_prefix(p)
        print(f"  /{p:<6}{tt['mask']:<18}{tt['tong_dia_chi']:>13}{tt['host']:>16}")


def lenh_kiem_tra(duong_dan, khoi_cap):
    ket_qua, loi_chung, tong = kiem_tra_bang(doc_csv(duong_dan), khoi_cap)
    print(f"== Kiểm tra bảng quy hoạch {duong_dan} (khối được cấp {khoi_cap})")
    print(f"  {'Mạng':<14}{'Host':>5}{'Cần':>5}  {'Network':<16}{'Mask / Prefix':<23}"
          f"{'Dải host':<27}{'Broadcast':<14}{'Kết quả'}")
    so_loi = 0
    for r in ket_qua:
        ket_luan = "ĐẠT" if not r["loi"] else "SAI"
        so_loi += bool(r["loi"])
        print(f"  {r['mang']:<14}{r['so_host']:>5}{r['can']:>5}  {r['network']:<16}"
              f"{r['mask'] + ' /' + str(r['prefix']):<23}{r['dai_host']:<27}{r['broadcast']:<14}{ket_luan}")
        for loi in r["loi"]:
            print(f"      -> {loi}")
    for loi in loi_chung:
        print(f"  LỖI: {loi}")
    print(f"  Khối {khoi_cap}: dùng {tong['da_dung']}/{tong['tong']} địa chỉ, còn trống {tong['con_trong']}")
    if so_loi == 0 and not loi_chung:
        print(f"  => Cả {len(ket_qua)} subnet đều ĐẠT, không chồng lấn, nằm trong khối được cấp.")
    else:
        print(f"  => Có {so_loi + len(loi_chung)} lỗi cần sửa.")
    return 0 if so_loi == 0 and not loi_chung else 1


def menu():
    while True:
        print("\n=== CÔNG CỤ CHUYỂN ĐỔI PREFIX - NHÓM 18 ===")
        print("1. Prefix -> subnet mask, số host")
        print("2. Subnet mask -> prefix, số host")
        print("3. Số host -> prefix (có 20% dự phòng)")
        print("4. In bảng /16 đến /30")
        print("5. Kiểm tra bảng quy hoạch của nhóm (du_lieu_nhom18.csv)")
        print("0. Thoát")
        chon = input("Chọn: ").strip()
        try:
            if chon == "1":
                lenh_prefix(input("Nhập prefix (vd 26 hoặc /26): "))
            elif chon == "2":
                lenh_mask(input("Nhập subnet mask (vd 255.255.255.192): "))
            elif chon == "3":
                lenh_hosts(int(input("Nhập số host: ")))
            elif chon == "4":
                lenh_bang(16, 30)
            elif chon == "5":
                lenh_kiem_tra("du_lieu_nhom18.csv", "10.18.0.0/23")
            elif chon == "0":
                return
            else:
                print("Chọn từ 0 đến 5.")
        except (ValueError, FileNotFoundError) as e:
            print(f"Lỗi: {e}")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Chuyển đổi prefix <-> subnet mask <-> số host (Nhóm 18)")
    ap.add_argument("--prefix", help="prefix cần đổi, vd 26 hoặc /26")
    ap.add_argument("--mask", help="subnet mask cần đổi, vd 255.255.255.192")
    ap.add_argument("--hosts", type=int, help="số host cần, tìm prefix phù hợp")
    ap.add_argument("--khong-du-phong", action="store_true", help="dùng với --hosts: không cộng 20%% dự phòng")
    ap.add_argument("--bang", nargs=2, type=int, metavar=("TU", "DEN"), help="in bảng prefix từ TU đến DEN")
    ap.add_argument("--kiem-tra", metavar="CSV", help="kiểm tra bảng quy hoạch của nhóm")
    ap.add_argument("--khoi", default="10.18.0.0/23", help="khối IP được cấp (mặc định 10.18.0.0/23)")
    args = ap.parse_args(argv)
    try:
        if args.prefix:
            lenh_prefix(args.prefix)
        elif args.mask:
            lenh_mask(args.mask)
        elif args.hosts is not None:
            lenh_hosts(args.hosts, not args.khong_du_phong)
        elif args.bang:
            lenh_bang(*args.bang)
        elif args.kiem_tra:
            return lenh_kiem_tra(args.kiem_tra, args.khoi)
        else:
            menu()
    except ValueError as e:
        print(f"Lỗi: {e}")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
