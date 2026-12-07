[English](README.md) | **한국어**

# PS5 Unity Texture Tool (Flet)

PS5 Unity 텍스처를 다루는 Python/Flet GUI입니다. 텍스처 미리보기, 단일 파일 및 폴더 단위 추출·가져오기, 스위즐 및 밉맵 메타데이터 자동 감지를 지원합니다. 스위즐, BC 모드, pipe, xor, offset은 수동으로 지정할 수 있습니다.

## 설치 및 실행

Python 3.12 이상이 필요합니다. Windows에서 테스트했습니다.

```powershell
python -m pip install -r requirements.txt
python app.py
```

## 참고

- 자체 모듈(`ps5_tool/ps5_core.py`)을 사용하며 Unity_Font_Replacer를 불러오지 않습니다.
- Crunch 포맷(`DXT1Crunched`, `DXT5Crunched`)은 UnityPy로 디코딩합니다.
- 추출 파일명으로 직렬화 파일과 PathID를 구분합니다. 기존 PathID/이름은 대상이 하나일 때만 사용합니다.
- 가져오기는 지정한 출력 번들 경로에 저장합니다. 원본과 같은 경로를 지정하면 원본을 덮어쓸 수 있습니다.
- 프로젝트 루트의 `config.json`에 최근 경로, 공통 미리보기 설정, 텍스처별 설정 및 작업 내역이 저장됩니다.

## Unity와의 관계 및 사용 안내

이 프로젝트는 독립적으로 개발되었으며 Unity Technologies와 제휴 관계가 없고, 후원이나 공식 보증을 받지 않습니다. Unity 및 관련 표장은 Unity Technologies 또는 그 계열사의 상표입니다.

이 소프트웨어는 [프로젝트 라이선스](LICENSE)에 따라 관련 법률이 허용하는 범위에서 보증 없이 있는 그대로 제공됩니다. 사용에 따른 위험은 사용자에게 있으므로 백업본에서 작업하고, 접근하거나 수정할 권한이 있는 콘텐츠에만 사용하세요. 프로젝트 라이선스는 제3자 콘텐츠나 구성요소에 관한 권리를 부여하지 않습니다.
