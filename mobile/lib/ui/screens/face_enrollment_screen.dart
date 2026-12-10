import 'dart:typed_data';

import 'package:camera/camera.dart';
import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../constants/app_colors.dart';
import '../../logic/face_auth/face_auth_bloc.dart';
import '../../logic/face_auth/face_auth_event.dart';
import '../../logic/face_auth/face_auth_state.dart';
import '../../repositories/face_auth_repository.dart';
import '../../services/face_capture_service.dart';
import '../widgets/face_oval_overlay.dart';

/// Biometric Consent + Step-up Password + 3-Frame Face Enrollment Screen.
class FaceEnrollmentScreen extends StatefulWidget {
  const FaceEnrollmentScreen({super.key, required this.lang});
  final String lang;

  @override
  State<FaceEnrollmentScreen> createState() => _FaceEnrollmentScreenState();
}

class _FaceEnrollmentScreenState extends State<FaceEnrollmentScreen> {
  final _captureService = FaceCaptureService();
  final _passwordCtrl = TextEditingController();
  final List<Uint8List> _frames = [];

  CameraController? _cameraController;
  FaceChallengeModel? _challenge;
  bool _consentAccepted = false;
  bool _capturing = false;
  String? _cameraError;

  @override
  void initState() {
    super.initState();
    context.read<FaceAuthBloc>().add(const FaceStatusRequested());
    _initCamera();
  }

  Future<void> _initCamera() async {
    try {
      final ctrl = await _captureService.initializeFrontCamera();
      if (mounted) setState(() => _cameraController = ctrl);
    } catch (e) {
      if (mounted) setState(() => _cameraError = e.toString());
    }
  }

  @override
  void dispose() {
    _captureService.dispose();
    _passwordCtrl.dispose();
    super.dispose();
  }

