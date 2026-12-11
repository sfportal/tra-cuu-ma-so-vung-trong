"""Đồng bộ mã vùng trồng, cơ sở đóng gói Việt Nam từ Chinaport (GACC) vào data/ma_so.enc.json.

Chạy tự động mỗi thứ Hai 00h00 giờ Việt Nam bằng GitHub Actions (.github/workflows/dong-bo-chinaport.yml),
hoặc bấm "Run workflow" để chạy ngay. Cần secret MA_PIN (mã PIN của trang) trong Settings > Secrets > Actions.

Cách làm:
1. Tải toàn bộ danh sách Việt Nam (countryCode 704) trên
   https://scintl.chinaport.gov.cn/aprwebserver/pages/apr/public/html/companyList.html, giữ nhóm thực vật (loại sản phẩm 08 trở lên).
2. Giải mã dữ liệu đang có bằng MA_PIN, thay toàn bộ danh sách mã GACC bằng bản mới, tính lại kết luận từng mã
   (đã duyệt / tạm dừng / mới có mã nội địa), thêm mã GACC mới xuất hiện, ghi chú mã không còn trên Chinaport.
   Dữ liệu txng.mae, ppd.gov.vn, tên tiếng Việt, hạn chế sản phẩm đã có thì giữ nguyên.
3. Mã hoá lại bằng MA_PIN và ghi data/ma_so.enc.json. Không đọc được dữ liệu cũ hoặc Chinaport trả quá ít mã thì dừng, không ghi.

Chạy tay: MA_PIN='<mã PIN>' python3 tools/dong_bo_chinaport.py
"""
import base64, collections, datetime, gzip, json, os, re, sys, time, unicodedata, urllib.request
from pathlib import Path
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

API = 'https://scintl.chinaport.gov.cn/aprwebserver/publicity/list'
OUT = Path(__file__).resolve().parent.parent / 'data' / 'ma_so.enc.json'
ITER = 250000
TAM_DUNG = 'Tạm dừng'
VN_TODAY = (datetime.datetime.utcnow() + datetime.timedelta(hours=7)).date()

# Tên sản phẩm tiếng Anh -> tiếng Việt (dùng khi dữ liệu cũ chưa có cách gọi)
SP = {'durian': 'Sầu riêng', 'mango': 'Xoài', 'longan': 'Nhãn', 'litchi': 'Vải', 'lychee': 'Vải', 'rambutan': 'Chôm chôm',
      'dragon fruit': 'Thanh long', 'pitaya': 'Thanh long', 'pitahaya': 'Thanh long', 'banana': 'Chuối', 'jackfruit': 'Mít',
      'mangosteen': 'Măng cụt', 'watermelon': 'Dưa hấu', 'passion fruit': 'Chanh leo', 'pomelo': 'Bưởi', 'avocado': 'Bơ',
      'coconut': 'Dừa', 'pineapple': 'Dứa', 'sweet potato': 'Khoai lang', 'rice': 'Gạo', 'cassava': 'Sắn', 'chili': 'Ớt',
      'chilli': 'Ớt', 'pepper': 'Hồ tiêu', 'coffee': 'Cà phê', 'cashew': 'Điều', 'star apple': 'Vú sữa', 'custard apple': 'Na',
      'grapefruit': 'Bưởi', 'citrus': 'Có múi', 'sapodilla': 'Hồng xiêm', 'guava': 'Ổi', 'papaya': 'Đu đủ', 'melon': 'Dưa',
      'peanut': 'Lạc', 'sesame': 'Vừng', 'red bean': 'Đậu đỏ', 'green bean': 'Đậu xanh', 'mung bean': 'Đậu xanh',
      'soybean': 'Đậu tương', 'corn': 'Ngô', 'maize': 'Ngô', 'coir': 'Xơ dừa', 'cinnamon': 'Quế', 'star anise': 'Hồi',
      'ginger': 'Gừng', 'turmeric': 'Nghệ', 'tapioca': 'Tinh bột sắn', 'cocoa': 'Ca cao', 'tea': 'Chè'}
LH = {'production': 'Sản xuất', 'packaging and processing': 'Đóng gói, chế biến', 'temporary storage': 'Kho tạm',
      'trade': 'Thương mại', 'others': 'Khác', 'disinfestation treatment': 'Xử lý diệt côn trùng'}

