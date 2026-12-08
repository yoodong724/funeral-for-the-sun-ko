# Funeral for the Sun 한글 패치

패치 파일은 [Releases](https://github.com/yoodong724/funeral-for-the-sun-ko/releases/tag/steam-27203392)에서 내려받으세요.

## 지원 버전

- **Steam 빌드 `27203392`** (Windows 11 / 여유 공간 11GB 이상)
- 다른 빌드에는 설치되지 않습니다.

## 변경 사항 (27203392)

- Steam 빌드 `27203392` 업데이트에서 바뀐 대사 7건(독재 종료 연도 ‘67→‘77 교정 포함)을 반영했고, 기존 번역과 세이브 호환 키를 유지했습니다.

## 설치 방법

1. 게임과 게임 파일을 바꿀 수 있는 프로그램을 종료합니다.
2. 이전 패치가 설치되어 있다면 이전 `KoreanPatch/restore.cmd`로 먼저 복구하세요. (게임 업데이트 후 복구가 실패하면 Steam 파일 무결성 검사로 원본을 복원하세요.)
3. [Releases](https://github.com/yoodong724/funeral-for-the-sun-ko/releases/tag/steam-27203392)에서 **`funeral-for-the-sun-ko-27203392.zip`**을 내려받아 ZIP 안의 `KoreanPatch` 폴더를 게임 설치 폴더(`funeralforthesun.exe`와 같은 위치)에 넣습니다.
4. `KoreanPatch/install.cmd`를 실행하고 안내에 따라 진행합니다. **영어 표시를 한국어로 대체**하므로 별도 언어 선택은 필요하지 않습니다.

영어로 복구하거나 게임 업데이트 전에는 게임 종료 후 `KoreanPatch/restore.cmd`를 실행하세요. 복구 전에 `backup`·`state` 폴더를 직접 지우지 마세요.

## 참고 사항

- 게임이 회색 창에서 멈춘다면 Steam의 게임 속성 → 일반 → 시작 옵션에 아래 내용을 넣어 실행해 보세요.

```text
--rendering-method mobile --rendering-driver vulkan --windowed --resolution 1280x720
```

- 도입 진행 중 저장한 뒤 불러오면 검은 화면이 남는 현상이 원본에서도 관찰되었습니다. 도입을 마친 뒤 저장하세요.

## 소스 안내

이 저장소에는 설치·복구 런타임과 제작 도구 소스만 포함되어 있으며, 게임 원문·번역문·패치 데이터는 포함하지 않습니다. 실제 설치에는 Releases의 ZIP을 사용하세요. (`project/fonts/noto-sans-cjk/OFL.txt`: Noto Sans CJK KR SIL OFL 1.1)
