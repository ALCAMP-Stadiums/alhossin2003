import 'package:flutter/material.dart';

import '../config/constants.dart';
import 'webview_screen.dart';

/// Brief branded splash shown while OneSignal and the WebView warm up, echoing
/// the launch experience of the original app.
class SplashScreen extends StatefulWidget {
  const SplashScreen({super.key});

  @override
  State<SplashScreen> createState() => _SplashScreenState();
}

class _SplashScreenState extends State<SplashScreen> {
  @override
  void initState() {
    super.initState();
    Future.delayed(const Duration(milliseconds: 900), () {
      if (!mounted) return;
      Navigator.of(context).pushReplacement(
        MaterialPageRoute(builder: (_) => const WebViewScreen()),
      );
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(AppConfig.backgroundColor),
      body: Center(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            ClipRRect(
              borderRadius: BorderRadius.circular(28),
              child: Image.asset(
                'assets/logo.png',
                width: 120,
                height: 120,
                errorBuilder: (_, __, ___) => const Icon(
                  Icons.stadium_rounded,
                  size: 96,
                  color: Color(AppConfig.accentColor),
                ),
              ),
            ),
            const SizedBox(height: 20),
            const Text(
              'Alcamp — حجز الملاعب',
              textDirection: TextDirection.rtl,
              style: TextStyle(
                color: Color(AppConfig.accentColor),
                fontSize: 22,
                fontWeight: FontWeight.bold,
                letterSpacing: 1.2,
              ),
            ),
            const SizedBox(height: 24),
            const SizedBox(
              width: 26,
              height: 26,
              child: CircularProgressIndicator(
                strokeWidth: 2.4,
                color: Color(AppConfig.accentColor),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
