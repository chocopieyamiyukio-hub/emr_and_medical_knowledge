import 'package:equatable/equatable.dart';

/// အသုံးပြုသူ၊ Base Roles (RBAC) နှင့် Content Governance Permissions (PBAC) Model။
class UserModel extends Equatable {
  const UserModel({
    required this.id,
    required this.email,
    required this.fullName,
    this.phone,
    required this.isActive,
    required this.roles,
    required this.permissions,
    this.createdAt,
  });

  final String id;
  final String email;
  final String fullName;
  final String? phone;
  final bool isActive;
  final List<String> roles;
  final List<String> permissions;
  final DateTime? createdAt;

  String get primaryRole => roles.isNotEmpty ? roles.first : 'PATIENT';

  bool hasRole(String role) => roles.contains(role);
  bool hasPermission(String perm) => permissions.contains(perm);

  bool get isStaff =>
      hasRole('ADMIN') ||
      hasRole('DOCTOR') ||
      hasRole('NURSE') ||
      hasRole('RECEPTIONIST');

  factory UserModel.fromJson(Map<String, dynamic> json) {
    return UserModel(
      id: json['id'] as String,
      email: json['email'] as String,
      fullName: json['full_name'] as String,
      phone: json['phone'] as String?,
      isActive: (json['is_active'] as bool?) ?? true,
      roles: List<String>.from((json['roles'] as List?) ?? const []),
      permissions: List<String>.from((json['permissions'] as List?) ?? const []),
      createdAt: json['created_at'] != null
          ? DateTime.tryParse(json['created_at'] as String)
          : null,
    );
  }

  Map<String, dynamic> toJson() => {
        'id': id,
        'email': email,
        'full_name': fullName,
        'phone': phone,
        'is_active': isActive,
        'roles': roles,
        'permissions': permissions,
        'created_at': createdAt?.toIso8601String(),
      };

  @override
  List<Object?> get props => [id, email, fullName, phone, isActive, roles, permissions];
}
