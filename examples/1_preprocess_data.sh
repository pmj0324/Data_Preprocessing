#!/bin/bash
# ================================================================
# 1. Yolo 학습 데이터 생성을 위한 데이터 전처리
# ================================================================
# 
# 목적: VOC 형식(XML)의 라벨 데이터를 체계적으로 정리
# 
# 작업 내용:
#   - images/      : 모든 이미지 파일 (.jpg)
#   - annotations/ : 모든 라벨 파일 (.xml, Pascal VOC 형식)
#   - unlabeled/   : 라벨이 없는 이미지 분리
#
# ================================================================

echo "=== 1단계: 데이터 전처리 시작 ==="
echo ""

# 프로젝트 루트로 이동
cd "$(dirname "$0")/.."

# data 폴더로 이동
cd data

echo "📁 현재 디렉토리: $(pwd)"
echo ""

# 하위 폴더 생성 (이미 있으면 무시)
mkdir -p images annotations unlabeled

echo "✅ 폴더 구조 생성 완료"
echo ""

# 파일 이동
echo "📦 파일 분류 중..."

# XML 파일을 annotations 폴더로
if ls *.xml 1> /dev/null 2>&1; then
    mv *.xml annotations/
    echo "  - XML 파일 → annotations/"
fi

# 라벨 없는 이미지를 unlabeled 폴더로
# (예: 20251203_235707.jpg)
for img in *.jpg; do
    if [ -f "$img" ]; then
        stem="${img%.jpg}"
        if [ ! -f "annotations/${stem}.xml" ] && [ ! -f "${stem}.xml" ]; then
            mv "$img" unlabeled/
            echo "  - $img → unlabeled/ (라벨 없음)"
        fi
    fi
done

# 나머지 이미지를 images 폴더로
if ls *.jpg 1> /dev/null 2>&1; then
    mv *.jpg images/
    echo "  - JPG 파일 → images/"
fi

echo ""
echo "✅ 데이터 전처리 완료!"
echo ""

# 결과 요약
echo "📊 결과 요약:"
echo "  - 이미지: $(ls images/*.jpg 2>/dev/null | wc -l | tr -d ' ') 개"
echo "  - 라벨:   $(ls annotations/*.xml 2>/dev/null | wc -l | tr -d ' ') 개"
echo "  - 라벨 없는 이미지: $(ls unlabeled/*.jpg 2>/dev/null | wc -l | tr -d ' ') 개"
echo ""

echo "=== 1단계 완료 ==="

