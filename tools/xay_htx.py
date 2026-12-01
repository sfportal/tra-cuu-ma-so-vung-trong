#!/usr/bin/env python3
"""Dựng htx/data/htx.json cho trang Tra cứu hợp tác xã.

Cách chạy:
  pip install openpyxl
  python3 tools/xay_htx.py TongHop_Lead_HTX.xlsx HTX_TayNguyen_MienDong.xlsx 2026-12-01

Chỉ đưa thông tin tổ chức lên trang công khai. KHÔNG đưa: người đại diện, SĐT,
email, địa chỉ chi tiết, phân loại nội bộ (khách hàng, lead), ghi chú nội bộ,
nguồn nội bộ (hồ sơ khách hàng/đối tác, danh bạ Zalo). HTX chỉ có trong nguồn
nội bộ thì bỏ hẳn.
"""
import json, re, sys
from pathlib import Path
import openpyxl

NOI_BO = ('Hồ sơ khách hàng BVI', 'Hồ sơ đối tác BVI', 'Danh bạ Zalo')
LINK = [
    ('AgriMap Đắk Lắk', 'https://agrimap.daklak.gov.vn'),
    ('Cổng Nông sản Đà Lạt', 'https://nongsandalatlamdong.vn'),
    ('Liên minh HTX Đắk Lắk', 'https://kinhtetapthe.vnptdaklak.vn'),
    ('Chi cục TT&BVTV Đắk Lắk', 'http://ccttbvtv.nnptnt.daklak.gov.vn/CMS/Content/tin2024/danh-sach-vung-trong-co-so-dong-goi-phuc-vu-xuat-khau.pdf'),
    ('Cổng dữ liệu Sơn La', 'https://data.sonla.gov.vn/detail_data/danh-sach-cac-hop-tac-xa-tren-dia-ban-huyen-song-ma-742'),
]
CHUNG_NHAN = re.compile(r'^(VietGAP|VietGAHP|GlobalGAP|4C|Fairtrade|Rainforest|Hữu cơ|Organic|Mã số vùng trồng)', re.I)


def sach(v):
    if v is None:
        return ''
    return re.sub(r'\s+', ' ', str(v)).strip()


def so(v):
    if v in (None, ''):
        return None
    try:
        f = float(v)
    except ValueError:
        return None
    return int(f) if f == int(f) else round(f, 2)


def bang(path, sheet):
    ws = openpyxl.load_workbook(path, read_only=True, data_only=True)[sheet]
    rows = list(ws.iter_rows(values_only=True))
    return [dict(zip(rows[0], r)) for r in rows[1:] if any(r)]


def khoa_ten(s):
    return re.sub(r'\s+', ' ', sach(s).lower())


def main(f_tong, f_tn, ngay):
    tong = bang(f_tong, 'Lead_HTX')
    tn = bang(f_tn, 'Du_lieu_HTX')
    tn_mst = {sach(r['Mã số thuế']): r for r in tn if r.get('Mã số thuế')}
    tn_ten = {khoa_ten(r['Tên HTX']): r for r in tn}

    out, bo = [], 0
    for r in tong:
        nguon = []
        for s in sach(r['Nguồn']).split('; '):
            if not s or s.startswith(NOI_BO):
                continue
            url = next((u for k, u in LINK if s.startswith(k)), '')
            nguon.append([s, url])
        if not nguon:
            bo += 1
            continue

        cn, khac, dtlk, tt = [], [], None, ''
        for p in sach(r['Thông tin khác']).split('; '):
            if not p:
                continue
            m = re.match(r'Diện tích liên kết ([\d.,]+) ha', p)
            if m:
                dtlk = so(m.group(1).replace(',', '.'))
            elif p.startswith('Tình trạng:'):
                tt = p.split(':', 1)[1].strip()
            elif CHUNG_NHAN.match(p):
                cn.append(p)
            else:
                khac.append(p.replace('(nhomcayluongthuc)', '(cây lương thực)'))

        mst = sach(r['MST'])
        r2 = tn_mst.get(mst) if mst else None
        r2 = r2 or tn_ten.get(khoa_ten(r['Tên HTX']))
        san_luong = ''
        if r2:
            c2 = sach(r2.get('Chứng nhận'))
            for p in c2.split('; '):
                if p and not any(p.split(' ')[0] == x.split(' ')[0] for x in cn):
                    cn.append(p)
            san_luong = sach(r2.get('Sản lượng'))

        ocop = sach(r['Sản phẩm OCOP'])
        if ocop.startswith('None'):
            ocop = ''
        m = re.search(r'Tên khác trong nguồn[:\s]*(.*)', r['Ghi chú'] or '', re.S)
        ten_khac = sach(m.group(1)).rstrip('.') if m else ''

        out.append({k: v for k, v in {
            'ten': sach(r['Tên HTX']),
            'cay': sach(r['Cây trồng / sản phẩm']),
            'tinh': sach(r['Tỉnh']),
            'xa': sach(r['Xã / phường']),
            'mst': mst,
            'xk': so(r['Số vùng mã XK']), 'dtxk': so(r['DT vùng XK (ha)']),
            'nd': so(r['Số vùng mã nội địa']), 'dtnd': so(r['DT vùng nội địa (ha)']),
            'ocop': ocop,
            'dg': sach(r['Cơ sở đóng gói']),
            'cn': cn, 'dtlk': dtlk, 'sl': san_luong, 'tt': tt, 'khac': khac,
            'nguon': nguon, 'tk': ten_khac,
        }.items() if v not in (None, '', [])})

    out.sort(key=lambda x: x['ten'].lower())
    dst = Path(__file__).resolve().parent.parent / 'htx' / 'data' / 'htx.json'
    dst.write_text(json.dumps({'ngay': ngay, 'htx': out}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print(f'Đã ghi {len(out)} HTX vào {dst} (bỏ {bo} HTX chỉ có trong nguồn nội bộ).')


if __name__ == '__main__':
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
