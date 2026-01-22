# Data Directory

이 폴더는 Pascal VOC 형식의 원본 데이터를 저장합니다.

## 폴더 구조

```
data/
├── images/       # 원본 이미지 파일 (.jpg)
├── annotations/  # VOC 라벨 파일 (.xml)
└── unlabeled/    # 라벨이 없는 이미지
```

## 데이터 준비

```bash
# 데이터 복사
cp -r ~/data .

# 데이터 정리 (타입별 분류)
cd ..
./examples/1_preprocess_data.sh
```

## 주의사항

- **이미지(.jpg)와 라벨(.xml) 파일은 Git에 추적되지 않습니다**
- 폴더 구조만 유지됩니다 (.gitkeep)
- 데이터는 로컬에서만 관리하세요

