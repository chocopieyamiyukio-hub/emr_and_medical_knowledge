# PostgreSQL Backup နှင့် Verified Restore လုပ်ထုံးလုပ်နည်း (`FR-ADMIN-008`, `NFR-REL-005`, `NFR-SEC-012`, `TC-019`)

## ၁။ Encrypted PostgreSQL Backup (`pg_dump`)
Production နှင့် Clinic LAN Server များတွင် Clinical Database (`smart_clinic`) ကို နေ့စဉ် Encrypted Backup ပြုလုပ်ရမည်။

```bash
# 1. PostgreSQL Logical Backup (Custom compressed format)
docker exec smart_clinic_db pg_dump -U postgres -d smart_clinic -Fc -f /tmp/smart_clinic_backup.dump

# 2. Host သို့ ကူးယူပြီး AES-256 (OpenSSL / GPG) ဖြင့် Encrypt ပြုလုပ်ခြင်း (NFR-SEC-012)
docker cp smart_clinic_db:/tmp/smart_clinic_backup.dump ./smart_clinic_backup.dump
openssl enc -aes-256-cbc -salt -pbkdf2 -in ./smart_clinic_backup.dump -out ./smart_clinic_backup.dump.enc
shred -u ./smart_clinic_backup.dump
```

## ၂။ Verified Restore Procedure (`TC-019`)
Backup ဖိုင်များ အမှန်တကယ် ပြန်လည်ထည့်သွင်းနိုင်ခြင်း ရှိ/မရှိ Clean Environment တွင် ပုံမှန်စမ်းသပ်အတည်ပြုရမည်။

```bash
# 1. Decrypt Backup
openssl enc -d -aes-256-cbc -pbkdf2 -in ./smart_clinic_backup.dump.enc -out ./restore_test.dump

# 2. Clean Test Database တည်ဆောက်၍ pgvector & pg_trgm extensions ဖွင့်ခြင်း
docker exec smart_clinic_db psql -U postgres -c "DROP DATABASE IF EXISTS smart_clinic_restore_verify;"
docker exec smart_clinic_db psql -U postgres -c "CREATE DATABASE smart_clinic_restore_verify;"
docker exec smart_clinic_db psql -U postgres -d smart_clinic_restore_verify -c "CREATE EXTENSION IF NOT EXISTS vector; CREATE EXTENSION IF NOT EXISTS pg_trgm;"

# 3. pg_restore ဖြင့် ပြန်လည်ထည့်သွင်းခြင်း
docker cp ./restore_test.dump smart_clinic_db:/tmp/restore_test.dump
docker exec smart_clinic_db pg_restore -U postgres -d smart_clinic_restore_verify --no-owner /tmp/restore_test.dump

# 4. Row Counts & Constraints စစ်ဆေးခြင်း
docker exec smart_clinic_db psql -U postgres -d smart_clinic_restore_verify -c "SELECT count(*) FROM patients; SELECT count(*) FROM clinical_encounters; SELECT count(*) FROM audit_logs;"
```
