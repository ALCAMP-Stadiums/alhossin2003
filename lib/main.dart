import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import 'config/constants.dart';
import 'screens/splash_screen.dart';
import 'services/onesignal_service.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();

  SystemChrome.setSystemUIOverlayStyle(
    const SystemUiOverlayStyle(
      statusBarColor: Color(AppConfig.backgroundColor),
      statusBarIconBrightness: Brightness.light,
    ),
  );

  // Initialise push/notification stack (best-effort — never blocks launch).
  OneSignalService.instance.init();

  runApp(const AlcampApp());
}

class AlcampApp extends StatelessWidget {
  const AlcampApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: AppConfig.appName,
      debugShowCheckedModeBanner: false,
      // The web app is Arabic and right-to-left.
      locale: const Locale('ar'),
      builder: (context, child) => Directionality(
        textDirection: TextDirection.rtl,
        child: child ?? const SizedBox.shrink(),
      ),
      theme: ThemeData(
        useMaterial3: true,
        brightness: Brightness.dark,
        scaffoldBackgroundColor: const Color(AppConfig.backgroundColor),
        colorScheme: ColorScheme.fromSeed(
          seedColor: const Color(AppConfig.accentColor),
          brightness: Brightness.dark,
          surface: const Color(AppConfig.backgroundColor),
        ),
      ),
      home: const SplashScreen(),
    );
  }
}
