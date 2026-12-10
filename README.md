# Claude Biz

업무 프로필(Shelter)에 복제된 Claude 앱을 개인 프로필에서 바로 실행하는 런처 전용 미니 앱.
패키지가 달라서 레노버 독에 고정할 수 있다.

- 아이콘을 누르면 `LauncherApps.startMainActivity`로 업무 프로필의 Claude를 실행하고 바로 종료 (투명 테마, UI·권한 없음)
- 업무 프로필과 Claude 패키지는 실행할 때 찾는다 (`UserManager.getUserProfiles()` + `com.anthropic.*` 런처 액티비티)
- 업무 프로필 일시중지 / 프로필 없음 / Claude 없음 / 실행 오류는 토스트로 안내

## 설치
`dist/ClaudeBiz-1.0-debug.apk`를 태블릿에서 열어 설치 (또는 `adb install -r`).

## 빌드
```
echo "sdk.dir=/path/to/android-sdk" > local.properties
./gradlew :app:assembleDebug
```
`keystore/debug.keystore`로 서명하므로 다시 빌드해도 덮어쓰기 설치가 된다.

## 아이콘
`tools/make_icons.py`로 생성. 원본은 Play 스토어의 Claude 아이콘, 서류가방은 Apple 이모지(U+1F4BC).
둥근 사각형 마스크 기준으로 배치했다. 개인 기기 전용이며 배포하지 않는다.
