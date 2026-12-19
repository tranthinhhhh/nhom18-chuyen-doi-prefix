"""Kiểm thử công cụ: python -m unittest -v"""
import unittest
import prefix_tool as t


class KiemThu(unittest.TestCase):
    def test_prefix_sang_mask(self):
        self.assertEqual(t.prefix_sang_mask(26), "255.255.255.192")
        self.assertEqual(t.prefix_sang_mask(27), "255.255.255.224")
        self.assertEqual(t.prefix_sang_mask(30), "255.255.255.252")
        self.assertEqual(t.prefix_sang_mask(23), "255.255.254.0")
        self.assertEqual(t.prefix_sang_mask(0), "0.0.0.0")

    def test_mask_sang_prefix(self):
        self.assertEqual(t.mask_sang_prefix("255.255.255.192"), 26)
        self.assertEqual(t.mask_sang_prefix("255.255.254.0"), 23)
        with self.assertRaises(ValueError):
            t.mask_sang_prefix("255.0.255.0")  # bit 1 không liền nhau

    def test_so_host(self):
        self.assertEqual(t.so_host_dung_duoc(26), 62)
        self.assertEqual(t.so_host_dung_duoc(27), 30)
        self.assertEqual(t.so_host_dung_duoc(30), 2)

    def test_du_phong_theo_vi_du_cua_de(self):
        self.assertEqual(t.host_sau_du_phong(12), 15)  # 14,4 -> 15
        self.assertEqual(t.host_sau_du_phong(25), 30)
        self.assertEqual(t.host_sau_du_phong(50), 60)
        self.assertEqual(t.host_sau_du_phong(40), 48)
        self.assertEqual(t.host_sau_du_phong(20), 24)

    def test_chon_prefix(self):
        self.assertEqual(t.prefix_cho_so_host(60), 26)
        self.assertEqual(t.prefix_cho_so_host(30), 27)  # ví dụ của đề: 25 host -> 30 -> /27
        self.assertEqual(t.prefix_cho_so_host(24), 27)
        self.assertEqual(t.prefix_cho_so_host(2), 30)

    def test_bang_nhom18_dat(self):
        kq, loi, tong = t.kiem_tra_bang(t.doc_csv("du_lieu_nhom18.csv"), "10.18.0.0/23")
        self.assertEqual(len(kq), 7)
        self.assertTrue(all(not r["loi"] for r in kq))
        self.assertEqual(loi, [])
        self.assertEqual(tong["con_trong"], 156)

    def test_bang_co_loi(self):
        kq, loi, _ = t.kiem_tra_bang(t.doc_csv("du_lieu_thu/bang_co_loi.csv"), "10.18.0.0/23")
        self.assertTrue(kq[0]["loi"])   # /27 không đủ 60 host
        self.assertTrue(kq[1]["loi"])   # 10.18.0.32 không phải địa chỉ mạng của /26
        self.assertTrue(kq[2]["loi"])   # /25 đủ nhưng chưa tối ưu
        self.assertTrue(kq[3]["loi"])   # ngoài khối 10.18.0.0/23
        self.assertTrue(loi)            # Lab1 và Lab2 chồng lấn


if __name__ == "__main__":
    unittest.main()
