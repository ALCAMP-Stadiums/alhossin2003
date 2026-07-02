/// Central configuration for the ALCAMP (ملاعب) Flutter app.
///
/// This is an INDEPENDENT project. It intentionally uses its own identifiers so
/// it never touches or conflicts with the original `com.alcamp.app` build
/// (different applicationId, its own OneSignal app, its own website URL).
class AppConfig {
  AppConfig._();

  /// The web application this shell loads.
  ///
  /// A copy of the Alcamp web app is served from `docs/` in this repository via
  /// GitHub Pages, so this project is self-contained and independent of the
  /// original deployment. Change this to your own URL at any time.
  static const String siteUrl = 'https://alcamp-stadiums.github.io/alhossin2003/';

  /// Host allowed to run inside the in-app WebView. Anything else (tel:,
  /// mailto:, whatsapp, other https hosts) opens outside the app.
  /// Derived from [siteUrl] so the two never drift apart.
  static String get primaryHost => Uri.parse(siteUrl).host;

  /// OneSignal application id for THIS project.
  ///
  /// Empty by default so the app never registers against the original app's
  /// OneSignal project. Create your own app at https://onesignal.com and paste
  /// its id here to enable push notifications.
  static const String oneSignalAppId = '';

  /// True when a real OneSignal app id has been configured.
  static bool get oneSignalEnabled => oneSignalAppId.trim().isNotEmpty;

  /// OneSignal REST endpoint used by `AlcampNative.sendOsNotif`.
  static const String oneSignalNotificationsApi =
      'https://onesignal.com/api/v1/notifications';

  /// Brand colours taken from the original web app theme (manifest theme_color
  /// #16a34a on background #0a0f1a).
  static const int backgroundColor = 0xFF0A0F1A; // dark navy background
  static const int accentColor = 0xFF16A34A; // green brand accent

  /// Name of the JavaScript object injected into the page so a web app can call
  /// native features (kept identical to the original bridge name for
  /// compatibility with existing ALCAMP web code).
  static const String jsBridgeName = 'AlcampNative';

  static const String appName = 'ALCAMP';
}
