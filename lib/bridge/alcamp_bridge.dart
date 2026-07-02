import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_inappwebview/flutter_inappwebview.dart';

import '../config/constants.dart';
import '../services/call_log_service.dart';
import '../services/notification_api.dart';
import '../services/onesignal_service.dart';

/// Recreates the `AlcampNative` JavaScript interface that the original native
/// Android app exposed to its WebView, so the existing web app keeps working
/// without any changes.
///
/// The original interface used two callback conventions on the page:
///   * `window._osCallback(resultJson)`   after `sendOsNotif`
///   * `window._lastCallResult(number)`   after `getLastCalledNumber`
/// Both are reproduced here.
class AlcampBridge {
  AlcampBridge({required this.onSetStatusBarColor});

  /// Called when the page requests a status-bar colour change.
  final void Function(Color color) onSetStatusBarColor;

  /// A user script (injected at document start) that defines the global
  /// `window.AlcampNative` object mapping every method onto Flutter handlers.
  UserScript get injectedInterface => UserScript(
        source: _jsShim,
        injectionTime: UserScriptInjectionTime.AT_DOCUMENT_START,
        forMainFrameOnly: false,
      );

  /// Register the native side of every bridged method on [controller].
  void register(InAppWebViewController controller) {
    controller.addJavaScriptHandler(
      handlerName: 'sendOsNotif',
      callback: _handleSendOsNotif,
    );
    controller.addJavaScriptHandler(
      handlerName: 'getLastCalledNumber',
      callback: _handleGetLastCalledNumber,
    );
    controller.addJavaScriptHandler(
      handlerName: 'fetchAndReturnLastCall',
      callback: _handleGetLastCalledNumber,
    );
    controller.addJavaScriptHandler(
      handlerName: 'setUserTags',
      callback: _handleSetUserTags,
    );
    controller.addJavaScriptHandler(
      handlerName: 'clearUserTags',
      callback: _handleClearUserTags,
    );
    controller.addJavaScriptHandler(
      handlerName: 'setStatusBarColor',
      callback: _handleSetStatusBarColor,
    );
    controller.addJavaScriptHandler(
      handlerName: 'getSubscriptionId',
      callback: (_) => OneSignalService.instance.subscriptionId,
    );
    controller.addJavaScriptHandler(
      handlerName: 'getNotifications',
      callback: (_) => {'subscriptionId': OneSignalService.instance.subscriptionId},
    );
    controller.addJavaScriptHandler(
      handlerName: 'exitApp',
      callback: (_) {
        SystemNavigator.pop();
        return null;
      },
    );
    controller.addJavaScriptHandler(
      handlerName: 'log',
      callback: (args) {
        debugPrint('[AlcampNative.log] ${args.join(' ')}');
        return null;
      },
    );
  }

  Future<Map<String, dynamic>> _handleSendOsNotif(List<dynamic> args) async {
    final payload = _firstAsMap(args);
    try {
      return await NotificationApi.instance.send(payload);
    } catch (e) {
      return {'ok': false, 'error': e.toString()};
    }
  }

  Future<String> _handleGetLastCalledNumber(List<dynamic> args) async {
    try {
      return await CallLogService.instance.lastCalledNumber();
    } catch (_) {
      return '';
    }
  }

  Future<bool> _handleSetUserTags(List<dynamic> args) async {
    final map = _firstAsMap(args)
        .map((k, v) => MapEntry(k, v?.toString() ?? ''));
    await OneSignalService.instance.setTags(map);
    return true;
  }

  Future<bool> _handleClearUserTags(List<dynamic> args) async {
    List<String> keys;
    if (args.isNotEmpty && args.first is List) {
      keys = (args.first as List).map((e) => e.toString()).toList();
    } else {
      // Default tag keys the original app used.
      keys = const ['role', 'type'];
    }
    await OneSignalService.instance.clearTags(keys);
    return true;
  }

  bool _handleSetStatusBarColor(List<dynamic> args) {
    if (args.isEmpty) return false;
    final color = _parseColor(args.first.toString());
    if (color == null) return false;
    onSetStatusBarColor(color);
    return true;
  }

  Map<String, dynamic> _firstAsMap(List<dynamic> args) {
    if (args.isEmpty) return {};
    final first = args.first;
    if (first is Map) {
      return first.map((k, v) => MapEntry(k.toString(), v));
    }
    if (first is String) {
      try {
        final decoded = jsonDecode(first);
        if (decoded is Map) {
          return decoded.map((k, v) => MapEntry(k.toString(), v));
        }
      } catch (_) {}
    }
    return {'value': first};
  }

  Color? _parseColor(String value) {
    var hex = value.trim().replaceFirst('#', '');
    if (hex.length == 6) hex = 'FF$hex';
    if (hex.length != 8) return null;
    final intVal = int.tryParse(hex, radix: 16);
    return intVal == null ? null : Color(intVal);
  }

  /// The JS injected into every page. It defines `window.AlcampNative` with the
  /// same method names the original site expects.
  static const String _jsShim = r'''
(function () {
  if (window.AlcampNative && window.AlcampNative.__flutter) return;
  function call(name, arg) {
    try {
      return window.flutter_inappwebview.callHandler(name, arg);
    } catch (e) {
      return Promise.reject(e);
    }
  }
  window.AlcampNative = {
    __flutter: true,

    // Push notification via OneSignal REST. Accepts an object or JSON string.
    // Result is delivered both as a returned Promise and via window._osCallback.
    sendOsNotif: function (payload) {
      var data = payload;
      if (typeof payload === 'string') {
        try { data = JSON.parse(payload); } catch (e) { data = { contents: payload }; }
      }
      return call('sendOsNotif', data).then(function (res) {
        try {
          if (typeof window._osCallback === 'function') {
            window._osCallback(JSON.stringify(res));
          }
        } catch (e) {}
        return res;
      });
    },

    // Reads last dialled number. Delivered via window._lastCallResult + Promise.
    getLastCalledNumber: function () {
      return call('getLastCalledNumber').then(function (num) {
        try {
          if (typeof window._lastCallResult === 'function') {
            window._lastCallResult(num || '');
          }
        } catch (e) {}
        return num || '';
      });
    },
    fetchAndReturnLastCall: function () {
      return this.getLastCalledNumber();
    },

    // OneSignal user tags.
    setUserTags: function (tags) {
      var data = tags;
      if (typeof tags === 'string') {
        try { data = JSON.parse(tags); } catch (e) { data = {}; }
      }
      return call('setUserTags', data);
    },
    clearUserTags: function (keys) {
      return call('clearUserTags', keys || null);
    },

    // Status bar colour, e.g. "#0a0f1a".
    setStatusBarColor: function (color) {
      return call('setStatusBarColor', color);
    },

    // User agent helpers (synchronous return kept for compatibility).
    getUserAgentString: function () {
      return navigator.userAgent;
    },
    setUserAgentString: function (ua) {
      return call('setUserAgentString', ua);
    },

    // OneSignal subscription info.
    getSubscriptionId: function () { return call('getSubscriptionId'); },
    getNotifications: function () { return call('getNotifications'); },

    // Close the app.
    exitApp: function () { return call('exitApp'); },

    log: function () {
      return call('log', Array.prototype.slice.call(arguments).join(' '));
    }
  };
})();
''';
}