# 63 tỉnh cũ -> 34 tỉnh mới (từ 01/7/2025)
MOI = {
    'Hà Nội': ['Ha Noi', 'Hanoi'], 'Huế': ['Thua Thien Hue', 'Hue'], 'Lai Châu': ['Lai Chau'], 'Điện Biên': ['Dien Bien'],
    'Sơn La': ['Son La'], 'Lạng Sơn': ['Lang Son'], 'Quảng Ninh': ['Quang Ninh'], 'Thanh Hóa': ['Thanh Hoa'],
    'Nghệ An': ['Nghe An'], 'Hà Tĩnh': ['Ha Tinh'], 'Cao Bằng': ['Cao Bang'],
    'Tuyên Quang': ['Tuyen Quang', 'Ha Giang'], 'Lào Cai': ['Lao Cai', 'Yen Bai'], 'Thái Nguyên': ['Thai Nguyen', 'Bac Kan', 'Bac Can'],
    'Phú Thọ': ['Phu Tho', 'Hoa Binh', 'Vinh Phuc'], 'Bắc Ninh': ['Bac Ninh', 'Bac Giang'], 'Hưng Yên': ['Hung Yen', 'Thai Binh'],
    'Hải Phòng': ['Hai Phong', 'Hai Duong'], 'Ninh Bình': ['Ninh Binh', 'Ha Nam', 'Nam Dinh'], 'Quảng Trị': ['Quang Tri', 'Quang Binh'],
    'Đà Nẵng': ['Da Nang', 'Quang Nam'], 'Quảng Ngãi': ['Quang Ngai', 'Kon Tum', 'Kontum'], 'Gia Lai': ['Gia Lai', 'Binh Dinh'],
    'Khánh Hòa': ['Khanh Hoa', 'Ninh Thuan'], 'Lâm Đồng': ['Lam Dong', 'Dak Nong', 'Dac Nong', 'Binh Thuan'],
    'Đắk Lắk': ['Dak Lak', 'Daklak', 'Dac Lac', 'Phu Yen'], 'TP. Hồ Chí Minh': ['Ho Chi Minh', 'HCMC', 'Binh Duong', 'Ba Ria', 'Vung Tau'],
    'Đồng Nai': ['Dong Nai', 'Binh Phuoc'], 'Tây Ninh': ['Tay Ninh', 'Long An'], 'Cần Thơ': ['Can Tho', 'Soc Trang', 'Hau Giang'],
    'Vĩnh Long': ['Vinh Long', 'Ben Tre', 'Tra Vinh'], 'Đồng Tháp': ['Dong Thap', 'Tien Giang'], 'Cà Mau': ['Ca Mau', 'Bac Lieu'],
    'An Giang': ['An Giang', 'Kien Giang'],
}


def fold(s):
    s = unicodedata.normalize('NFD', str(s or '').replace('đ', 'd').replace('Đ', 'D'))
    return re.sub(r'[^a-z0-9]', '', ''.join(c for c in s if not unicodedata.combining(c)).lower())


def key(s):
    s = str(s or '').upper().replace('Đ', 'D')
    s = re.sub(r'(?<!\d)0+(?=\d)', '', s)
    return re.sub(r'CHN$', '', re.sub(r'[^A-Z0-9]', '', s))


def lines(s):
    return [re.sub(r'^\s*\d+\s*[.)、]\s*', '', x).strip() for x in str(s or '').split('\n') if x.strip()]


def sach(s):
    s = str(s or '').strip()
    return '' if s.lower() in ('null', 'none', '/', '-') else s


SUSPEND = re.compile(r'\s*[(（]\s*(suspend\w*|暂停)\s*[)）]', re.I)


def fetch_all():
    def page(n, size=500):
        body = json.dumps({'pageSize': size, 'pageNum': n, 'mode': '', 'countryCode': '704', 'provinceCode': '',
                           'overseasOfficialRegNo': '', 'chinaRegNo': '', 'prodTypeCode': '', 'prodCategoryCode': '',
                           'prodName': '', 'regState': '', 'corpNameEn': '', 'corpNameMo': '', 'corpTypeCode': ''}).encode()
        for lan in range(5):
            try:
                req = urllib.request.Request(API, body, {'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0 tra-cuu-ma-so-vung-trong'})
                j = json.load(urllib.request.urlopen(req, timeout=90))
                if j.get('code') == 200:
                    return j['data']
                raise RuntimeError(j.get('message'))
            except Exception as e:  # noqa: BLE001
                print(f'  trang {n} lỗi lần {lan + 1}: {e}')
                time.sleep(5 * (lan + 1))
        sys.exit(f'Không tải được trang {n} từ Chinaport, dừng (không ghi dữ liệu).')
    first = page(1)
    total, rows = first['total'], list(first['rows'])
    for n in range(2, (total + 499) // 500 + 1):
        rows += page(n)['rows']
        time.sleep(1)
    if len(rows) < total:
        sys.exit(f'Chinaport báo {total} dòng nhưng chỉ tải được {len(rows)}, dừng.')
    return rows


def crypt_key(pin, salt):
    return PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITER).derive(pin.encode('utf-8'))


