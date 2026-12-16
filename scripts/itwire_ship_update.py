"""IT-WIRE 출고량 대시보드 데이터 갱신 스크립트.

사용: python3 scripts/itwire_ship_update.py <ERP 엑셀 파일> [<엑셀 파일> ...]

- 엑셀 안의 시트를 머리글로 알아본다.
  * 'Invoice Date' 열이 있으면 수출 (수출Invoice품목조회)
  * '거래명세서일' 열이 있으면 내수 (거래명세서품목조회) → 와이에이치오토는 '자동차'
- 새 파일이 덮는 기간(수출·내수 각각 첫 출고일~마지막 출고일)의 기존 행은 지우고 새 행으로 바꾼다.
  그 밖의 기간 행은 그대로 둔다 → 누계 파일이든 한 달 파일이든 그대로 넣으면 된다.
- 결과: data/itwire_shipments.csv (대시보드에 올리는 파일)
"""
import re, sys, os
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'itwire_shipments.csv')
LABO_KG = 1300          # LABO JAPAN: 단위중량 이상 FUJIOKA, 미만 NAGASAKI
STEEL_SAME = {'9254S': 'SAE9254', 'S9254': 'SAE9254'}   # 같은 강종으로 묶음
COLS = ['src', 'date', 'ym', 'month', 'gubun', 'customer', 'buyer_raw', 'steel', 'ts', 'dia', 'unit_kg', 'kg',
        'product', 'ship_type', 'equip27', 'item_no']


def equip27(d):
    if d <= 11.3: return '열처리 3호'
    if 11.37 <= d <= 12.9: return '열처리 1호'
    if 13.0 <= d <= 14.4: return '열처리 2호'
    if 14.5 <= d <= 20.0: return '열처리 4호'
    return '미배정'


def split_name(name):
    pt = [x.strip() for x in str(name).split(' : ')]
    prod = pt[2] if len(pt) > 2 else ''
    m = re.match(r'IT-WIRE\((.+)\)', prod)
    steel = pt[3] if len(pt) > 3 else ''
    return prod, (m.group(1) if m else prod), STEEL_SAME.get(steel.upper(), steel)


def read_sheet(path, sheet):
    raw = pd.read_excel(path, sheet, header=None, nrows=6)
    hdr = None
    for i in range(len(raw)):
        vals = [str(v) for v in raw.iloc[i].tolist()]
        if 'Invoice Date' in vals or '거래명세서일' in vals:
            hdr = i; break
    if hdr is None: return None, None
    df = pd.read_excel(path, sheet, header=hdr)
    kind = 'EXP' if 'Invoice Date' in df.columns else 'DOM'
    datecol = 'Invoice Date' if kind == 'EXP' else '거래명세서일'
    df = df[pd.to_datetime(df[datecol], errors='coerce').notna()]          # TOTAL 행 등 제외
    df = df[df['품명'].astype(str).str.startswith('ITW')]                   # IT-WIRE 품목만
    return kind, df


def convert(kind, df):
    rows = []
    for _, r in df.iterrows():
        prod, ts, steel = split_name(r['품명'])
        if kind == 'EXP':
            date, buyer, gubun = r['Invoice Date'], str(r['Buyer']), '수출'
            dia = float(str(r['품명']).split(' : ')[-1])
        else:
            date, buyer = r['거래명세서일'], str(r['거래처'])
            gubun = '자동차' if '와이에이치오토' in buyer else '내수'
            dia = float(r['직경1(mm)'])
        unit = float(r['3)단위중량'] or 0)
        cust = buyer
        if 'LABO JAPAN' in buyer:
            cust = 'LABO JAPAN(FUJIOKA)' if unit >= LABO_KG else 'LABO JAPAN(NAGASAKI)'
        d = pd.to_datetime(date)
        rows.append(dict(src=kind, date=d.strftime('%Y-%m-%d'), ym=d.strftime('%Y-%m'), month=d.month, gubun=gubun,
                         customer=cust, buyer_raw=buyer, steel=steel, ts=ts, dia=dia, unit_kg=unit,
                         kg=float(r['4)총중량']), product=prod, ship_type=r['출고구분'], equip27=equip27(dia),
                         item_no=str(r.get('품번', '') or '').strip()))
    return pd.DataFrame(rows, columns=COLS)


def main(paths):
    new = []
    for p in paths:
        for sh in pd.ExcelFile(p).sheet_names:
            kind, df = read_sheet(p, sh)
            if kind is None: continue
            c = convert(kind, df)
            print(f'  {os.path.basename(p)} / {sh}: {"수출" if kind == "EXP" else "내수"} {len(c)}건 '
                  f'{c.date.min()}~{c.date.max()} {c.kg.sum() / 1000:,.1f}톤')
            new.append(c)
    if not new: sys.exit('출고 시트를 찾지 못했습니다 (Invoice Date / 거래명세서일 머리글 확인필요)')
    new = pd.concat(new, ignore_index=True)
    old = pd.read_csv(OUT, dtype={'ts': str, 'item_no': str}) if os.path.exists(OUT) else pd.DataFrame(columns=COLS)
    for c in COLS:
        if c not in old.columns: old[c] = ''
    keep = old
    for kind, g in new.groupby('src'):
        lo, hi = g.date.min(), g.date.max()
        drop = (keep.src == kind) & (keep.date >= lo) & (keep.date <= hi)
        print(f'  기존 {"수출" if kind == "EXP" else "내수"} {lo}~{hi} {drop.sum()}건 → 새 자료 {len(g)}건으로 교체')
        keep = keep[~drop]
    out = pd.concat([keep, new], ignore_index=True).sort_values(['date', 'src', 'gubun']).reset_index(drop=True)
    out = out[COLS]
    out.to_csv(OUT, index=False)
    s = out.groupby('gubun').kg.sum() / 1000
    print(f'저장: {OUT}\n  전체 {len(out)}건, {out.date.min()}~{out.date.max()}, {out.kg.sum() / 1000:,.1f}톤 '
          + ', '.join(f'{k} {v:,.1f}' for k, v in s.items()))
    for kind in ('EXP', 'DOM'):
        sub = out[out.src == kind]
        if len(sub): print(f'  {"수출" if kind == "EXP" else "내수"} 마지막 출고일 {sub.date.max()}')


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    main(sys.argv[1:])
