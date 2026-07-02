import 'dart:convert';

import 'package:http/http.dart' as http;

import '../config/constants.dart';

/// Sends push notifications through the OneSignal REST API.
///
/// Reproduces `AlcampNative.sendOsNotif` from the original app, which POSTed to
/// `https://onesignal.com/api/v1/notifications`.
///
/// Security note: the original app called this endpoint directly from the
/// device, which requires the OneSignal REST API key. Shipping a REST key inside
/// a client app is insecure, so this implementation supports two modes:
///
///  * If the website passes a `restApiKey` in the payload (matching the old
///    behaviour), it is used as-is.
///  * Otherwise the request is expected to be proxied by your own backend by
///    supplying a full `endpoint` in the payload. Prefer this in production.
class NotificationApi {
  NotificationApi._();
  static final NotificationApi instance = NotificationApi._();

  /// [payload] is the decoded JSON object passed from JavaScript. Supported
  /// keys (all optional unless noted):
  ///   headings   : Map<lang,String> or String  (notification title)
  ///   contents   : Map<lang,String> or String  (notification body, required)
  ///   playerIds  : List<String>                (target subscription ids)
  ///   segments   : List<String>                (target segments)
  ///   externalIds: List<String>                (target external user ids)
  ///   data       : Map                         (custom additional data)
  ///   url        : String                      (launch url)
  ///   restApiKey : String                      (OneSignal REST key)
  ///   endpoint   : String                      (override REST endpoint / proxy)
  Future<Map<String, dynamic>> send(Map<String, dynamic> payload) async {
    final body = <String, dynamic>{
      'app_id': AppConfig.oneSignalAppId,
    };

    body['contents'] = _asLangMap(payload['contents']);
    if (payload['headings'] != null) {
      body['headings'] = _asLangMap(payload['headings']);
    }
    if (payload['playerIds'] is List) {
      body['include_player_ids'] = payload['playerIds'];
    }
    if (payload['externalIds'] is List) {
      body['include_external_user_ids'] = payload['externalIds'];
    }
    if (payload['segments'] is List) {
      body['included_segments'] = payload['segments'];
    } else if (payload['playerIds'] == null && payload['externalIds'] == null) {
      // Sensible default matching a "notify everyone" call.
      body['included_segments'] = const ['Subscribed Users'];
    }
    if (payload['data'] != null) body['data'] = payload['data'];
    if (payload['url'] != null) body['url'] = payload['url'];

    final endpoint =
        (payload['endpoint'] as String?) ?? AppConfig.oneSignalNotificationsApi;

    final headers = <String, String>{
      'Content-Type': 'application/json; charset=utf-8',
      'Accept': 'application/json',
    };
    final restKey = payload['restApiKey'] as String?;
    if (restKey != null && restKey.isNotEmpty) {
      headers['Authorization'] = 'Basic $restKey';
    }

    final resp = await http.post(
      Uri.parse(endpoint),
      headers: headers,
      body: jsonEncode(body),
    );

    Map<String, dynamic> parsed;
    try {
      parsed = jsonDecode(resp.body) as Map<String, dynamic>;
    } catch (_) {
      parsed = {'raw': resp.body};
    }
    return {
      'ok': resp.statusCode >= 200 && resp.statusCode < 300,
      'status': resp.statusCode,
      'response': parsed,
    };
  }

  /// OneSignal expects `{lang: text}`. Accept either a plain string (treated as
  /// English + Arabic) or an already-shaped map.
  Map<String, String> _asLangMap(dynamic value) {
    if (value is Map) {
      return value.map((k, v) => MapEntry(k.toString(), v.toString()));
    }
    final text = value?.toString() ?? '';
    return {'en': text, 'ar': text};
  }
}
