package com.lokman.atlas2;
import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.os.Handler;
import android.webkit.*;
import android.widget.Toast;
import java.io.*;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.regex.*;

public class MainActivity extends Activity {
  static final String HOST = "atlas.invalid", HOME = "https://" + HOST + "/index.html";
  static final String KLS = "https://raw.githubusercontent.com/lokmanaltinpinar-cpu/Sigiruremeatlasi/main/";
  static final int SURUM = 7;
  WebView atlas;
  volatile boolean hazir = false;
  boolean yedek = false;

  static byte[] oku(InputStream in) throws IOException {
    try { ByteArrayOutputStream o = new ByteArrayOutputStream(); byte[] b = new byte[16384]; int n; while ((n = in.read(b)) > 0) o.write(b, 0, n); return o.toByteArray(); }
    finally { in.close(); }
  }
  static byte[] indir(String yol) throws IOException {
    HttpURLConnection c = (HttpURLConnection) new URL(KLS + yol).openConnection();
    c.setConnectTimeout(10000); c.setReadTimeout(20000);
    try { if (c.getResponseCode() != 200) throw new IOException("yok"); return oku(c.getInputStream()); } finally { c.disconnect(); }
  }
  static void yaz(File f, byte[] b) throws IOException {
    f.getParentFile().mkdirs(); File t = File.createTempFile("gecici", null, f.getParentFile());
    FileOutputStream o = new FileOutputStream(t); try { o.write(b); } finally { o.close(); }
    if (!t.renameTo(f)) { t.delete(); throw new IOException("yazilamadi"); }
  }
  /* yarım ya da eski dosya kullanılmaz */
  static int surum(byte[] b) {
    try { String s = new String(b, "UTF-8"); if (!s.trim().endsWith("</html><!--SON-->")) return 0;
      Matcher m = Pattern.compile("<!--ATLAS-UI (\\d{1,6})-->").matcher(s.substring(0, Math.min(200, s.length()))); return m.find() ? Integer.parseInt(m.group(1)) : 0;
    } catch (Exception e) { return 0; }
  }
  File arayuz() { return new File(getFilesDir(), "arayuz.html"); }
  int bozukSurum() { try { return surum(oku(new FileInputStream(arayuz()))); } catch (IOException e) { return 0; } }
  byte[] sayfa() throws IOException {
    if (!yedek && arayuz().exists()) { byte[] b = oku(new FileInputStream(arayuz())); if (surum(b) > SURUM) return b; }
    return oku(getAssets().open("index.html"));
  }
  static String tur(String p) {
    return p.endsWith(".html") ? "text/html" : p.endsWith(".json") ? "application/json" : p.endsWith(".png") ? "image/png" : p.endsWith(".jpg") ? "image/jpeg" : "application/octet-stream";
  }
  WebResourceResponse ver(String yol) {
    try {
      byte[] b = null;
      if (yol.equals("index.html") || yol.isEmpty()) { b = sayfa(); yol = "index.html"; }
      else if (yol.matches("(s|veri|sekil)/[\\w-]+\\.(jpg|png|json)")) {
        try { b = oku(getAssets().open(yol)); } catch (IOException e) {
          if (yol.startsWith("sekil/")) { File f = new File(getFilesDir(), yol); if (f.exists()) b = oku(new FileInputStream(f)); else { b = indir(yol); try { yaz(f, b); } catch (IOException x) { } } }
        }
      }
      if (b != null) return new WebResourceResponse(tur(yol), "utf-8", new ByteArrayInputStream(b));
    } catch (Exception e) { }
    WebResourceResponse r = new WebResourceResponse("text/plain", "utf-8", new ByteArrayInputStream(new byte[0]));
    r.setStatusCodeAndReasonPhrase(404, "Yok"); return r;
  }
  class Kopru {
    @JavascriptInterface public void hazir(int s) { hazir = true; }
    @JavascriptInterface public void paylas(final String t) {
      runOnUiThread(new Runnable() { @Override public void run() {
        Intent i = new Intent(Intent.ACTION_SEND); i.setType("text/plain"); i.putExtra(Intent.EXTRA_TEXT, t);
        startActivity(Intent.createChooser(i, "Paylaş"));
      } });
    }
  }
  @Override public void onCreate(Bundle b) {
    super.onCreate(b);
    atlas = new WebView(this);
    WebSettings s = atlas.getSettings(); s.setJavaScriptEnabled(true); s.setDomStorageEnabled(true); s.setAllowFileAccess(false); s.setAllowContentAccess(false);
    atlas.addJavascriptInterface(new Kopru(), "Atlas");
    atlas.setWebViewClient(new WebViewClient() {
      @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
        Uri u = r.getUrl(); if (!HOST.equals(u.getHost())) return null;
        String p = u.getPath(); return ver(p == null ? "" : p.replaceFirst("^/", ""));
      }
      public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) { return disari(r.getUrl()); }
      @Override public boolean shouldOverrideUrlLoading(WebView v, String u) { return disari(Uri.parse(u)); }
    });
    atlas.setWebChromeClient(new WebChromeClient());
    setContentView(atlas);
    if (b == null || atlas.restoreState(b) == null) atlas.loadUrl(HOME);
    /* internetten gelen arayüz açılmazsa kurulu olana dön */
    new Handler().postDelayed(new Runnable() { @Override public void run() {
      if (!hazir && !yedek && arayuz().exists()) { yedek = true; getPreferences(0).edit().putInt("bozuk", bozukSurum()).apply(); arayuz().delete(); atlas.loadUrl(HOME); atlas.reload(); }
    } }, 15000);
    new Thread(new Runnable() { @Override public void run() {
      try { byte[] y = indir("uygulama/index.html"); int n = surum(y), e = arayuz().exists() ? surum(oku(new FileInputStream(arayuz()))) : 0; if (n > SURUM && n != e && n != getPreferences(0).getInt("bozuk", 0)) yaz(arayuz(), y); } catch (Exception e) { }
    } }).start();
  }
  boolean disari(Uri u) {
    if (HOST.equals(u.getHost())) return false;
    String p = u.getScheme(); if (!"https".equals(p) && !"http".equals(p)) return true;
    Intent i = new Intent(Intent.ACTION_VIEW, u);
    try { startActivity(new Intent(i).setPackage("com.android.chrome")); }
    catch (Exception e) { try { startActivity(i); } catch (Exception f) { Toast.makeText(this, "Bağlantı açılamadı.", Toast.LENGTH_LONG).show(); } }
    return true;
  }
  @Override protected void onSaveInstanceState(Bundle b) { super.onSaveInstanceState(b); atlas.saveState(b); }
  @Override public void onBackPressed() {
    atlas.evaluateJavascript("window.kapat?kapat():false", new ValueCallback<String>() {
      @Override public void onReceiveValue(String v) { if ("true".equals(v)) return; if (atlas.canGoBack()) atlas.goBack(); else finish(); }
    });
  }
}
