#!/bin/bash
# ================================================================
# 2. YOLO 데이터셋 생성
# ================================================================
# 
# 목적: Pascal VOC 형식 → YOLO 형식 변환 및 train/val 분할
# 
# 처리 과정:
#   1. VOC XML 파싱 (픽셀 단위의 절대좌표)
#   2. YOLO 형식으로 변환 (정규화된 상대좌표 0~1)
#      - 좌표 정규화: X_yolo = X_pixel / ImageWidth
#      - 중심점 계산: Center_x = (Xmin + Xmax) / 2
#   3. train/val 분할 (8:2)
#   4. data.yaml 생성
#
# 출력 구조:
#   datasets/yolo/
#     ├── images/
#     │   ├── train/  (학습 이미지)
#     │   └── val/    (검증 이미지)
#     ├── labels/
#     │   ├── train/  (학습 라벨 .txt)
#     │   └── val/    (검증 라벨 .txt)
#     └── data.yaml   (YOLO 설정 파일)
#
# ================================================================

echo "=== 2단계: YOLO 데이터셋 생성 시작 ==="
echo ""

# 프로젝트 루트로 이동
cd "$(dirname "$0")/.."

echo "📁 현재 디렉토리: $(pwd)"
echo ""

# datasets 폴더 생성
mkdir -p datasets/raw/voc datasets/yolo

# VOC 데이터를 raw/voc으로 복사 (원본 보존)
echo "📦 VOC 데이터 준비 중..."
cp -r data/images datasets/raw/voc/
cp -r data/annotations datasets/raw/voc/
echo "  ✅ VOC 데이터 복사 완료"
echo ""

# Python 환경 확인
if ! command -v python &> /dev/null; then
    echo "❌ Python이 설치되어 있지 않습니다."
    echo "   conda 환경을 먼저 설정하세요: conda env create -f environment.yml"
    exit 1
fi

# YOLO 데이터셋 생성
echo "🔄 VOC → YOLO 변환 중..."
echo "   - 클래스: row (표/처방전의 행)"
echo "   - 분할 비율: train 80% / val 20%"
echo "   - 시드: 42 (재현성 보장)"
echo ""

python tools/make_yolo_dataset.py \
  --voc_dir datasets/raw/voc \
  --out_dir datasets/yolo \
  --val_ratio 0.2 \
  --seed 42 \
  --classes row

echo ""
echo "✅ YOLO 데이터셋 생성 완료!"
echo ""

# 결과 확인
echo "📊 생성된 파일:"
echo "  - Train 이미지: $(ls datasets/yolo/images/train/*.jpg 2>/dev/null | wc -l | tr -d ' ') 개"
echo "  - Train 라벨:   $(ls datasets/yolo/labels/train/*.txt 2>/dev/null | wc -l | tr -d ' ') 개"
echo "  - Val 이미지:   $(ls datasets/yolo/images/val/*.jpg 2>/dev/null | wc -l | tr -d ' ') 개"
echo "  - Val 라벨:     $(ls datasets/yolo/labels/val/*.txt 2>/dev/null | wc -l | tr -d ' ') 개"
echo ""

# data.yaml 내용 미리보기
if [ -f datasets/yolo/data.yaml ]; then
    echo "📄 data.yaml 내용:"
    echo "----------------------------------------"
    cat datasets/yolo/data.yaml
    echo "----------------------------------------"
fi

echo ""
echo "=== 2단계 완료 ==="
echo ""
echo "💡 다음 단계: 3_verify_yolo_labels.sh를 실행하여 라벨을 검증하세요"

