import 'dart:collection';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_inappwebview/flutter_inappwebview.dart';
import 'package:url_launcher/url_launcher.dart';

import '../bridge/alcamp_bridge.dart';
import '../config/constants.dart';

/// The single WebView screen that hosts the ALCAMP web app, faithfully
/// reproducing the behaviour of the original `MainActivity`.
class WebViewScreen extends StatefulWidget {
  const WebViewScreen({super.key});

  @override
  State<WebViewScreen> createState() => _WebViewScreenState();
}

class _WebViewScreenState extends State<WebViewScreen> {
  InAppWebViewController? _controller;
  late final AlcampBridge _bridge;
  PullToRefreshController? _pullToRefresh;

  double _progress = 0;
  bool _hasError = false;
  Color _statusBarColor = const Color(AppConfig.backgroundColor);

  @override
  void initState() {
    super.initState();
    _bridge = AlcampBridge(onSetStatusBarColor: _applyStatusBarColor);
    _pullToRefresh = PullToRefreshController(
      settings: PullToRefreshSettings(color: const Color(AppConfig.accentColor)),
      onRefresh: () async => _controller?.reload(),
    );
  }

  void _applyStatusBarColor(Color color) {
    setState(() => _statusBarColor = color);
    SystemChrome.setSystemUIOverlayStyle(
      SystemUiOverlayStyle(
        statusBarColor: color,
        statusBarIconBrightness: _isDark(color) ? Brightness.light : Brightness.dark,
      ),
    );
  }

  bool _isDark(Color c) =>
      (0.299 * c.red + 0.587 * c.green + 0.114 * c.blue) < 140;

  Future<bool> _handleBack() async {
    final controller = _controller;
    if (controller != null && await controller.canGoBack()) {
      controller.goBack();
      return false;
    }
    return true;
  }

  @override
  Widget build(BuildContext context) {
    return PopScope(
      canPop: false,
      onPopInvokedWithResult: (didPop, _) async {
        if (didPop) return;
        if (await _handleBack() && mounted) {
          Navigator.of(context).maybePop();
        }
      },
      child: Scaffold(
        backgroundColor: const Color(AppConfig.backgroundColor),
        body: SafeArea(
          top: true,
          bottom: false,
          child: Stack(
            children: [
              _hasError ? _buildError() : _buildWebView(),
              if (_progress < 1.0 && !_hasError)
                LinearProgressIndicator(
                  value: _progress == 0 ? null : _progress,
                  backgroundColor: Colors.transparent,
                  color: const Color(AppConfig.accentColor),
                  minHeight: 2.5,
                ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildWebView() {
    return InAppWebView(
      initialUrlRequest: URLRequest(url: WebUri(AppConfig.siteUrl)),
      initialUserScripts: UnmodifiableListView([_bridge.injectedInterface]),
      pullToRefreshController: _pullToRefresh,
      initialSettings: InAppWebViewSettings(
        // Match the permissive settings the original WebView used.
        javaScriptEnabled: true,
        domStorageEnabled: true,
        databaseEnabled: true,
        allowFileAccess: true,
        allowContentAccess: true,
        allowFileAccessFromFileURLs: true,
        allowUniversalAccessFromFileURLs: true,
        mediaPlaybackRequiresUserGesture: false,
        useHybridComposition: true,
        supportMultipleWindows: false,
        javaScriptCanOpenWindowsAutomatically: true,
        thirdPartyCookiesEnabled: true,
        useOnDownloadStart: true,
        transparentBackground: true,
        cacheEnabled: true,
        supportZoom: false,
      ),
      onWebViewCreated: (controller) {
        _controller = controller;
        _bridge.register(controller);
      },
      onProgressChanged: (controller, progress) {
        setState(() => _progress = progress / 100);
        if (progress >= 100) _pullToRefresh?.endRefreshing();
      },
      onLoadStart: (controller, url) {
        setState(() {
          _hasError = false;
          _progress = 0;
        });
      },
      onReceivedError: (controller, request, error) {
        if (request.isForMainFrame ?? true) {
          setState(() => _hasError = true);
        }
        _pullToRefresh?.endRefreshing();
      },
      onPermissionRequest: (controller, request) async {
        // Grant camera / microphone / etc. requests coming from the site.
        return PermissionResponse(
          resources: request.resources,
          action: PermissionResponseAction.GRANT,
        );
      },
      shouldOverrideUrlLoading: (controller, action) async {
        final uri = action.request.url;
        if (uri == null) return NavigationActionPolicy.ALLOW;

        // Keep the primary site inside the WebView; send everything else out.
        final scheme = uri.scheme.toLowerCase();
        final isExternalScheme = !(scheme == 'http' || scheme == 'https');
        final isForeignHost =
            (scheme == 'http' || scheme == 'https') && uri.host != AppConfig.primaryHost;

        if (isExternalScheme || isForeignHost) {
          await _openExternally(uri);
          return NavigationActionPolicy.CANCEL;
        }
        return NavigationActionPolicy.ALLOW;
      },
    );
  }

  Future<void> _openExternally(WebUri uri) async {
    try {
      if (await canLaunchUrl(uri)) {
        await launchUrl(uri, mode: LaunchMode.externalApplication);
      }
    } catch (_) {
      /* ignore links the OS cannot handle */
    }
  }

  Widget _buildError() {
    return Container(
      color: const Color(AppConfig.backgroundColor),
      alignment: Alignment.center,
      padding: const EdgeInsets.all(24),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          const Icon(Icons.wifi_off_rounded,
              size: 64, color: Color(AppConfig.accentColor)),
          const SizedBox(height: 16),
          const Text(
            'تعذّر الاتصال بالإنترنت',
            textDirection: TextDirection.rtl,
            style: TextStyle(color: Colors.white, fontSize: 18),
          ),
          const SizedBox(height: 8),
          const Text(
            'تأكد من اتصالك ثم أعد المحاولة',
            textDirection: TextDirection.rtl,
            style: TextStyle(color: Colors.white70, fontSize: 14),
          ),
          const SizedBox(height: 20),
          FilledButton(
            style: FilledButton.styleFrom(
              backgroundColor: const Color(AppConfig.accentColor),
              foregroundColor: const Color(AppConfig.backgroundColor),
            ),
            onPressed: () {
              setState(() => _hasError = false);
              _controller?.loadUrl(
                urlRequest: URLRequest(url: WebUri(AppConfig.siteUrl)),
              );
            },
            child: const Text('إعادة المحاولة'),
          ),
        ],
      ),
    );
  }
}
