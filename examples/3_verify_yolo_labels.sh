#!/bin/bash
# ================================================================
# 3. YOLO 데이터 검증
# ================================================================
# 
# 목적: YOLO 라벨의 정확성을 시각적으로 검증
# 
# 작업 내용:
#   - YOLO .txt 라벨 파일 읽기
#   - 정규화된 좌표 → 픽셀 좌표 변환
#   - 원본 이미지에 Bounding Box 그리기
#   - 검증 이미지 저장 (outputs/verify/)
#
# 파라미터:
#   - --label_txt    : YOLO 라벨 파일 경로 (.txt)
#   - --image        : 원본 이미지 경로 (.jpg)
#   - --out_image    : 출력 이미지 경로 (bbox 그려진 결과)
#
# ================================================================

echo "=== 3단계: YOLO 라벨 검증 시작 ==="
echo ""

# 프로젝트 루트로 이동
cd "$(dirname "$0")/.."

echo "📁 현재 디렉토리: $(pwd)"
echo ""

# 출력 폴더 생성
mkdir -p outputs/verify/train outputs/verify/val

# Python 환경 확인
if ! command -v python &> /dev/null; then
    echo "❌ Python이 설치되어 있지 않습니다."
    echo "   conda 환경을 먼저 설정하세요: conda env create -f environment.yml"
    exit 1
fi

# YOLO 데이터셋 존재 확인
if [ ! -d "datasets/yolo" ]; then
    echo "❌ YOLO 데이터셋이 없습니다."
    echo "   먼저 2_create_yolo_dataset.sh를 실행하세요."
    exit 1
fi

echo "🔍 검증 모드를 선택하세요:"
echo "  1. 단일 파일 검증 (파라미터 지정)"
echo "  2. Train 전체 검증 (배치)"
echo "  3. Val 전체 검증 (배치)"
echo "  4. 샘플 파일 검증 (첫 번째 파일)"
echo ""
read -p "선택 (1-4): " choice

case $choice in
  1)
    # 단일 파일 모드
    echo ""
    echo "📝 단일 파일 검증 모드"
    echo ""
    read -p "라벨 파일 경로를 입력하세요 (예: datasets/yolo/labels/train/xxx.txt): " label_path
    read -p "출력 이미지 경로를 입력하세요 (예: outputs/verify/xxx.jpg): " output_path
    
    if [ ! -f "$label_path" ]; then
        echo "❌ 라벨 파일이 존재하지 않습니다: $label_path"
        exit 1
    fi
    
    python tools/verify_yolo_labels.py \
      --label_txt "$label_path" \
      --out_image "$output_path"
    
    echo ""
    echo "✅ 검증 완료: $output_path"
    ;;
    
  2)
    # Train 전체 검증
    echo ""
    echo "📦 Train 데이터 전체 검증 중..."
    echo ""
    
    python tools/verify_yolo_labels.py \
      --labels_dir datasets/yolo/labels/train \
      --images_dir datasets/yolo/images/train \
      --out_dir outputs/verify/train
    
    echo ""
    echo "✅ Train 검증 완료!"
    echo "   결과: outputs/verify/train/ ($(ls outputs/verify/train/*.jpg 2>/dev/null | wc -l | tr -d ' ') 개)"
    ;;
    
  3)
    # Val 전체 검증
    echo ""
    echo "📦 Validation 데이터 전체 검증 중..."
    echo ""
    
    python tools/verify_yolo_labels.py \
      --labels_dir datasets/yolo/labels/val \
      --images_dir datasets/yolo/images/val \
      --out_dir outputs/verify/val
    
    echo ""
    echo "✅ Val 검증 완료!"
    echo "   결과: outputs/verify/val/ ($(ls outputs/verify/val/*.jpg 2>/dev/null | wc -l | tr -d ' ') 개)"
    ;;
    
  4)
    # 샘플 검증
    echo ""
    echo "📝 샘플 파일 검증 중..."
    echo ""
    
    # 첫 번째 train 파일 찾기
    first_label=$(ls datasets/yolo/labels/train/*.txt 2>/dev/null | head -1)
    
    if [ -z "$first_label" ]; then
        echo "❌ Train 라벨 파일을 찾을 수 없습니다."
        exit 1
    fi
    
    # 파일명 추출
    filename=$(basename "$first_label" .txt)
    
    echo "  샘플 파일: $filename"
    echo ""
    
    python tools/verify_yolo_labels.py \
      --label_txt "$first_label" \
      --image "datasets/yolo/images/train/${filename}.jpg" \
      --out_image "outputs/verify/sample_${filename}.jpg"
    
    echo ""
    echo "✅ 샘플 검증 완료!"
    echo "   결과: outputs/verify/sample_${filename}.jpg"
    ;;
    
  *)
    echo "❌ 잘못된 선택입니다."
    exit 1
    ;;
esac

echo ""
echo "=== 3단계 완료 ==="
echo ""
echo "💡 검증 이미지를 열어서 Bounding Box가 올바르게 그려졌는지 확인하세요!"

