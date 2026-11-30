#!/bin/bash
# 신양愛소리 v2 APK 빌드. 사용: ./build.sh  (결과: out/sinyang-sori-v2.apk)
# v1과 나란히 설치되도록 패키지 이름을 kr.sinyang.sori.v2 로 바꿔 만든다. 도구(tools/*.jar) 준비는 ../../안드로이드앱/빌드소스/README.md 참고.
set -euo pipefail
export LC_ALL=C.UTF-8
cd "$(dirname "$0")"
AAPT2=$(python3 -c "import aapt2,os;print(os.path.join(os.path.dirname(aapt2.__file__),'bin','Linux','aapt2'))")
JAR=tools/android-all.jar
chmod +x "$AAPT2" 2>/dev/null || true
rm -rf out assets && mkdir -p out/cls out/dex
python3 ../build.py --apk
$AAPT2 compile --dir res -o out/res.zip
$AAPT2 link -o out/base.apk -I $JAR --manifest AndroidManifest.xml -A assets --rename-manifest-package kr.sinyang.sori.v2 \
  --min-sdk-version 24 --target-sdk-version 34 --version-code 25 --version-name 2.1.4 out/res.zip
javac -nowarn --release 8 -cp $JAR -d out/cls $(find src -name '*.java') 2>&1 | grep -v "warning\|JAVA_TOOL" || true
java -cp tools/dx.jar com.android.dx.command.Main --dex --min-sdk-version=24 --output=out/dex/classes.dex out/cls 2>&1 | grep -v JAVA_TOOL || true
(cd out/dex && zip -q ../base.apk classes.dex)
python3 align.py out/base.apk out/aligned.apk
javac -nowarn -cp tools/apksig.jar -d tools/signer tools/signer/Sign.java 2>&1 | grep -v JAVA_TOOL || true
[ -f tools/demo.keystore ] || keytool -genkeypair -keystore tools/demo.keystore -storepass android -keypass android \
  -alias demo -keyalg RSA -keysize 2048 -validity 10000 -dname "CN=Sinyang Sori Demo" 2>/dev/null
java --add-exports java.base/sun.security.x509=ALL-UNNAMED --add-exports java.base/sun.security.pkcs=ALL-UNNAMED --add-opens java.base/sun.security.x509=ALL-UNNAMED -cp tools/apksig.jar:tools/signer Sign tools/demo.keystore out/aligned.apk out/sinyang-sori-v2.apk 2>&1 | grep -v JAVA_TOOL
ls -la out/sinyang-sori-v2.apk
