set -e; cd /home/claude/apk; unset JAVA_TOOL_OPTIONS
J=/usr/lib/android-sdk/platforms/android-23/android.jar
rm -rf out;mkdir -p out/c
javac -nowarn -encoding UTF-8 -source 8 -target 8 -bootclasspath $J -d out/c src/com/lokman/atlas2/*.java
dalvik-exchange --dex --min-sdk-version=24 --output=out/classes.dex out/c
aapt package -f -M AndroidManifest.xml -S res -A assets -I $J -0 arsc -F out/u.apk
(cd out && aapt add u.apk classes.dex >/dev/null)
zipalign -f 4 out/u.apk out/a.apk
[ -f key.jks ] || { openssl rand -hex 12 > key.txt; keytool -genkeypair -keystore key.jks -storepass $(cat key.txt) -keypass $(cat key.txt) -alias a -keyalg RSA -keysize 2048 -validity 10000 -dname "CN=Sigir Ureme Atlasi"; }
apksigner sign --ks key.jks --ks-pass file:key.txt --out Ureme-Atlasi-7.apk out/a.apk
apksigner verify -v --min-sdk-version 24 Ureme-Atlasi-7.apk | grep Verif
aapt dump badging Ureme-Atlasi-7.apk | grep -E "^package|sdk|target|label=|launch|permission"
ls -la *.apk
