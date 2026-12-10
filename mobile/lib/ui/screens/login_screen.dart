import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../constants/app_colors.dart';
import '../../constants/app_strings.dart';
import '../../logic/auth/auth_bloc.dart';
import '../../logic/auth/auth_event.dart';
import '../../logic/auth/auth_state.dart';
import '../../logic/face_auth/face_auth_bloc.dart';
import '../../logic/face_auth/face_auth_event.dart';
import '../../services/face_capture_service.dart';
import 'face_login_screen.dart';

/// Login နှင့် Patient Self-Registration Screen (72h Offline Session Lock Notice ပါ) (FR-AUTH)။
class LoginScreen extends StatefulWidget {
  const LoginScreen({
    super.key,
    required this.lang,
    required this.onToggleLanguage,
  });

  final String lang;
  final VoidCallback onToggleLanguage;

  @override
  State<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends State<LoginScreen> {
  final _formKey = GlobalKey<FormState>();
  final _emailCtrl = TextEditingController();
  final _passwordCtrl = TextEditingController();
  final _nameCtrl = TextEditingController();
  final _phoneCtrl = TextEditingController();
  bool _isRegisterMode = false;

  @override
  void dispose() {
    _emailCtrl.dispose();
    _passwordCtrl.dispose();
    _nameCtrl.dispose();
    _phoneCtrl.dispose();
    super.dispose();
  }

  void _submit() {
    if (!_formKey.currentState!.validate()) return;
    final bloc = context.read<AuthBloc>();
    if (_isRegisterMode) {
      bloc.add(
        AuthRegisterRequested(
          email: _emailCtrl.text,
          password: _passwordCtrl.text,
          fullName: _nameCtrl.text,
          phone: _phoneCtrl.text,
        ),
      );
    } else {
      bloc.add(
        AuthLoginRequested(
          email: _emailCtrl.text,
          password: _passwordCtrl.text,
        ),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    final lang = widget.lang;
    return Scaffold(
      appBar: AppBar(
        title: const Text('Smart Clinic EMR'),
        actions: [
          TextButton.icon(
            onPressed: widget.onToggleLanguage,
            icon: const Icon(Icons.translate, color: Colors.white),
            label: Text(
              lang == 'my' ? 'EN' : 'မြန်မာ',
              style: const TextStyle(color: Colors.white, fontWeight: FontWeight.bold),
            ),
          ),
        ],
      ),
      body: BlocBuilder<AuthBloc, AuthState>(
        builder: (context, state) {
          final isLoading = state is AuthLoading;
          final errorMsg = state is AuthUnauthenticated ? state.errorMessage : null;
          final expiredLock =
              state is AuthUnauthenticated && state.offlineSessionExpired;

          return Center(
            child: SingleChildScrollView(
              padding: const EdgeInsets.all(20),
              child: ConstrainedBox(
                constraints: const BoxConstraints(maxWidth: 460),
                child: Card(
                  child: Padding(
                    padding: const EdgeInsets.all(20),
                    child: Form(
                      key: _formKey,
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [
                          const Icon(
                            Icons.local_hospital_rounded,
                            size: 48,
                            color: AppColors.clinicalPrimary,
                          ),
                          const SizedBox(height: 8),
                          Text(
                            AppStrings.t(lang, 'app_title'),
                            textAlign: TextAlign.center,
                            style: const TextStyle(
                              fontSize: 12,
                              color: AppColors.neutralSlate,
                            ),
                          ),
                          const SizedBox(height: 8),
                          Text(
                            _isRegisterMode
                                ? AppStrings.t(lang, 'register_patient')
                                : AppStrings.t(lang, 'login'),
                            textAlign: TextAlign.center,
                            style: Theme.of(context).textTheme.titleLarge,
                          ),
                          const SizedBox(height: 16),
                          if (expiredLock)
                            Container(
                              padding: const EdgeInsets.all(10),
                              margin: const EdgeInsets.only(bottom: 12),
                              decoration: BoxDecoration(
                                color: AppColors.offlineBg,
                                borderRadius: BorderRadius.circular(8),
                                border: Border.all(color: AppColors.offlineAmber),
                              ),
                              child: Row(
                                children: [
                                  const Icon(Icons.lock_clock, color: AppColors.offlineAmber),
                                  const SizedBox(width: 8),
                                  Expanded(
                                    child: Text(
                                      AppStrings.t(lang, 'offline_session_locked'),
                                      style: const TextStyle(color: AppColors.offlineAmber),
                                    ),
                                  ),
                                ],
                              ),
                            ),
                          if (errorMsg != null)
                            Container(
                              padding: const EdgeInsets.all(10),
                              margin: const EdgeInsets.only(bottom: 12),
                              decoration: BoxDecoration(
                                color: AppColors.dangerBg,
                                borderRadius: BorderRadius.circular(8),
                                border: Border.all(color: AppColors.dangerRed),
                              ),
                              child: Row(
                                children: [
                                  const Icon(Icons.error_outline, color: AppColors.dangerRed),
                                  const SizedBox(width: 8),
                                  Expanded(
                                    child: Text(
                                      errorMsg,
                                      style: const TextStyle(color: AppColors.dangerRed),
                                    ),
                                  ),
                                ],
                              ),
                            ),
                          if (_isRegisterMode) ...[
                            TextFormField(
                              controller: _nameCtrl,
                              decoration: InputDecoration(
                                labelText: AppStrings.t(lang, 'full_name'),
                                prefixIcon: const Icon(Icons.person_outline),
                              ),
                              validator: (v) => (v == null || v.trim().length < 2)
                                  ? 'အမည် ထည့်သွင်းပါ'
                                  : null,
                            ),
                            const SizedBox(height: 12),
                            TextFormField(
                              controller: _phoneCtrl,
                              decoration: InputDecoration(
                                labelText: AppStrings.t(lang, 'phone'),
                                prefixIcon: const Icon(Icons.phone_outlined),
                              ),
                            ),
                            const SizedBox(height: 12),
                          ],
                          TextFormField(
                            controller: _emailCtrl,
                            keyboardType: TextInputType.emailAddress,
                            decoration: InputDecoration(
                              labelText: AppStrings.t(lang, 'email'),
                              prefixIcon: const Icon(Icons.email_outlined),
                            ),
                            validator: (v) => (v == null || !v.contains('@'))
                                ? 'မှန်ကန်သော Email ထည့်သွင်းပါ'
                                : null,
                          ),
                          const SizedBox(height: 12),
                          TextFormField(
                            controller: _passwordCtrl,
                            obscureText: true,
                            decoration: InputDecoration(
                              labelText: AppStrings.t(lang, 'password'),
                              prefixIcon: const Icon(Icons.lock_outline),
                            ),
                            validator: (v) => (v == null || v.length < 8)
                                ? 'စကားဝှက် အနည်းဆုံး ၈ လုံး ရှိရမည်'
                                : null,
                          ),
                          const SizedBox(height: 20),
                          FilledButton(
                            onPressed: isLoading ? null : _submit,
                            child: isLoading
                                ? const SizedBox(
                                    height: 20,
                                    width: 20,
                                    child: CircularProgressIndicator(strokeWidth: 2),
                                  )
                                : Text(
                                    _isRegisterMode
                                        ? AppStrings.t(lang, 'register_patient')
                                        : AppStrings.t(lang, 'login'),
                                  ),
                          ),
                          const SizedBox(height: 8),
                          if (!_isRegisterMode && isFaceAuthPlatformSupported()) ...[
                            OutlinedButton.icon(
                              onPressed: isLoading
                                  ? null
                                  : () {
                                      context
                                          .read<FaceAuthBloc>()
                                          .add(const FaceAuthReset());
                                      Navigator.of(context).push(
                                        MaterialPageRoute<void>(
                                          builder: (_) => FaceLoginScreen(
                                            lang: lang,
                                            initialUserHint: _emailCtrl.text.trim().isEmpty
                                                ? null
                                                : _emailCtrl.text.trim(),
                                          ),
                                        ),
                                      );
                                    },
                              icon: const Icon(Icons.face_retouching_natural),
                              label: Text(
                                lang == 'my'
                                    ? 'မျက်နှာဖြင့် Login ဝင်မည်'
                                    : 'Login with Face',
                              ),
                            ),
                            const SizedBox(height: 8),
                          ],
                          TextButton(
                            onPressed: isLoading
                                ? null
                                : () => setState(() => _isRegisterMode = !_isRegisterMode),
                            child: Text(
                              _isRegisterMode
                                  ? 'အကောင့်ရှိပြီးသားလား? ${AppStrings.t(lang, 'login')}'
                                  : 'လူနာအကောင့်သစ် ဖွင့်မည်လား? ${AppStrings.t(lang, 'register_patient')}',
                            ),
                          ),
                        ],
                      ),
                    ),
                  ),
                ),
              ),
            ),
          );
        },
      ),
    );
  }
}
