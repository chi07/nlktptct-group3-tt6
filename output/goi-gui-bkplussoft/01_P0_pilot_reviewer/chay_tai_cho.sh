#!/usr/bin/env bash
# Chạy tại BKplusSoft. Không gửi dữ liệu ra ngoài. Chỉ cần python3.
# Cách dùng:
#   ./chay_tai_cho.sh phan_cong R1 R2 [R3 R4]   -> tạo du_lieu/phan_cong.csv
#   ./chay_tai_cho.sh kappa                     -> ../GUI_LAI/dong_thuan_oracle.json
#   ./chay_tai_cho.sh cham                      -> ../GUI_LAI/ket_qua_pilot.json
set -euo pipefail
cd "$(dirname "$0")"
(cd cong_cu && shasum -a 256 -c SHA256SUMS >/dev/null) || { echo "Script đã bị sửa so với bản khóa. Dừng."; exit 1; }
mkdir -p ../GUI_LAI
case "${1:-}" in
  phan_cong) shift; python3 cong_cu/prepare_human_pilot.py du_lieu/prs.csv "$@" > du_lieu/phan_cong.csv
             echo "Đã tạo du_lieu/phan_cong.csv. Kiểm tra rồi giao cho từng reviewer đúng các dòng của họ." ;;
  kappa)     python3 cong_cu/tinh_kappa.py du_lieu/nhan_nguoi_1.csv du_lieu/nhan_nguoi_2.csv > ../GUI_LAI/dong_thuan_oracle.json
             cat ../GUI_LAI/dong_thuan_oracle.json ;;
  cham)      python3 cong_cu/score_human_pilot.py du_lieu/phan_cong.csv du_lieu/sessions.csv du_lieu/oracle.csv du_lieu/criteria.csv > ../GUI_LAI/ket_qua_pilot.json
             echo "Đã tạo GUI_LAI/ket_qua_pilot.json (chỉ số tổng hợp, không chứa SHA hay đường dẫn tệp)." ;;
  *) sed -n 2,7p "$0"; exit 1 ;;
esac
