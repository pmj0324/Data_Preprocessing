# 📚 Examples - YOLO 데이터 전처리 예제

이 폴더에는 **데이터 전처리.pdf**에서 요구하는 3가지 작업을 수행하는 예제 스크립트가 포함되어 있습니다.

## 🎯 작업 개요

### 1. 데이터 전처리 (`1_preprocess_data.sh`)
- **목적**: VOC 형식 데이터를 체계적으로 정리
- **작업**: 
  - 이미지 → `data/images/`
  - 라벨 → `data/annotations/`
  - 라벨 없는 이미지 → `data/unlabeled/`

### 2. YOLO 데이터셋 생성 (`2_create_yolo_dataset.sh`)
- **목적**: Pascal VOC → YOLO 형식 변환
- **작업**:
  - 좌표 정규화 (픽셀 → 0~1)
  - 중심점 계산 (xmin,ymin,xmax,ymax → x_center,y_center,w,h)
  - Train/Val 분할 (8:2)
  - `data.yaml` 생성

### 3. YOLO 라벨 검증 (`3_verify_yolo_labels.sh`)
- **목적**: 라벨의 정확성 시각적 검증
- **파라미터**:
  - `--label_txt`: YOLO 라벨 파일 경로 (.txt)
  - `--out_image`: 출력 이미지 경로 (bbox 그려진 결과)
- **작업**: 원본 이미지에 Bbox 표시하여 별도 저장

## 🚀 사용법

### 사전 준비

```bash
# 1. Conda 환경 생성 및 활성화
conda env create -f environment.yml
conda activate agenda

# 2. 데이터 준비
# ~/data 폴더에 이미지(.jpg)와 라벨(.xml) 파일을 넣고
cp -r ~/data ./data
```

### 순차 실행

```bash
# examples 폴더로 이동
cd examples

# 1단계: 데이터 전처리
./1_preprocess_data.sh

# 2단계: YOLO 데이터셋 생성
./2_create_yolo_dataset.sh

# 3단계: YOLO 라벨 검증
./3_verify_yolo_labels.sh
```

## 📁 출력 구조

```
Data_Preprocessing/
├── data/                      # 원본 데이터 (정리됨)
│   ├── images/               # 모든 이미지
│   ├── annotations/          # 모든 VOC 라벨 (XML)
│   └── unlabeled/            # 라벨 없는 이미지
│
├── datasets/
│   ├── raw/voc/              # VOC 데이터 복사본
│   └── yolo/                 # YOLO 데이터셋 (생성됨)
│       ├── images/
│       │   ├── train/        # 학습 이미지
│       │   └── val/          # 검증 이미지
│       ├── labels/
│       │   ├── train/        # 학습 라벨 (.txt)
│       │   └── val/          # 검증 라벨 (.txt)
│       └── data.yaml         # YOLO 설정 파일
│
└── outputs/
    └── verify/               # 검증 이미지 (bbox 그려짐)
        ├── train/
        └── val/
```

## 🔍 검증 모드 설명

3단계 스크립트는 4가지 검증 모드를 지원합니다:

1. **단일 파일 검증**: 특정 파일 하나만 검증
2. **Train 전체 검증**: 모든 학습 데이터 검증
3. **Val 전체 검증**: 모든 검증 데이터 검증
4. **샘플 검증**: 첫 번째 파일로 빠른 테스트

## 📊 YOLO 형식 설명

### Pascal VOC (XML) 형식
```xml
<bndbox>
  <xmin>37</xmin>   <!-- 픽셀 단위 절대좌표 -->
  <ymin>38</ymin>
  <xmax>541</xmax>
  <ymax>61</ymax>
</bndbox>
```

### YOLO (TXT) 형식
```
0 0.484732 0.058864 0.845638 0.027314
```
- `0`: 클래스 ID (0 = row)
- `0.484732`: x_center (정규화, 0~1)
- `0.058864`: y_center (정규화, 0~1)
- `0.845638`: width (정규화, 0~1)
- `0.027314`: height (정규화, 0~1)

### 변환 수식

**좌표 정규화**:
```
X_yolo = X_pixel / ImageWidth
Y_yolo = Y_pixel / ImageHeight
```

**중심점 계산**:
```
Center_x = (Xmin + Xmax) / 2
Center_y = (Ymin + Ymax) / 2
Width = Xmax - Xmin
Height = Ymax - Ymin
```

## 💡 팁

- 모든 스크립트는 프로젝트 루트에서 실행 가능하도록 설계되었습니다
- 각 단계는 독립적으로 실행 가능하지만, 순차적으로 실행하는 것을 권장합니다
- 검증 이미지를 반드시 확인하여 라벨이 올바른지 검토하세요
- 원본 데이터는 `data/` 폴더에 보존됩니다

## 🛠️ 문제 해결

### Python 환경 오류
```bash
conda env create -f environment.yml
conda activate agenda
```

### 데이터가 없다는 오류
```bash
# data 폴더 확인
ls data/images/
ls data/annotations/
```

### 검증 이미지가 생성되지 않음
```bash
# Pillow 설치 확인
pip install pillow>=10
```

## 📝 참고 문서

- `tools/README.md`: 각 Python 스크립트 상세 설명
- `../README.md`: 프로젝트 전체 개요