def decrypt(pin):
    e = json.loads(OUT.read_text(encoding='utf-8'))
    b = base64.b64decode
    k = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=b(e['salt']), iterations=e['iter']).derive(pin.encode('utf-8'))
    try:
        plain = AESGCM(k).decrypt(b(e['iv']), b(e['ct']), None)
    except Exception:  # noqa: BLE001
        sys.exit('MA_PIN không mở được data/ma_so.enc.json (sai mã PIN?), dừng.')
    return json.loads(gzip.decompress(plain))


def encrypt(data, pin):
    salt, iv = os.urandom(16), os.urandom(12)
    plain = gzip.compress(json.dumps(data, ensure_ascii=False, separators=(',', ':')).encode('utf-8'), 9)
    ct = AESGCM(crypt_key(pin, salt)).encrypt(iv, plain, None)
    b = lambda x: base64.b64encode(x).decode()
    return json.dumps({'v': 1, 'iter': ITER, 'salt': b(salt), 'iv': b(iv), 'ct': b(ct)})


def main():
    pin = os.environ.get('MA_PIN')
    if not pin:
        sys.exit('Thiếu MA_PIN. Thêm secret MA_PIN trong Settings > Secrets and variables > Actions của repo.')
    old = decrypt(pin)
    G0, rows0, dicts = old['gacc'], old['rows'], old['dicts']
    print(f'Dữ liệu cũ ({old.get("ngay")}): {len(rows0)} mã, {len(G0)} mã GACC')

    raw = fetch_all()
    plant = [r for r in raw if (r.get('prodTypeCode') or '00') >= '08']
    print(f'Chinaport: {len(raw)} dòng Việt Nam, {len(plant)} dòng nhóm thực vật')
    if len(G0) and len(plant) < 0.8 * len(G0):
        sys.exit(f'Chinaport chỉ còn {len(plant)} dòng thực vật so với {len(G0)} mã cũ, nghi lỗi nguồn, dừng (không ghi).')

    ctype = lambda r: '; '.join(lines(r.get('corpTypeNameEn')))
    # Học cách gọi từ dữ liệu cũ: sản phẩm, loại hình, trạng thái, loại mã
    sp_map, lh_map, loai_map, tt_ok = {}, collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter), collections.Counter()
    loai_of_gacc = {}
    for r in rows0:
        for g in r[1]:
            loai_of_gacc[g] = dicts['t'][r[4]]
    for r in plant:
        o = G0.get(r['chinaRegNo'])
        if not o:
            continue
        en = [SUSPEND.sub('', x) for x in lines(r.get('prodNameEn'))]
        vi = [x for x in str(o[4]).split('; ') if x]
        if len(en) == len(vi):
            for a, b in zip(en, vi):
                sp_map.setdefault(a.lower(), b)
        lh_map[ctype(r)][o[3]] += 1
        if r['chinaRegNo'] in loai_of_gacc:
            loai_map[ctype(r)][loai_of_gacc[r['chinaRegNo']]] += 1
        if r.get('regState') != '2' and o[7] != TAM_DUNG:
            tt_ok[o[7]] += 1
    tt_ok = tt_ok.most_common(1)[0][0] if tt_ok else 'Hiệu lực'

    def vi(a):
        a = SUSPEND.sub('', a)
        return sp_map.get(a.lower()) or next((vv for kk, vv in SP.items() if kk in a.lower()), a)

    def sp_vi(r):
        return '; '.join(dict.fromkeys(vi(a) for a in (lines(r.get('prodNameEn')) or lines(r.get('prodNameCn')))))

    def han_che(r, cu):
        dung = [vi(a) for a in lines(r.get('prodNameEn')) if SUSPEND.search(a)]
        if not dung:
            return ''
        return cu or 'Tạm dừng sản phẩm: ' + ', '.join(dict.fromkeys(dung))

    def pick(counter_map, k, fallback):
        c = counter_map.get(k)
        return c.most_common(1)[0][0] if c else fallback

    def d10(s, cuoi=False):
        s = str(s or '')[:10]
        return '' if (cuoi and s[:4] >= '2900') else s

    G = {}
    for r in plant:
        code = r['chinaRegNo']
        o = G0.get(code) or [''] * 10
        v = [sach(r.get('overseasOfficialRegNo')), sach(r.get('corpNameEn')), sach(r.get('corpAddrNameEn')),
             pick(lh_map, ctype(r), '; '.join(LH.get(x.lower(), x) for x in lines(r.get('corpTypeNameEn')))), sp_vi(r), d10(r.get('validFrom')), d10(r.get('validTo'), True),
             TAM_DUNG if r.get('regState') == '2' else tt_ok, han_che(r, o[8]), o[9]]
        if code in G:  # một mã nhiều dòng (nhiều nhóm sản phẩm): gộp sản phẩm
            sp = [x for x in (G[code][4] + '; ' + v[4]).split('; ') if x]
            G[code][4] = '; '.join(dict.fromkeys(sp))
            if v[7] != TAM_DUNG:
                G[code][7] = tt_ok
        else:
            G[code] = v

    by_key = collections.defaultdict(list)
    for c, v in G.items():
        if v[0]:
            by_key[key(v[0])].append(c)
    active = lambda c: G[c][7] != TAM_DUNG
    ngay_vn = VN_TODAY.strftime('%d/%m/%Y')
    idx = lambda f, v: dicts[f].index(v) if v in dicts[f] else (dicts[f].append(v) or len(dicts[f]) - 1)

    used, rows, stat = set(), [], collections.Counter()
    for r in rows0:
        r = list(r)
        gs = list(dict.fromkeys(([c for c in by_key.get(key(r[0]), [])] if r[0] else []) + [g for g in r[1] if g in G]))
        mat = [g for g in r[1] if g not in G]
        used.update(gs)
        kl = 0 if any(active(g) for g in gs) else (1 if gs else 2)
        if kl != r[6]:
            stat[f'doi_kl_{r[6]}_{kl}'] += 1
        r[1], r[6] = gs, kl
        hc = '; '.join(dict.fromkeys(G[g][8] for g in gs if G[g][8]))
        if gs:
            r[7] = hc
        ds = sorted(G[g][5] for g in gs if active(g) and G[g][5])
        r[8] = ds[0] if ds else ''
        r[9] = ('C' if gs else '') + r[9].replace('C', '')
        if mat:
            note = f'Mã GACC {", ".join(mat)} không còn trên Chinaport (đồng bộ {ngay_vn})'
            r[12] = '; '.join(x for x in [r[12], note] if x)
            stat['mat_gacc'] += len(mat)
        rows.append(r)

    # Mã GACC mới chưa thuộc dòng nào
    tc_c = collections.Counter(dicts['c'][r[11]] for r in rows0 if r[9] == 'C')
    tc_new = tc_c.most_common(1)[0][0] if tc_c else 'Trung bình'
    rawby = {r['chinaRegNo']: r for r in plant}
    nhom = collections.OrderedDict()
    for c in G:
        if c not in used:
            nhom.setdefault(key(G[c][0]) or c, []).append(c)
    ten_tinh = {}
    for moi, cu in MOI.items():
        dv = next((p for p in dicts['p'] if p and fold(moi) in fold(p)), moi)
        for x in cu:
            ten_tinh[fold(x)] = dv
    for k, gs in nhom.items():
        v = G[gs[0]]
        addr = fold(v[2])
        hit = [(addr.rfind(t), len(t), dv) for t, dv in ten_tinh.items() if t in addr]
        tinh = max(hit)[2] if hit else ''
        dg = 'packag' in ctype(rawby[gs[0]]).lower()
        mac = next((t for t in dicts['t'] if fold(t) == ('cosodonggoi' if dg else 'vungtrong')), 'Cơ sở đóng gói' if dg else 'Vùng trồng')
        loai = pick(loai_map, ctype(rawby[gs[0]]), mac)
        kl = 0 if any(active(g) for g in gs) else 1
        ds = sorted(G[g][5] for g in gs if active(g) and G[g][5])
        sp = '; '.join(dict.fromkeys(x for g in gs for x in G[g][4].split('; ') if x))
        hc = '; '.join(dict.fromkeys(G[g][8] for g in gs if G[g][8]))
        rows.append([v[0], gs, v[1], idx('p', tinh), idx('t', loai), sp, kl, hc, ds[0] if ds else '', 'C', '',
                     idx('c', tc_new), f'Mới thấy trên Chinaport khi đồng bộ {ngay_vn}', v[2], []])
        stat['ma_moi'] += 1

    data = dict(old, ngay=VN_TODAY.isoformat(), rows=rows, gacc=G, dicts=dicts)
    OUT.write_text(encrypt(data, pin), encoding='utf-8')
    kiem = decrypt(pin)
    assert len(kiem['rows']) == len(rows) and len(kiem['gacc']) == len(G)
    cnt = collections.Counter(r[6] for r in rows)
    tom = (f'{len(rows)} mã ({cnt[0]} đã duyệt, {cnt[1]} tạm dừng, {cnt[2]} mới có mã nội địa), {len(G)} mã GACC; '
           f'thêm {stat["ma_moi"]} mã mới, {stat["mat_gacc"]} mã GACC không còn trên Chinaport, '
           f'{sum(v for k, v in stat.items() if k.startswith("doi_kl"))} mã đổi kết luận')
    print('Kết quả:', tom)
    if os.environ.get('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'], 'a', encoding='utf-8') as f:
            f.write(f'tom_tat={tom}\n')


if __name__ == '__main__':
    main()
