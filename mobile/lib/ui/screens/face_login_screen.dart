import 'dart:typed_data';

import 'package:camera/camera.dart';
import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../constants/app_colors.dart';
import '../../logic/auth/auth_bloc.dart';
import '../../logic/auth/auth_event.dart';
import '../../logic/face_auth/face_auth_bloc.dart';
import '../../logic/face_auth/face_auth_event.dart';
import '../../logic/face_auth/face_auth_state.dart';
import '../../repositories/face_auth_repository.dart';
import '../../services/face_capture_service.dart';
import '../widgets/face_oval_overlay.dart';

/// 1:1 Face Verification Login Screen with active challenge guidance & ADMIN password step.
class FaceLoginScreen extends StatefulWidget {
  const FaceLoginScreen({
    super.key,
    required this.lang,
    this.initialUserHint,
  });

  final String lang;
  final String? initialUserHint;

  @override
  State<FaceLoginScreen> createState() => _FaceLoginScreenState();
}

class _FaceLoginScreenState extends State<FaceLoginScreen> {
  final _captureService = FaceCaptureService();
  final _userHintCtrl = TextEditingController();
  final _adminPasswordCtrl = TextEditingController();
  final List<Uint8List> _frames = [];

  CameraController? _cameraController;
  FaceChallengeModel? _challenge;
  String? _cameraError;
  bool _capturing = false;
  bool _needAdminPassword = false;

  @override
  void initState() {
    super.initState();
    if (widget.initialUserHint != null) {
      _userHintCtrl.text = widget.initialUserHint!;
    }
    _initCameraAndHint();
  }

  Future<void> _initCameraAndHint() async {
    final repo = context.read<FaceAuthRepository>();
    if (_userHintCtrl.text.isEmpty) {
      final saved = await repo.getSavedUserHint();
      if (saved != null && mounted) {
        _userHintCtrl.text = saved;
      }
    }
    try {
      final ctrl = await _captureService.initializeFrontCamera();
      if (mounted) {
        setState(() => _cameraController = ctrl);
      }
    } catch (e) {
      if (mounted) {
        setState(() => _cameraError = e.toString());
      }
    }
  }

  @override
  void dispose() {
    _captureService.dispose();
    _userHintCtrl.dispose();
    _adminPasswordCtrl.dispose();
    super.dispose();
  }

  String _actionLabel(String action) {
    final my = widget.lang == 'my';
    return switch (action) {
      'blink' => my ? 'မျက်တောင်ခတ်ပြီး ရှေ့တည့်တည့်ကြည့်ပါ' : 'Look straight & blink',
      'turn_left' => my ? 'ခေါင်းကို ဘယ်ဘက်သို့ အနည်းငယ်လှည့်ပါ' : 'Turn head slightly left',
      'turn_right' => my ? 'ခေါင်းကို ညာဘက်သို့ အနည်းငယ်လှည့်ပါ' : 'Turn head slightly right',
      _ => my ? 'မျက်နှာကို ဘောင်အတွင်း ထားပါ' : 'Center your face inside the oval',
    };
  }

  void _startChallenge() {
    if (_userHintCtrl.text.trim().isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            widget.lang == 'my'
                ? 'Email သို့မဟုတ် User ID ထည့်သွင်းပါ'
                : 'Enter your email first',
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
          FaceChallengeRequested(
            purpose: 'VERIFY',
            userHint: _userHintCtrl.text.trim(),
          ),
        );
  }