  void _beginEnrollment() {
    if (!_consentAccepted) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            widget.lang == 'my'
                ? 'Biometric ခွင့်ပြုချက်ကို အမှန်ခြစ်ပေးပါ'
                : 'Please accept biometric consent first',
          ),
        ),
      );
      return;
    }
    if (_passwordCtrl.text.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            widget.lang == 'my'
                ? 'လက်ရှိစကားဝှက်ကို ပြန်လည်ထည့်သွင်းပါ'
                : 'Enter your current password to continue',
          ),
        ),
      );
      return;
    }
    setState(() {
      _frames.clear();
      _challenge = null;
    });
    context.read<FaceAuthBloc>().add(
          const FaceChallengeRequested(purpose: 'ENROLL'),
        );
  }

  Future<void> _captureEnrollFrame() async {
    if (_capturing || _challenge == null) return;
    setState(() => _capturing = true);
    try {
      final captured = await _captureService.captureFrame();
      if (!mounted) return;
      if (captured.faceCount != 1) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              widget.lang == 'my'
                  ? 'မျက်နှာတစ်ဦးတည်းကို ရှင်းလင်းစွာ ချိန်ပါ'
                  : 'Ensure exactly one face is visible',
            ),
          ),
        );
        return;
      }
      setState(() => _frames.add(captured.bytes));
      if (_frames.length >= 3) {
        context.read<FaceAuthBloc>().add(
              FaceEnrollSubmitted(
                challengeId: _challenge!.challengeId,
                currentPassword: _passwordCtrl.text,
                frames: List<Uint8List>.from(_frames),
                grantConsentFirst: true,
              ),
            );
      }
    } finally {
      if (mounted) setState(() => _capturing = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final my = widget.lang == 'my';
    return Scaffold(
      appBar: AppBar(
        title: Text(my ? 'Face Login မှတ်ပုံတင်ရန်' : 'Face Login Setup'),
      ),
      body: BlocConsumer<FaceAuthBloc, FaceAuthState>(
        listener: (context, state) {
          if (state is FaceChallengeReady) {
            setState(() => _challenge = state.challenge);
          } else if (state is FaceEnrollSuccess) {
            setState(() {
              _frames.clear();
              _challenge = null;
            });
            ScaffoldMessenger.of(context).showSnackBar(
              SnackBar(
                content: Text(
                  my
                      ? 'မျက်နှာမှတ်ပုံတင်ခြင်း အောင်မြင်ပါသည်'
                      : 'Face enrollment succeeded',
                ),
              ),
            );
          } else if (state is FaceAuthFailure) {
            setState(() {
              _frames.clear();
              _challenge = null;
            });
          }
        },
        builder: (context, state) {
          final isBusy = state is FaceAuthBusy;
          final status = state is FaceAuthIdle
              ? state.status
              : state is FaceEnrollSuccess
                  ? state.status
                  : null;
          final errorMsg = state is FaceAuthFailure ? state.message : null;

          return SingleChildScrollView(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                if (status != null && status.enrolled)
                  Card(
                    child: ListTile(
                      leading: const Icon(Icons.verified_user, color: AppColors.clinicalPrimary),
                      title: Text(my ? 'Face Login ဖွင့်ထားပြီး' : 'Face Login Active'),
                      subtitle: Text(
                        '${status.templateCount} encrypted templates · ${status.modelVersion ?? ""}',
                      ),
                      trailing: IconButton(
                        tooltip: my ? 'ဖျက်သိမ်းမည်' : 'Remove Face Data',
                        icon: const Icon(Icons.delete_outline, color: AppColors.dangerRed),
                        onPressed: isBusy
                            ? null
                            : () => context.read<FaceAuthBloc>().add(
                                  const FaceEnrollmentDeleted(revokeConsent: true),
                                ),
                      ),
                    ),
                  ),
                const SizedBox(height: 10),
                CheckboxListTile(
                  value: _consentAccepted,
                  onChanged: (v) => setState(() => _consentAccepted = v ?? false),
                  contentPadding: EdgeInsets.zero,
                  title: Text(
                    my
                        ? 'မျက်နှာ Biometric Template (Encrypt လုပ်ပြီး) ကို Face Login အတွက် သိမ်းဆည်းရန် သဘောတူပါသည်။ (ဓာတ်ပုံမူရင်းများ မသိမ်းဆည်းပါ)'
                        : 'I consent to storing encrypted facial templates for Face Login (raw photos are never stored).',
                    style: const TextStyle(fontSize: 13),
                  ),
                ),
                TextField(
                  controller: _passwordCtrl,
                  obscureText: true,
                  decoration: InputDecoration(
                    labelText: my
                        ? 'အတည်ပြုရန် လက်ရှိစကားဝှက်'
                        : 'Current Password (Step-up Verification)',
                    prefixIcon: const Icon(Icons.lock_outline),
                  ),
                ),
                const SizedBox(height: 12),
                if (errorMsg != null)
                  Container(
                    padding: const EdgeInsets.all(10),
                    margin: const EdgeInsets.only(bottom: 12),
                    decoration: BoxDecoration(
                      color: AppColors.dangerBg,
                      borderRadius: BorderRadius.circular(8),
                      border: Border.all(color: AppColors.dangerRed),
                    ),
                    child: Text(
                      errorMsg,
                      style: const TextStyle(color: AppColors.dangerRed),
                    ),
                  ),
                AspectRatio(
                  aspectRatio: 3 / 4,
                  child: ClipRRect(
                    borderRadius: BorderRadius.circular(14),
                    child: _cameraError != null
                        ? Center(child: Text(_cameraError!))
                        : _cameraController == null ||
                                !_cameraController!.value.isInitialized
                            ? const Center(child: CircularProgressIndicator())
                            : Stack(
                                fit: StackFit.expand,
                                children: [
                                  CameraPreview(_cameraController!),
                                  FaceOvalOverlay(
                                    instruction: _challenge == null
                                        ? (my
                                            ? 'မှတ်ပုံတင်ရန် "Start Enrollment" နှိပ်ပါ'
                                            : 'Tap "Start Enrollment" to capture 3 angles')
                                        : (my
                                            ? 'ရှေ့၊ ဘယ်၊ ညာ အနည်းငယ်လှည့်၍ ပုံ ၃ ပုံ ရိုက်ပါ'
                                            : 'Capture 3 frames (front & slight head turn)'),
                                    capturedCount: _frames.length,
                                    targetCount: 3,
                                  ),
                                ],
                              ),
                  ),
                ),
                const SizedBox(height: 14),
                if (_challenge == null)
                  FilledButton.icon(
                    onPressed: isBusy ? null : _beginEnrollment,
                    icon: const Icon(Icons.face_retouching_natural),
                    label: Text(my ? 'မှတ်ပုံတင်ခြင်း စတင်မည်' : 'Start Enrollment'),
                  )
                else
                  FilledButton.icon(
                    onPressed: (isBusy || _capturing) ? null : _captureEnrollFrame,
                    icon: const Icon(Icons.camera_alt_outlined),
                    label: Text(
                      isBusy
                          ? (my ? 'သိမ်းဆည်းနေသည်...' : 'Enrolling...')
                          : (my
                              ? 'ပုံရိုက်ယူမည် (${_frames.length + 1}/3)'
                              : 'Capture Frame (${_frames.length + 1}/3)'),
                    ),
                  ),
              ],
            ),
          );
        },
      ),
    );
  }
}
