# ALCAMP (ملاعب) — Flutter

إعادة بناء تطبيق **ALCAMP** (حجز الملاعب) بلغة **Flutter**، مطابقًا للتطبيق الأصلي
`com.alcamp.app` (الإصدار 1.49).

A Flutter rebuild of the original ALCAMP Android app. The original was a native
(Kotlin) WebView shell around the ALCAMP web app, exposing a JavaScript bridge
named `AlcampNative`, with OneSignal push notifications and call-log reading.
This project reproduces that behaviour faithfully in Dart/Flutter.

---

## البنية / Architecture

The app is a single WebView that loads the ALCAMP web app and injects a
JavaScript bridge so the existing website works **without any modification**.

```
lib/
├── main.dart                     # App entry, theme (RTL, dark), OneSignal init
├── config/constants.dart         # URL, OneSignal id, colours, bridge name
├── screens/
│   ├── splash_screen.dart        # Branded splash
│   └── webview_screen.dart       # The main WebView (back nav, file upload,
│                                  #   pull-to-refresh, external links, errors)
├── bridge/alcamp_bridge.dart     # The `AlcampNative` JS interface
└── services/
    ├── onesignal_service.dart    # Init, user tags (role/type)
    ├── notification_api.dart     # sendOsNotif → OneSignal REST API
    └── call_log_service.dart     # getLastCalledNumber (READ_CALL_LOG)
```

## جسر `AlcampNative` / JavaScript bridge

The following methods are injected onto `window.AlcampNative`, matching the
original native interface. Async results are delivered both via a returned
Promise and via the original page callbacks (`window._osCallback`,
`window._lastCallResult`):

| Method | Behaviour |
| --- | --- |
| `sendOsNotif(payload)` | Sends a OneSignal push; result → `window._osCallback` |
| `getLastCalledNumber()` | Returns last dialled number; → `window._lastCallResult` |
| `fetchAndReturnLastCall()` | Alias of `getLastCalledNumber` |
| `setUserTags(tags)` | Sets OneSignal user tags (e.g. `role`) |
| `clearUserTags([keys])` | Removes OneSignal user tags |
| `setStatusBarColor("#RRGGBB")` | Changes the status-bar colour |
| `getUserAgentString()` | Returns the WebView user agent |
| `getSubscriptionId()` / `getNotifications()` | OneSignal subscription info |

## القيم المستخرجة من التطبيق الأصلي / Values from the original APK

- **Web app URL:** `https://halzwbyta-alt.github.io/ALCAMP-/`
- **OneSignal App ID:** `1493a9a5-ef28-49d5-a52b-1d0ef46c227f`
- **Package / applicationId:** `com.alcamp.app`
- **Version:** `1.49 (14)`
- **Brand colours:** background `#0A0F1A`, accent `#A3E635`

## التشغيل / Build & run

```bash
flutter pub get
flutter run                 # debug on a connected device
flutter build apk --release # release APK
```

### إعدادات مطلوبة / Required setup

1. **OneSignal push:** configure your FCM credentials in the OneSignal
   dashboard for app id `1493a9a5-…`. No `google-services.json` is needed in the
   app because the OneSignal SDK handles FCM registration.
2. **Release signing:** `android/app/build.gradle` currently signs release
   builds with the debug key so `flutter build apk` works immediately. Add your
   own keystore (`android/key.properties`) before publishing to the Play Store.
3. **REST notifications:** `sendOsNotif` posts to the OneSignal REST API. Do
   **not** ship a OneSignal REST API key inside the client — prefer proxying the
   call through your own backend by passing an `endpoint` in the payload. See
   `lib/services/notification_api.dart`.

## ملاحظة حول الأذونات / Permissions note

The app requests `READ_CALL_LOG` because the web app can call
`getLastCalledNumber()` to confirm a verification call was placed — this mirrors
the original app. The permission is requested at runtime only when that feature
is used.
