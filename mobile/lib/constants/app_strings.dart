/// အင်္ဂလိပ်-မြန်မာ နှစ်ဘာသာ (Bilingual EN/MY Unicode) စာသားများနှင့် ဆေးဘက်ဆိုင်ရာ ယူနစ်များ။
class AppStrings {
  AppStrings._();

  // Standardized Clinical Units (NFR-USE-005)
  static const String unitBp = 'mmHg';
  static const String unitHr = 'bpm';
  static const String unitTemp = '°C';
  static const String unitRr = 'breaths/min';
  static const String unitSpo2 = '%';
  static const String unitWeight = 'kg';
  static const String unitHeight = 'cm';
  static const String unitBmi = 'kg/m²';

  static String t(String lang, String key) {
    final isMy = lang == 'my';
    return (isMy ? _my[key] : _en[key]) ?? _en[key] ?? key;
  }

  static const Map<String, String> _my = {
    'app_title': 'Smart Clinic EMR နှင့် ကျန်းမာရေးဗဟုသုတစင်တာ',
    'login': 'အကောင့်ဝင်ရန်',
    'register_patient': 'လူနာအသစ် မှတ်ပုံတင်ရန်',
    'logout': 'ထွက်ရန်',
    'logout_confirm': 'ထွက်မည်ဆိုပါက Local Clinical Cache ကို ရှင်းလင်းပါမည်။ သေချာပါသလား?',
    'email': 'အီးမေးလ် (Email)',
    'password': 'စကားဝှက် (Password)',
    'full_name': 'အမည်အပြည့်အစုံ',
    'phone': 'ဖုန်းနံပါတ်',
    'online': 'အွန်လိုင်း ချိတ်ဆက်ထားသည်',
    'offline': 'အင်တာနက်မဲ့ (Offline Mode)',
    'pending_sync': 'Sync စောင့်ဆိုင်းနေသည်',
    'synced': 'Sync ပြီးစီးသည်',
    'online_synced_compact': 'အွန်လိုင်း · Sync ပြီး',
    'sync_failed': 'Sync မအောင်မြင်ပါ',
    'sync_conflict': 'ဒေတာကွဲလွဲမှု (Conflict) ရှိသည်',
    'sync_now': 'ယခု Sync လုပ်ရန်',
    'offline_session_locked': 'Offline 72 နာရီ ကျော်လွန်သွားပါသဖြင့် အွန်လိုင်းဖြင့် ပြန်လည် Login ဝင်ပါ။',
    'patients': 'လူနာများ',
    'appointments': 'ရက်ချိန်းနှင့် တန်းစီစနစ်',
    'encounters': 'ဆေးကုသမှုမှတ်တမ်း (EMR)',
    'prescriptions': 'ဆေးညွှန်းများ',
    'pharmacy': 'ဆေးဆိုင်နှင့် လက်ကျန်',
    'telehealth': 'အဝေးရောက်ကုသမှု (Tele-Health)',
    'knowledge_hub': 'ကျန်းမာရေးပညာပေးစာကြည့်တိုက်',
    'ai_assistant': 'AI ကျန်းမာရေးအကူအညီ',
    'admin_panel': 'စီမံခန့်ခွဲမှု (Admin)',
    'nav_admin': 'စီမံ',
    'nav_patients': 'လူနာ',
    'nav_my_records': 'မှတ်တမ်း',
    'nav_appointments': 'ရက်ချိန်း',
    'nav_pharmacy': 'ဆေးဆိုင်',
    'nav_knowledge': 'ဗဟုသုတ',
    'nav_ai': 'AI အကူ',
    'nav_more': 'အခြား',
    'allergy_banner_title': 'ဓာတ်မတည့်မှု သတိပေးချက် (Allergy Alert)',
    'allergy_disclaimer': 'Allergy သတိပေးချက်များသည် အထောက်အကူပြုသတိပေးချက်သာဖြစ်ပြီး ဆရာဝန်၏ ဆုံးဖြတ်မှုကို အစားမထိုးပါ။',
    'derived_bmi_label': 'Derived/Calculated BMI',
    'telehealth_connectivity_notice': 'Tele-Health ဗီဒီယိုဆွေးနွေးမှုအတွက် တည်ငြိမ်သော အင်တာနက်ချိတ်ဆက်မှု လိုအပ်ပါသည်။',
    'telehealth_emergency_notice': 'အရေးပေါ်အခြေအနေဖြစ်ပါက Tele-Health ကို မသုံးဘဲ နီးစပ်ရာ ဆေးရုံ/ဆေးခန်းသို့ ချက်ချင်းသွားရောက်ပါ (EMS: 192)။',
    'ai_offline_fallback': 'အင်တာနက်မရှိသဖြင့် AI Assistant ကို အသုံးမပြုနိုင်ပါ။ Offline Knowledge Hub တွင် ရှာဖွေဖတ်ရှုနိုင်ပါသည်။',
    'ai_disclaimer': 'ပညာပေးသက်သက်သာဖြစ်ပြီး ရောဂါအမည်တပ်ခြင်း သို့မဟုတ် ဆေးပညာအကြံဉာဏ်အစားထိုးခြင်း မဟုတ်ပါ။',
    'knowledge_offline_badge': 'Offline သိမ်းဆည်းပြီး',
    'search_hint': 'ရောဂါ၊ လက္ခဏာ သို့မဟုတ် ဆောင်းပါး ရှာဖွေရန်...',
    'keep_local': 'Local ဒေတာကို ထိန်းသိမ်းမည်',
    'accept_server': 'Server ဒေတာကို လက်ခံမည်',
    'cancel': 'ပယ်ဖျက်မည်',
    'confirm': 'အတည်ပြုမည်',
    'save': 'သိမ်းဆည်းမည်',
    'save_offline_draft': 'Offline Draft အဖြစ် သိမ်းဆည်းမည်',
    'duplicate_warning': 'တူညီနိုင်သော လူနာမှတ်တမ်း တွေ့ရှိပါသည် — Auto-merge မပြုလုပ်ပါ။',
  };

