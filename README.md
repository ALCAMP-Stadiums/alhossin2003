# ALCAMP (ملاعب) — Flutter

تطبيق **ALCAMP** (حجز الملاعب) مبنيّ بلغة **Flutter** كـ **مشروع مستقل تماماً**.

مستوحى من فكرة التطبيق الأصلي `com.alcamp.app` (غلاف WebView حول موقع، مع جسر
`AlcampNative` وإشعارات OneSignal)، لكنه **لا يمسّ التطبيق الأصلي ولا يتعارض معه**:
اسم حزمة مختلف، مشروع OneSignal خاص بك، وموقع/رابط مستقل.

An independent Flutter project — its own `applicationId`, its own OneSignal app,
and its own website. It does **not** touch or conflict with the original
`com.alcamp.app`.

---

## الاستقلال عن التطبيق الأصلي / Independence

| العنصر | الأصلي | هذا المشروع |
| --- | --- | --- |
| `applicationId` | `com.alcamp.app` | **`com.alcamp.flutter`** (يتعايشان معاً) |
| OneSignal App ID | `1493a9a5-…` | **خاص بك** (فارغ حتى تضعه — معطّل بأمان) |
| الموقع / URL | `halzwbyta-alt.github.io/ALCAMP-/` | **`docs/`** في هذا المستودع عبر GitHub Pages |

## البنية / Architecture

WebView واحد يحمّل موقع المشروع ويحقن جسر JavaScript يتيح للموقع استدعاء ميزات
النظام الأصلية.

```
lib/
├── main.dart                     # App entry, theme (RTL, dark), OneSignal init
├── config/constants.dart         # URL, OneSignal id, colours, bridge name
├── screens/
│   ├── splash_screen.dart        # Branded splash
│   └── webview_screen.dart       # Main WebView (back nav, file upload,
│                                  #   pull-to-refresh, external links, errors)
├── bridge/alcamp_bridge.dart     # The `AlcampNative` JS interface
└── services/
    ├── onesignal_service.dart    # Init (guarded), user tags (role/type)
    ├── notification_api.dart     # sendOsNotif → OneSignal REST API
    └── call_log_service.dart     # getLastCalledNumber (READ_CALL_LOG)

docs/                             # واجهة تطبيق Alcamp (GitHub Pages)
├── index.html                    # تطبيق Alcamp الكامل (SPA، Supabase، RTL)
├── manifest.json                 # إعدادات PWA
├── icon-192.png / icon-512.png   # أيقونات التطبيق
└── .nojekyll
```

> الواجهة في `docs/` هي واجهة تطبيق Alcamp الفعلية (تطبيق صفحة واحدة يعتمد على
> Supabase)، منسوخة هنا ليكون المشروع مستقلاً بذاته. التطبيق الأصلي كان أساساً
> غلاف WebView حول هذه الواجهة، وهذا المشروع يعيد نفس الشيء بـ Flutter.

## جسر `AlcampNative` / JavaScript bridge

يُحقن على `window.AlcampNative`، والنتائج تُسلَّم عبر Promise وعبر نداءات الصفحة
(`window._osCallback`, `window._lastCallResult`):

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
| `exitApp()` | Closes the app |

## الموقع الجديد عبر GitHub Pages / The new website

هذا المشروع يأتي بموقعه الخاص في مجلد `docs/`. لتفعيله والحصول على **رابط جديد
مستقل**:

1. ادفع الفرع ثم ادمجه في الفرع الافتراضي (`main`).
2. في GitHub: **Settings → Pages → Build and deployment**.
3. اختر **Source: Deploy from a branch**، ثم **Branch: `main` / `docs`**.
4. سيصبح الرابط:  
   `https://alcamp-stadiums.github.io/alhossin2003/`

هذا هو الرابط المضبوط في `lib/config/constants.dart` (`AppConfig.siteUrl`).
غيّره في مكان واحد إن أردت استضافة الموقع في مكان آخر.

## التشغيل / Build & run

```bash
flutter pub get
flutter run                 # debug on a connected device
flutter build apk --release # release APK
```

الناتج: `build/app/outputs/flutter-apk/app-release.apk`.

### إعدادات اختيارية / Optional setup

1. **إشعارات OneSignal:** أنشئ تطبيقاً جديداً على [onesignal.com](https://onesignal.com)،
   وضع الـ App ID في `AppConfig.oneSignalAppId`. حتى تفعل ذلك، تعمل بقية ميزات
   التطبيق بشكل طبيعي والإشعارات معطّلة بأمان.
2. **توقيع الإصدار:** `android/app/build.gradle` يوقّع الإصدار بمفتاح debug ليعمل
   `flutter build apk` مباشرة. استبدله بمفتاحك قبل النشر.
3. **إشعارات REST:** لا تضع مفتاح OneSignal REST داخل التطبيق — مرّر `endpoint`
   خاص بخادمك في الحمولة (انظر `lib/services/notification_api.dart`).

## ملاحظة الأذونات / Permissions

يطلب التطبيق `READ_CALL_LOG` فقط عند استدعاء الموقع لـ `getLastCalledNumber()`
(للتحقق من مكالمة). الإذن يُطلب وقت الاستخدام لا عند التثبيت.