  Future<void> _captureStep() async {
    if (_capturing || _challenge == null) return;
    setState(() => _capturing = true);
    try {
      final captured = await _captureService.captureFrame();
      if (!mounted) return;
      if (captured.faceCount != 1) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              captured.faceCount == 0
                  ? (widget.lang == 'my' ? 'မျက်နှာမတွေ့ရှိပါ' : 'No face detected')
                  : (widget.lang == 'my'
                      ? 'တစ်ဦးတည်းသာ ရိုက်ကူးပါ'
                      : 'Multiple faces detected'),
            ),
          ),
        );
        return;
      }
      setState(() => _frames.add(captured.bytes));
      if (_frames.length >= 2) {
        context.read<FaceAuthBloc>().add(
              FaceVerifySubmitted(
                userHint: _userHintCtrl.text.trim(),
                challengeId: _challenge!.challengeId,
                frames: List<Uint8List>.from(_frames),
                password: _needAdminPassword ? _adminPasswordCtrl.text : null,
              ),
            );
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text(e.toString())),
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
        title: Text(my ? 'မျက်နှာဖြင့် Login ဝင်ရန်' : 'Face Login'),
      ),
      body: BlocConsumer<FaceAuthBloc, FaceAuthState>(
        listener: (context, state) {
          if (state is FaceChallengeReady) {
            setState(() => _challenge = state.challenge);
          } else if (state is FaceVerifySuccess) {
            context.read<AuthBloc>().add(AuthFaceAuthenticated(state.user));
            Navigator.of(context).pop();
          } else if (state is FaceAdminPasswordRequired) {
            setState(() {
              _needAdminPassword = true;
              _frames.clear();
              _challenge = null;
            });
          } else if (state is FaceAuthFailure) {
            setState(() {
              _frames.clear();
              _challenge = null;
            });
          }
        },
        builder: (context, state) {
          final isBusy = state is FaceAuthBusy;
          final errorMsg = state is FaceAuthFailure
              ? state.message
              : state is FaceAdminPasswordRequired
                  ? state.message
                  : null;
          final currentAction = _challenge != null && _challenge!.actions.isNotEmpty
              ? _challenge!.actions[_frames.length.clamp(0, _challenge!.actions.length - 1)]
              : 'neutral';

          return SingleChildScrollView(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                TextField(
                  controller: _userHintCtrl,
                  keyboardType: TextInputType.emailAddress,
                  decoration: InputDecoration(
                    labelText: my ? 'အကောင့် Email' : 'Account Email',
                    prefixIcon: const Icon(Icons.email_outlined),
                  ),
                ),
                if (_needAdminPassword) ...[
                  const SizedBox(height: 12),
                  TextField(
                    controller: _adminPasswordCtrl,
                    obscureText: true,
                    decoration: InputDecoration(
                      labelText: my
                          ? 'ADMIN စကားဝှက် (Face + Password)'
                          : 'ADMIN Password (Face + Password)',
                      prefixIcon: const Icon(Icons.lock_outline),
                    ),
                  ),
                ],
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
                                            ? 'စတင်ရန် "Start Face Check" နှိပ်ပါ'
                                            : 'Tap "Start Face Check" to begin')
                                        : _actionLabel(currentAction),
                                    capturedCount: _frames.length,
                                    targetCount: 2,
                                  ),
                                ],
                              ),
                  ),
                ),
                const SizedBox(height: 16),
                if (_challenge == null)
                  FilledButton.icon(
                    onPressed: isBusy ? null : _startChallenge,
                    icon: const Icon(Icons.face_retouching_natural),
                    label: Text(
                      my ? 'မျက်နှာစစ်ဆေးမှု စတင်မည်' : 'Start Face Check',
                    ),
                  )
                else
                  FilledButton.icon(
                    onPressed: (isBusy || _capturing) ? null : _captureStep,
                    icon: const Icon(Icons.camera_alt_outlined),
                    label: Text(
                      isBusy
                          ? (my ? 'စစ်ဆေးနေသည်...' : 'Verifying...')
                          : (my
                              ? 'ပုံရိုက်ယူမည် (${_frames.length + 1}/2)'
                              : 'Capture Frame (${_frames.length + 1}/2)'),
                    ),
                  ),
                const SizedBox(height: 8),
                TextButton(
                  onPressed: () => Navigator.of(context).pop(),
                  child: Text(
                    my ? 'Password ဖြင့် Login ဝင်မည်' : 'Use Password Instead',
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