  static const Map<String, String> _en = {
    'app_title': 'Smart Clinic EMR & Medical Knowledge Hub',
    'login': 'Sign In',
    'register_patient': 'Patient Registration',
    'logout': 'Sign Out',
    'logout_confirm': 'Signing out will clear local clinical cache. Continue?',
    'email': 'Email',
    'password': 'Password',
    'full_name': 'Full Name',
    'phone': 'Phone Number',
    'online': 'Online Connected',
    'offline': 'Offline Mode',
    'pending_sync': 'Pending Sync',
    'synced': 'Synced',
    'online_synced_compact': 'Online · Synced',
    'sync_failed': 'Sync Failed',
    'sync_conflict': 'Sync Conflict',
    'sync_now': 'Sync Now',
    'offline_session_locked': 'Offline session exceeded 72 hours. Please reconnect and sign in again.',
    'patients': 'Patients',
    'appointments': 'Appointments & Queue',
    'encounters': 'Clinical Encounters (EMR)',
    'prescriptions': 'Prescriptions',
    'pharmacy': 'Pharmacy & Inventory',
    'telehealth': 'Tele-Health',
    'knowledge_hub': 'Medical Knowledge Hub',
    'ai_assistant': 'AI Health Assistant',
    'admin_panel': 'Administration',
    'nav_admin': 'Admin',
    'nav_patients': 'Patients',
    'nav_my_records': 'Records',
    'nav_appointments': 'Appts',
    'nav_pharmacy': 'Pharmacy',
    'nav_knowledge': 'Library',
    'nav_ai': 'AI Help',
    'nav_more': 'More',
    'allergy_banner_title': 'Allergy Alert',
    'allergy_disclaimer': 'Allergy alerts are decision-support warnings only and do not guarantee prescription safety.',
    'derived_bmi_label': 'Derived/Calculated BMI',
    'telehealth_connectivity_notice': 'Stable internet connectivity is required for Tele-Health video consultations.',
    'telehealth_emergency_notice': 'For emergencies, do not use Tele-Health. Go immediately to the nearest hospital/ER (EMS: 192).',
    'ai_offline_fallback': 'AI Assistant is unavailable offline. Use Offline Knowledge Hub search instead.',
    'ai_disclaimer': 'Educational only. Not a medical diagnosis or substitute for clinician advice.',
    'knowledge_offline_badge': 'Cached Offline',
    'search_hint': 'Search diseases, symptoms, or articles...',
    'keep_local': 'Keep Local (Re-submit)',
    'accept_server': 'Accept Server Version',
    'cancel': 'Cancel',
    'confirm': 'Confirm',
    'save': 'Save',
    'save_offline_draft': 'Save Offline Draft',
    'duplicate_warning': 'Potential duplicate patient detected — no silent auto-merge performed.',
  };

  /// Validates strict calendar `YYYY-MM-DD` dates without silent overflow (e.g. `2025-02-30`).
  static bool isValidIsoDate(String? input) {
    final trimmed = input?.trim() ?? '';
    if (!RegExp(r'^\d{4}-\d{2}-\d{2}$').hasMatch(trimmed)) return false;
    final parts = trimmed.split('-');
    final y = int.tryParse(parts[0]);
    final m = int.tryParse(parts[1]);
    final d = int.tryParse(parts[2]);
    if (y == null || m == null || d == null) return false;
    final dt = DateTime.tryParse(trimmed);
    return dt != null && dt.year == y && dt.month == m && dt.day == d;
  }

  /// Safe short prefix helper for UUIDs or entity identifiers.
  static String shortId(String id, [int length = 8]) {
    if (id.length <= length) return id;
    return id.substring(0, length);
  }
}
