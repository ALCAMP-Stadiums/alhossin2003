import 'package:onesignal_flutter/onesignal_flutter.dart';

import '../config/constants.dart';

/// Thin wrapper around the OneSignal SDK.
///
/// Mirrors the push / tagging behaviour of the original native app, which used
/// OneSignal for notifications and stored user tags such as `role`.
class OneSignalService {
  OneSignalService._();
  static final OneSignalService instance = OneSignalService._();

  bool _initialized = false;

  /// Initialise the SDK once, early in app start-up.
  ///
  /// No-op until you configure your own [AppConfig.oneSignalAppId], so this
  /// project never registers against the original app's OneSignal project.
  Future<void> init() async {
    if (_initialized) return;
    if (!AppConfig.oneSignalEnabled) return;
    _initialized = true;

    OneSignal.Debug.setLogLevel(OSLogLevel.warn);
    OneSignal.initialize(AppConfig.oneSignalAppId);

    await OneSignal.Notifications.requestPermission(true);
  }

  /// Current OneSignal subscription (player) id, or null if not yet assigned.
  String? get subscriptionId => OneSignal.User.pushSubscription.id;

  /// Replace/add user tags — backs `AlcampNative.setUserTags`.
  Future<void> setTags(Map<String, String> tags) async {
    if (tags.isEmpty) return;
    OneSignal.User.addTags(tags);
  }

  /// Remove all known tags — backs `AlcampNative.clearUserTags`.
  Future<void> clearTags(List<String> keys) async {
    if (keys.isEmpty) return;
    OneSignal.User.removeTags(keys);
  }

  /// Associate an external id with this device (optional helper for the site).
  Future<void> login(String externalId) async {
    if (externalId.isEmpty) return;
    OneSignal.login(externalId);
  }
}
