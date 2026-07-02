/// Central configuration for the ALCAMP (ملاعب) app.
///
/// Values were reproduced from the original `com.alcamp.app` build (v1.49),
/// which was a WebView shell around the ALCAMP web app exposing a native
/// JavaScript bridge named `AlcampNative`.
class AppConfig {
  AppConfig._();

  /// The web application the shell loads. The original app pointed the
  /// WebView at this GitHub Pages deployment.
  static const String siteUrl = 'https://halzwbyta-alt.github.io/ALCAMP-/';

  /// Host that is allowed to run inside the in-app WebView. External links
  /// (tel:, mailto:, whatsapp, other https hosts) are opened outside.
  static const String primaryHost = 'halzwbyta-alt.github.io';

  /// OneSignal application id (extracted from the original APK).
  static const String oneSignalAppId = '1493a9a5-ef28-49d5-a52b-1d0ef46c227f';

  /// OneSignal REST endpoint used by `AlcampNative.sendOsNotif`.
  static const String oneSignalNotificationsApi =
      'https://onesignal.com/api/v1/notifications';

  /// Brand colours taken from the original theme / launcher icon.
  static const int backgroundColor = 0xFF0A0F1A; // dark navy background
  static const int accentColor = 0xFFA3E635; // lime-green brand accent

  /// Name of the JavaScript object injected into the page so the existing
  /// website keeps working without modification.
  static const String jsBridgeName = 'AlcampNative';

  static const String appName = 'ALCAMP';
}
