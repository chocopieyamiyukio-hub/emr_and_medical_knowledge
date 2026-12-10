import 'dart:typed_data';

import 'package:camera/camera.dart';
import 'package:flutter/foundation.dart'
    show TargetPlatform, defaultTargetPlatform, kIsWeb;
import 'package:google_mlkit_face_detection/google_mlkit_face_detection.dart';

/// Platform capability check: Face capture & ML Kit are supported on Android & iOS only.
bool isFaceAuthPlatformSupported() {
  if (kIsWeb) return false;
  return defaultTargetPlatform == TargetPlatform.android ||
      defaultTargetPlatform == TargetPlatform.iOS;
}

class CapturedFaceFrame {
  const CapturedFaceFrame({
    required this.bytes,
    required this.faceCount,
    this.headEulerAngleY,
    this.leftEyeOpenProbability,
    this.rightEyeOpenProbability,
  });

  final Uint8List bytes;
  final int faceCount;
  final double? headEulerAngleY;
  final double? leftEyeOpenProbability;
  final double? rightEyeOpenProbability;
}

/// Front-camera capture helper with on-device ML Kit single-face & pose pre-check.
class FaceCaptureService {
  FaceCaptureService()
      : _detector = FaceDetector(
          options: FaceDetectorOptions(
            enableClassification: true,
            enableLandmarks: true,
            performanceMode: FaceDetectorMode.fast,
          ),
        );

  final FaceDetector _detector;
  CameraController? _controller;

  CameraController? get controller => _controller;

  Future<CameraController> initializeFrontCamera() async {
    final cameras = await availableCameras();
    if (cameras.isEmpty) {
      throw StateError('No camera available on this device.');
    }
    final front = cameras.firstWhere(
      (c) => c.lensDirection == CameraLensDirection.front,
      orElse: () => cameras.first,
    );
    final ctrl = CameraController(
      front,
      ResolutionPreset.medium,
      enableAudio: false,
      imageFormatGroup: ImageFormatGroup.jpeg,
    );
    await ctrl.initialize();
    _controller = ctrl;
    return ctrl;
  }

  /// Capture a JPEG frame and run local ML Kit face detection for immediate UX guidance.
  Future<CapturedFaceFrame> captureFrame() async {
    final ctrl = _controller;
    if (ctrl == null || !ctrl.value.isInitialized) {
      throw StateError('Camera is not initialized.');
    }
    final xFile = await ctrl.takePicture();
    final bytes = await xFile.readAsBytes();
    final inputImage = InputImage.fromFilePath(xFile.path);
    final faces = await _detector.processImage(inputImage);
    final primary = faces.isNotEmpty ? faces.first : null;
    return CapturedFaceFrame(
      bytes: bytes,
      faceCount: faces.length,
      headEulerAngleY: primary?.headEulerAngleY,
      leftEyeOpenProbability: primary?.leftEyeOpenProbability,
      rightEyeOpenProbability: primary?.rightEyeOpenProbability,
    );
  }

  Future<void> dispose() async {
    await _controller?.dispose();
    _controller = null;
    await _detector.close();
  }
}
