import 'package:call_log/call_log.dart';
import 'package:permission_handler/permission_handler.dart';

/// Reads the most recent dialled number from the device call log.
///
/// Reproduces `AlcampNative.getLastCalledNumber` / `fetchAndReturnLastCall`
/// from the original app, which held the `READ_CALL_LOG` permission. This is
/// typically used to confirm that the user placed a verification call.
///
/// This feature is Android-only. On other platforms it returns an empty result.
class CallLogService {
  CallLogService._();
  static final CallLogService instance = CallLogService._();

  /// Ensure the READ_CALL_LOG permission is granted, requesting it if needed.
  Future<bool> ensurePermission() async {
    final status = await Permission.phone.status;
    if (status.isGranted) return true;
    final result = await Permission.phone.request();
    return result.isGranted;
  }

  /// Returns the last number the user dialled (outgoing), or the last logged
  /// call of any type if no outgoing call exists. Empty string when unavailable
  /// or permission denied.
  Future<String> lastCalledNumber() async {
    if (!await ensurePermission()) return '';

    final Iterable<CallLogEntry> entries = await CallLog.query(
      dateFrom:
          DateTime.now().subtract(const Duration(days: 30)).millisecondsSinceEpoch,
    );
    if (entries.isEmpty) return '';

    final sorted = entries.toList()
      ..sort((a, b) => (b.timestamp ?? 0).compareTo(a.timestamp ?? 0));

    // Prefer the most recent outgoing call, fall back to the latest entry.
    final outgoing = sorted.firstWhere(
      (e) => e.callType == CallType.outgoing,
      orElse: () => sorted.first,
    );
    return outgoing.number ?? '';
  }
}
