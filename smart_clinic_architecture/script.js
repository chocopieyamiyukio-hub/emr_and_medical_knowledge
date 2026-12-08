/* ==========================================================================
   Smart Clinic EMR & Medical Knowledge Hub — Animation & Interaction Engine
   ========================================================================== */

const DIAGRAMS = [{"category": "Role Flowcharts", "title": "1. Admin Role Flowchart", "type": "flowchart", "width": 1233.0, "height": 1084.0, "containers": [], "frames": [], "texts": [], "nodes": [{"id": "rzuwJEVCwQUNvlSZUBh6-2", "kind": "rounded", "label": "Admin Login\nArgon2id + JWT", "x": 45.0, "y": 482.0, "w": 171.0, "h": 67.0, "fill": "#1e3a8a", "stroke": "#1e40af", "dashed": false}, {"id": "rzuwJEVCwQUNvlSZUBh6-3", "kind": "rounded", "label": "Admin Dashboard", "x": 256.0, "y": 493.0, "w": 152.0, "h": 45.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "rzuwJEVCwQUNvlSZUBh6-4", "kind": "rounded", "label": "Users & Roles", "x": 488.0, "y": 123.0, "w": 152.0, "h": 45.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "rzuwJEVCwQUNvlSZUBh6-5", "kind": "rounded", "label": "Manage Accounts &\nPBAC Permissions", "x": 680.0, "y": 92.0, "w": 152.0, "h": 108.0, "fill": "#dcfce7", "stroke": "#16a34a", "dashed": false}, {"id": "rzuwJEVCwQUNvlSZUBh6-6", "kind": "rounded", "label": "Clinic Settings", "x": 488.0, "y": 271.0, "w": 152.0, "h": 45.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "rzuwJEVCwQUNvlSZUBh6-7", "kind": "rounded", "label": "Defaults, 72h TTL &\npg_dump Backups", "x": 680.0, "y": 240.0, "w": 152.0, "h": 108.0, "fill": "#dcfce7", "stroke": "#16a34a", "dashed": false}, {"id": "rzuwJEVCwQUNvlSZUBh6-8", "kind": "rounded", "label": "Patient Admin", "x": 488.0, "y": 419.0, "w": 152.0, "h": 45.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "rzuwJEVCwQUNvlSZUBh6-9", "kind": "rounded", "label": "Review Duplicates\n(Phone/Name + DOB)", "x": 708.0, "y": 388.0, "w": 152.0, "h": 108.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "rzuwJEVCwQUNvlSZUBh6-10", "kind": "rounded", "label": "Audited Manual Merge\n& Link Portal User", "x": 928.0, "y": 388.0, "w": 152.0, "h": 108.0, "fill": "#dcfce7", "stroke": "#16a34a", "dashed": false}, {"id": "rzuwJEVCwQUNvlSZUBh6-11", "kind": "rounded", "label": "Pharmacy Catalog", "x": 488.0, "y": 556.0, "w": 152.0, "h": 67.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "rzuwJEVCwQUNvlSZUBh6-12", "kind": "rounded", "label": "Pricing, Batches/Expiry\n& Low-Stock Rules", "x": 708.0, "y": 535.0, "w": 152.0, "h": 108.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "rzuwJEVCwQUNvlSZUBh6-13", "kind": "rounded", "label": "RESTOCK & Audited\nADJUST Ledger", "x": 928.0, "y": 546.0, "w": 152.0, "h": 87.0, "fill": "#dcfce7", "stroke": "#16a34a", "dashed": false}, {"id": "rzuwJEVCwQUNvlSZUBh6-14", "kind": "rounded", "label": "Knowledge Gov.", "x": 488.0, "y": 764.0, "w": 152.0, "h": 45.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "rzuwJEVCwQUNvlSZUBh6-15", "kind": "diamond", "label": "Has\nCONTENT_PUBLISH?", "x": 680.0, "y": 683.0, "w": 232.0, "h": 200.0, "fill": "#fef3c7", "stroke": "#d97706", "dashed": false}, {"id": "rzuwJEVCwQUNvlSZUBh6-16", "kind": "rounded", "label": "Publish / Withdraw\n(<60s RAG Purge)", "x": 993.0, "y": 691.0, "w": 195.0, "h": 87.0, "fill": "#dcfce7", "stroke": "#16a34a", "dashed": false}, {"id": "rzuwJEVCwQUNvlSZUBh6-17", "kind": "rounded", "label": "Blocked (403)", "x": 993.0, "y": 817.0, "w": 175.0, "h": 45.0, "fill": "#fee2e2", "stroke": "#dc2626", "dashed": false}, {"id": "rzuwJEVCwQUNvlSZUBh6-18", "kind": "rounded", "label": "Reports & Audit", "x": 488.0, "y": 962.0, "w": 152.0, "h": 45.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "rzuwJEVCwQUNvlSZUBh6-19", "kind": "rounded", "label": "Read-Only audit_logs &\nNo-PII Ops Reports", "x": 680.0, "y": 931.0, "w": 152.0, "h": 108.0, "fill": "#dcfce7", "stroke": "#16a34a", "dashed": false}], "edges": [{"id": "rzuwJEVCwQUNvlSZUBh6-20", "source": "rzuwJEVCwQUNvlSZUBh6-2", "target": "rzuwJEVCwQUNvlSZUBh6-3", "label": "", "dashed": false, "stroke": "#475569", "points": []}, {"id": "rzuwJEVCwQUNvlSZUBh6-21", "source": "rzuwJEVCwQUNvlSZUBh6-3", "target": "rzuwJEVCwQUNvlSZUBh6-4", "label": "", "dashed": false, "stroke": "#475569", "points": [[428.0, 506.0], [428.0, 146.0]]}, {"id": "rzuwJEVCwQUNvlSZUBh6-22", "source": "rzuwJEVCwQUNvlSZUBh6-4", "target": "rzuwJEVCwQUNvlSZUBh6-5", "label": "", "dashed": false, "stroke": "#475569", "points": []}, {"id": "rzuwJEVCwQUNvlSZUBh6-23", "source": "rzuwJEVCwQUNvlSZUBh6-3", "target": "rzuwJEVCwQUNvlSZUBh6-6", "label": "", "dashed": false, "stroke": "#475569", "points": [[448.0, 510.0], [448.0, 294.0]]}, {"id": "rzuwJEVCwQUNvlSZUBh6-24", "source": "rzuwJEVCwQUNvlSZUBh6-6", "target": "rzuwJEVCwQUNvlSZUBh6-7", "label": "", "dashed": false, "stroke": "#475569", "points": []}, {"id": "rzuwJEVCwQUNvlSZUBh6-25", "source": "rzuwJEVCwQUNvlSZUBh6-3", "target": "rzuwJEVCwQUNvlSZUBh6-8", "label": "", "dashed": false, "stroke": "#475569", "points": [[468.0, 513.0], [468.0, 441.0]]}, {"id": "rzuwJEVCwQUNvlSZUBh6-26", "source": "rzuwJEVCwQUNvlSZUBh6-8", "target": "rzuwJEVCwQUNvlSZUBh6-9", "label": "", "dashed": false, "stroke": "#475569", "points": []}, {"id": "rzuwJEVCwQUNvlSZUBh6-27", "source": "rzuwJEVCwQUNvlSZUBh6-9", "target": "rzuwJEVCwQUNvlSZUBh6-10", "label": "", "dashed": false, "stroke": "#475569", "points": []}, {"id": "rzuwJEVCwQUNvlSZUBh6-28", "source": "rzuwJEVCwQUNvlSZUBh6-3", "target": "rzuwJEVCwQUNvlSZUBh6-11", "label": "", "dashed": false, "stroke": "#475569", "points": [[468.0, 517.0], [468.0, 589.0]]}, {"id": "rzuwJEVCwQUNvlSZUBh6-29", "source": "rzuwJEVCwQUNvlSZUBh6-11", "target": "rzuwJEVCwQUNvlSZUBh6-12", "label": "", "dashed": false, "stroke": "#475569", "points": []}, {"id": "rzuwJEVCwQUNvlSZUBh6-30", "source": "rzuwJEVCwQUNvlSZUBh6-12", "target": "rzuwJEVCwQUNvlSZUBh6-13", "label": "", "dashed": false, "stroke": "#475569", "points": []}, {"id": "rzuwJEVCwQUNvlSZUBh6-31", "source": "rzuwJEVCwQUNvlSZUBh6-3", "target": "rzuwJEVCwQUNvlSZUBh6-14", "label": "", "dashed": false, "stroke": "#475569", "points": [[448.0, 521.0], [448.0, 787.0]]}, {"id": "rzuwJEVCwQUNvlSZUBh6-32", "source": "rzuwJEVCwQUNvlSZUBh6-14", "target": "rzuwJEVCwQUNvlSZUBh6-15", "label": "", "dashed": false, "stroke": "#475569", "points": []}, {"id": "rzuwJEVCwQUNvlSZUBh6-33", "source": "rzuwJEVCwQUNvlSZUBh6-15", "target": "rzuwJEVCwQUNvlSZUBh6-16", "label": "Yes", "dashed": false, "stroke": "#475569", "points": [[908.0, 756.0], [908.0, 734.0]]}, {"id": "rzuwJEVCwQUNvlSZUBh6-34", "source": "rzuwJEVCwQUNvlSZUBh6-15", "target": "rzuwJEVCwQUNvlSZUBh6-17", "label": "No", "dashed": false, "stroke": "#475569", "points": [[908.0, 818.0], [908.0, 840.0]]}, {"id": "rzuwJEVCwQUNvlSZUBh6-35", "source": "rzuwJEVCwQUNvlSZUBh6-3", "target": "rzuwJEVCwQUNvlSZUBh6-18", "label": "", "dashed": false, "stroke": "#475569", "points": [[428.0, 524.0], [428.0, 985.0]]}, {"id": "rzuwJEVCwQUNvlSZUBh6-36", "source": "rzuwJEVCwQUNvlSZUBh6-18", "target": "rzuwJEVCwQUNvlSZUBh6-19", "label": "", "dashed": false, "stroke": "#475569", "points": []}], "number": "1.1", "navGroup": "Workflows", "cleanTitle": "Admin Role Flowchart", "shortDesc": "Shows how the Administrator logs in via Argon2id + JWT and manages users, clinic defaults, duplicate patient merges, pharmacy restocking, knowledge publishing, and audit logs."}, {"category": "Role Flowcharts", "title": "2. Doctor Role Flowchart", "type": "flowchart", "width": 2725.0, "height": 801.0, "containers": [], "frames": [], "texts": [], "nodes": [{"id": "doc-A", "kind": "rounded", "label": "Doctor Login\nOnline / <=72h Offline", "x": 45.0, "y": 327.0, "w": 175.0, "h": 76.0, "fill": "#1e3a8a", "stroke": "#1e40af", "dashed": false}, {"id": "doc-B", "kind": "rounded", "label": "Waiting Queue\n(CHECKED_IN -> IN_PROGRESS)", "x": 260.0, "y": 327.0, "w": 195.0, "h": 76.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "doc-Rev", "kind": "rounded", "label": "CONTENT_REVIEW\nApprove / Reject", "x": 260.0, "y": 527.0, "w": 195.0, "h": 68.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "doc-V", "kind": "diamond", "label": "Visit Type?", "x": 500.0, "y": 295.0, "w": 140.0, "h": 140.0, "fill": "#fef3c7", "stroke": "#d97706", "dashed": false}, {"id": "doc-T", "kind": "diamond", "label": "Online?", "x": 710.0, "y": 147.0, "w": 124.0, "h": 124.0, "fill": "#fef3c7", "stroke": "#d97706", "dashed": false}, {"id": "doc-TNo", "kind": "rounded", "label": "Unavailable Offline", "x": 910.0, "y": 122.0, "w": 165.0, "h": 52.0, "fill": "#fee2e2", "stroke": "#dc2626", "dashed": false}, {"id": "doc-TYes", "kind": "rounded", "label": "Join Meeting URL", "x": 910.0, "y": 212.0, "w": 165.0, "h": 52.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "doc-E", "kind": "rounded", "label": "Open EMR Encounter\n(History & Allergy Banner)", "x": 910.0, "y": 327.0, "w": 200.0, "h": 76.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "doc-C1", "kind": "rounded", "label": "Vitals (Derived BMI), SOAP,\nDiagnosis & Plan", "x": 1155.0, "y": 327.0, "w": 210.0, "h": 76.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "doc-C2", "kind": "diamond", "label": "Online?", "x": 1425.0, "y": 147.0, "w": 124.0, "h": 124.0, "fill": "#fef3c7", "stroke": "#d97706", "dashed": false}, {"id": "doc-C3", "kind": "rounded", "label": "SQLCipher + Outbox\n(PENDING_SYNC)", "x": 1630.0, "y": 122.0, "w": 185.0, "h": 68.0, "fill": "#e0f2fe", "stroke": "#0284c7", "dashed": false}, {"id": "doc-C4", "kind": "diamond", "label": "Conflict?", "x": 1880.0, "y": 95.0, "w": 124.0, "h": 124.0, "fill": "#fef3c7", "stroke": "#d97706", "dashed": false}, {"id": "doc-C5", "kind": "rounded", "label": "Resolve via Diff UI\n(Amendment / Accept)", "x": 2090.0, "y": 92.0, "w": 195.0, "h": 68.0, "fill": "#dcfce7", "stroke": "#16a34a", "dashed": false}, {"id": "doc-C6", "kind": "rounded", "label": "Synced to PostgreSQL", "x": 2090.0, "y": 212.0, "w": 195.0, "h": 56.0, "fill": "#dcfce7", "stroke": "#16a34a", "dashed": false}, {"id": "doc-R1", "kind": "rounded", "label": "Create Rx", "x": 1420.0, "y": 487.0, "w": 135.0, "h": 52.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "doc-R2", "kind": "diamond", "label": "Allergy\nWarning?", "x": 1610.0, "y": 451.0, "w": 124.0, "h": 124.0, "fill": "#fef3c7", "stroke": "#d97706", "dashed": false}, {"id": "doc-R3", "kind": "rounded", "label": "Review Alert", "x": 1800.0, "y": 402.0, "w": 140.0, "h": 52.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "doc-R4", "kind": "rounded", "label": "Authorize Rx", "x": 1800.0, "y": 487.0, "w": 140.0, "h": 52.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "doc-R5", "kind": "diamond", "label": "Online?", "x": 1995.0, "y": 451.0, "w": 124.0, "h": 124.0, "fill": "#fef3c7", "stroke": "#d97706", "dashed": false}, {"id": "doc-R6", "kind": "rounded", "label": "DRAFT / PENDING_SYNC\n(No Stock Deducted)", "x": 2205.0, "y": 387.0, "w": 210.0, "h": 68.0, "fill": "#e0f2fe", "stroke": "#0284c7", "dashed": false}, {"id": "doc-R6b", "kind": "rounded", "label": "Rx AUTHORIZED\n(Ready to Dispense)", "x": 2205.0, "y": 497.0, "w": 210.0, "h": 68.0, "fill": "#dcfce7", "stroke": "#16a34a", "dashed": false}, {"id": "doc-R7", "kind": "diamond", "label": "ACID Stock &\nBatch OK?", "x": 2233.0, "y": 622.0, "w": 154.0, "h": 134.0, "fill": "#fef3c7", "stroke": "#d97706", "dashed": false}, {"id": "doc-R8", "kind": "rounded", "label": "DISPENSED / Void Return", "x": 2480.0, "y": 612.0, "w": 200.0, "h": 56.0, "fill": "#dcfce7", "stroke": "#16a34a", "dashed": false}, {"id": "doc-R9", "kind": "rounded", "label": "Rollback (409)", "x": 2480.0, "y": 702.0, "w": 200.0, "h": 52.0, "fill": "#fee2e2", "stroke": "#dc2626", "dashed": false}], "edges": [{"id": "doc-e1", "source": "doc-A", "target": "doc-B", "label": "", "dashed": false, "stroke": "#475569", "points": []}, {"id": "doc-e2", "source": "doc-B", "target": "doc-Rev", "label": "Optional PBAC", "dashed": true, "stroke": "#475569", "points": []}, {"id": "doc-e3", "source": "doc-B", "target": "doc-V", "label": "", "dashed": false, "stroke": "#475569", "points": []}, {"id": "doc-e4", "source": "doc-V", "target": "doc-T", "label": "Tele-Health", "dashed": false, "stroke": "#475569", "points": [[570.0, 209.0]]}, {"id": "doc-e5", "source": "doc-T", "target": "doc-TNo", "label": "No", "dashed": false, "stroke": "#475569", "points": [[860.0, 190.0], [860.0, 148.0]]}, {"id": "doc-e6", "source": "doc-T", "target": "doc-TYes", "label": "Yes", "dashed": false, "stroke": "#475569", "points": [[860.0, 228.0], [860.0, 238.0]]}, {"id": "doc-e7", "source": "doc-TYes", "target": "doc-E", "label": "", "dashed": false, "stroke": "#475569", "points": []}, {"id": "doc-e8", "source": "doc-V", "target": "doc-E", "label": "Clinic", "dashed": false, "stroke": "#475569", "points": []}, {"id": "doc-e9", "source": "doc-E", "target": "doc-C1", "label": "", "dashed": false, "stroke": "#475569", "points": []}, {"id": "doc-e10", "source": "doc-C1", "target": "doc-C2", "label": "Save EMR", "dashed": false, "stroke": "#475569", "points": [[1260.0, 209.0]]}, {"id": "doc-e11", "source": "doc-C2", "target": "doc-C3", "label": "Offline", "dashed": false, "stroke": "#475569", "points": [[1580.0, 190.0], [1580.0, 156.0]]}, {"id": "doc-e12", "source": "doc-C3", "target": "doc-C4", "label": "", "dashed": false, "stroke": "#475569", "points": []}, {"id": "doc-e13", "source": "doc-C4", "target": "doc-C5", "label": "Yes", "dashed": false, "stroke": "#475569", "points": [[2040.0, 138.0], [2040.0, 126.0]]}, {"id": "doc-e14", "source": "doc-C4", "target": "doc-C6", "label": "No", "dashed": false, "stroke": "#475569", "points": [[2040.0, 176.0], [2040.0, 232.0]]}, {"id": "doc-e15", "source": "doc-C2", "target": "doc-C6", "label": "Online", "dashed": false, "stroke": "#475569", "points": [[1487.0, 295.0], [2010.0, 295.0], [2010.0, 248.0]]}, {"id": "doc-e16", "source": "doc-C1", "target": "doc-R1", "label": "Prescribe", "dashed": false, "stroke": "#475569", "points": [[1260.0, 513.0]]}, {"id": "doc-e17", "source": "doc-R1", "target": "doc-R2", "label": "", "dashed": false, "stroke": "#475569", "points": []}, {"id": "doc-e18", "source": "doc-R2", "target": "doc-R3", "label": "Yes", "dashed": false, "stroke": "#475569", "points": [[1672.0, 428.0]]}, {"id": "doc-e19", "source": "doc-R3", "target": "doc-R4", "label": "", "dashed": false, "stroke": "#475569", "points": []}, {"id": "doc-e20", "source": "doc-R2", "target": "doc-R4", "label": "No", "dashed": false, "stroke": "#475569", "points": []}, {"id": "doc-e21", "source": "doc-R4", "target": "doc-R5", "label": "", "dashed": false, "stroke": "#475569", "points": []}, {"id": "doc-e22", "source": "doc-R5", "target": "doc-R6", "label": "Offline", "dashed": false, "stroke": "#475569", "points": [[2155.0, 494.0], [2155.0, 421.0]]}, {"id": "doc-e23", "source": "doc-R5", "target": "doc-R6b", "label": "Online", "dashed": false, "stroke": "#475569", "points": [[2155.0, 531.0], [2155.0, 531.0]]}, {"id": "doc-e24", "source": "doc-R6b", "target": "doc-R7", "label": "Dispense (Policy/Nurse)", "dashed": false, "stroke": "#475569", "points": []}, {"id": "doc-e25", "source": "doc-R7", "target": "doc-R8", "label": "Yes", "dashed": false, "stroke": "#475569", "points": [[2430.0, 669.0], [2430.0, 640.0]]}, {"id": "doc-e26", "source": "doc-R7", "target": "doc-R9", "label": "No", "dashed": false, "stroke": "#475569", "points": [[2430.0, 709.0], [2430.0, 728.0]]}], "number": "1.2", "navGroup": "Workflows", "cleanTitle": "Doctor Role Flowchart", "shortDesc": "Traces the Doctor workflow from login and waiting queue to tele-health or in-person EMR encounters, vitals/SOAP charting, conflict resolution, and prescription authorization."}, {"category": "Role Flowcharts", "title": "3. Nurse Role Flowchart", "type": "flowchart", "width": 1383.0, "height": 918.0, "containers": [], "frames": [], "texts": [], "nodes": [{"id": "vNPrEs7sjcQ2lk-gKO7z-52", "kind": "rounded", "label": "Nurse Login\nOnline / <=72h Offline", "x": 45.0, "y": 441.0, "w": 171.0, "h": 87.0, "fill": "#1e3a8a", "stroke": "#1e40af", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-53", "kind": "rounded", "label": "Triage & Queue Dashboard", "x": 256.0, "y": 451.0, "w": 152.0, "h": 67.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-54", "kind": "rounded", "label": "Patient Intake", "x": 468.0, "y": 134.0, "w": 152.0, "h": 45.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-55", "kind": "rounded", "label": "Register (UUIDv4), Update\nDemographics & Allergies", "x": 660.0, "y": 92.0, "w": 152.0, "h": 129.0, "fill": "#dcfce7", "stroke": "#16a34a", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-56", "kind": "rounded", "label": "Clinic Queue", "x": 468.0, "y": 303.0, "w": 152.0, "h": 45.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-57", "kind": "rounded", "label": "Check-in (BOOKED -> CHECKED_IN)\n& Tele-Health Readiness", "x": 660.0, "y": 261.0, "w": 152.0, "h": 129.0, "fill": "#dcfce7", "stroke": "#16a34a", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-58", "kind": "rounded", "label": "Pre-Consult Capture", "x": 468.0, "y": 451.0, "w": 152.0, "h": 67.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-59", "kind": "rounded", "label": "Record Vitals (Derived BMI)\n& Nursing Triage Notes", "x": 660.0, "y": 430.0, "w": 152.0, "h": 108.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-60", "kind": "diamond", "label": "Online?", "x": 852.0, "y": 380.0, "w": 208.0, "h": 208.0, "fill": "#fef3c7", "stroke": "#d97706", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-61", "kind": "rounded", "label": "SQLCipher + Outbox\n(PENDING_SYNC)", "x": 1186.0, "y": 382.0, "w": 152.0, "h": 87.0, "fill": "#e0f2fe", "stroke": "#0284c7", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-62", "kind": "rounded", "label": "Synced to PostgreSQL", "x": 1186.0, "y": 509.0, "w": 152.0, "h": 67.0, "fill": "#dcfce7", "stroke": "#16a34a", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-63", "kind": "rounded", "label": "Dispensing Support", "x": 468.0, "y": 638.0, "w": 152.0, "h": 67.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-64", "kind": "rounded", "label": "View Authorized Rx &\nCheck Stock / Expiry", "x": 660.0, "y": 617.0, "w": 152.0, "h": 108.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-65", "kind": "rounded", "label": "Dispense via Server\nACID Stock Lock", "x": 852.0, "y": 628.0, "w": 152.0, "h": 87.0, "fill": "#dcfce7", "stroke": "#16a34a", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-66", "kind": "rounded", "label": "Diagnosis, Final Plan,\nor Create/Authorize Rx", "x": 468.0, "y": 744.0, "w": 152.0, "h": 129.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-67", "kind": "rounded", "label": "Denied (403) + Audit", "x": 660.0, "y": 776.0, "w": 152.0, "h": 67.0, "fill": "#fee2e2", "stroke": "#dc2626", "dashed": false}], "edges": [{"id": "vNPrEs7sjcQ2lk-gKO7z-68", "source": "vNPrEs7sjcQ2lk-gKO7z-52", "target": "vNPrEs7sjcQ2lk-gKO7z-53", "label": "", "dashed": false, "stroke": "#475569", "points": []}, {"id": "vNPrEs7sjcQ2lk-gKO7z-69", "source": "vNPrEs7sjcQ2lk-gKO7z-53", "target": "vNPrEs7sjcQ2lk-gKO7z-54", "label": "", "dashed": false, "stroke": "#475569", "points": [[428.0, 468.0], [428.0, 157.0]]}, {"id": "vNPrEs7sjcQ2lk-gKO7z-70", "source": "vNPrEs7sjcQ2lk-gKO7z-54", "target": "vNPrEs7sjcQ2lk-gKO7z-55", "label": "", "dashed": false, "stroke": "#475569", "points": []}, {"id": "vNPrEs7sjcQ2lk-gKO7z-71", "source": "vNPrEs7sjcQ2lk-gKO7z-53", "target": "vNPrEs7sjcQ2lk-gKO7z-56", "label": "", "dashed": false, "stroke": "#475569", "points": [[448.0, 476.0], [448.0, 326.0]]}, {"id": "vNPrEs7sjcQ2lk-gKO7z-72", "source": "vNPrEs7sjcQ2lk-gKO7z-56", "target": "vNPrEs7sjcQ2lk-gKO7z-57", "label": "", "dashed": false, "stroke": "#475569", "points": []}, {"id": "vNPrEs7sjcQ2lk-gKO7z-73", "source": "vNPrEs7sjcQ2lk-gKO7z-53", "target": "vNPrEs7sjcQ2lk-gKO7z-58", "label": "", "dashed": false, "stroke": "#475569", "points": []}, {"id": "vNPrEs7sjcQ2lk-gKO7z-74", "source": "vNPrEs7sjcQ2lk-gKO7z-58", "target": "vNPrEs7sjcQ2lk-gKO7z-59", "label": "", "dashed": false, "stroke": "#475569", "points": []}, {"id": "vNPrEs7sjcQ2lk-gKO7z-75", "source": "vNPrEs7sjcQ2lk-gKO7z-59", "target": "vNPrEs7sjcQ2lk-gKO7z-60", "label": "", "dashed": false, "stroke": "#475569", "points": []}, {"id": "vNPrEs7sjcQ2lk-gKO7z-76", "source": "vNPrEs7sjcQ2lk-gKO7z-60", "target": "vNPrEs7sjcQ2lk-gKO7z-61", "label": "Offline", "dashed": false, "stroke": "#475569", "points": [[1080.0, 453.0], [1080.0, 426.0]]}, {"id": "vNPrEs7sjcQ2lk-gKO7z-77", "source": "vNPrEs7sjcQ2lk-gKO7z-60", "target": "vNPrEs7sjcQ2lk-gKO7z-62", "label": "Online", "dashed": false, "stroke": "#475569", "points": [[1080.0, 515.0], [1080.0, 542.0]]}, {"id": "vNPrEs7sjcQ2lk-gKO7z-78", "source": "vNPrEs7sjcQ2lk-gKO7z-53", "target": "vNPrEs7sjcQ2lk-gKO7z-63", "label": "", "dashed": false, "stroke": "#475569", "points": [[448.0, 492.0], [448.0, 671.0]]}, {"id": "vNPrEs7sjcQ2lk-gKO7z-79", "source": "vNPrEs7sjcQ2lk-gKO7z-63", "target": "vNPrEs7sjcQ2lk-gKO7z-64", "label": "", "dashed": false, "stroke": "#475569", "points": []}, {"id": "vNPrEs7sjcQ2lk-gKO7z-80", "source": "vNPrEs7sjcQ2lk-gKO7z-64", "target": "vNPrEs7sjcQ2lk-gKO7z-65", "label": "", "dashed": false, "stroke": "#475569", "points": []}, {"id": "vNPrEs7sjcQ2lk-gKO7z-81", "source": "vNPrEs7sjcQ2lk-gKO7z-53", "target": "vNPrEs7sjcQ2lk-gKO7z-66", "label": "", "dashed": false, "stroke": "#475569", "points": [[428.0, 499.0], [428.0, 809.0]]}, {"id": "vNPrEs7sjcQ2lk-gKO7z-82", "source": "vNPrEs7sjcQ2lk-gKO7z-66", "target": "vNPrEs7sjcQ2lk-gKO7z-67", "label": "", "dashed": false, "stroke": "#475569", "points": []}], "number": "1.3", "navGroup": "Workflows", "cleanTitle": "Nurse Role Flowchart", "shortDesc": "Illustrates Nurse duties including patient intake, queue check-in, pre-consult vitals with derived BMI, triage notes, and stock-locked prescription dispensing support."}, {"category": "Role Flowcharts", "title": "4. Receptionist Role Flowchart", "type": "flowchart", "width": 1544.0, "height": 1027.0, "containers": [], "frames": [], "texts": [], "nodes": [{"id": "vNPrEs7sjcQ2lk-gKO7z-85", "kind": "rounded", "label": "Receptionist Login\nOnline / <=72h Offline", "x": 45.0, "y": 693.0, "w": 171.0, "h": 108.0, "fill": "#1e3a8a", "stroke": "#1e40af", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-86", "kind": "rounded", "label": "Front Desk Dashboard", "x": 256.0, "y": 713.0, "w": 152.0, "h": 67.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-87", "kind": "rounded", "label": "Register / Search Patient\n(<=50ms Offline Search)", "x": 468.0, "y": 158.0, "w": 152.0, "h": 108.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-88", "kind": "diamond", "label": "Duplicate Guard\nMatch?", "x": 660.0, "y": 108.0, "w": 208.0, "h": 208.0, "fill": "#fef3c7", "stroke": "#d97706", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-89", "kind": "rounded", "label": "Flag Duplicate Candidate\n(No Merge Allowed)", "x": 1013.0, "y": 92.0, "w": 152.0, "h": 108.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-90", "kind": "diamond", "label": "Online?", "x": 1013.0, "y": 240.0, "w": 208.0, "h": 208.0, "fill": "#fef3c7", "stroke": "#d97706", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-91", "kind": "rounded", "label": "SQLCipher + Outbox\n(PENDING_SYNC)", "x": 1347.0, "y": 242.0, "w": 152.0, "h": 87.0, "fill": "#e0f2fe", "stroke": "#0284c7", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-92", "kind": "rounded", "label": "Saved + Link Portal User", "x": 1347.0, "y": 369.0, "w": 152.0, "h": 67.0, "fill": "#dcfce7", "stroke": "#16a34a", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-93", "kind": "rounded", "label": "Book / Reschedule Appt", "x": 468.0, "y": 580.0, "w": 152.0, "h": 67.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-94", "kind": "diamond", "label": "Online &\nSlot Free?", "x": 660.0, "y": 509.0, "w": 208.0, "h": 208.0, "fill": "#fef3c7", "stroke": "#d97706", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-95", "kind": "rounded", "label": "PENDING_SYNC\n(No Tele-Health Link)", "x": 1013.0, "y": 488.0, "w": 152.0, "h": 87.0, "fill": "#e0f2fe", "stroke": "#0284c7", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-96", "kind": "rounded", "label": "Blocked (409 Conflict)", "x": 1013.0, "y": 614.0, "w": 152.0, "h": 67.0, "fill": "#fee2e2", "stroke": "#dc2626", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-97", "kind": "rounded", "label": "Confirmed (BOOKED) &\nManage Queue Status", "x": 1013.0, "y": 721.0, "w": 152.0, "h": 108.0, "fill": "#dcfce7", "stroke": "#16a34a", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-98", "kind": "rounded", "label": "Read-Only Reference", "x": 468.0, "y": 777.0, "w": 152.0, "h": 67.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-99", "kind": "rounded", "label": "Medicine Catalog &\nPublic Knowledge Hub", "x": 660.0, "y": 757.0, "w": 152.0, "h": 108.0, "fill": "#dcfce7", "stroke": "#16a34a", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-100", "kind": "rounded", "label": "EMR, Vitals, Rx or\nTele-Health Link", "x": 468.0, "y": 895.0, "w": 152.0, "h": 87.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-101", "kind": "rounded", "label": "Denied (403) + Audit", "x": 660.0, "y": 905.0, "w": 152.0, "h": 67.0, "fill": "#fee2e2", "stroke": "#dc2626", "dashed": false}], "edges": [{"id": "vNPrEs7sjcQ2lk-gKO7z-102", "source": "vNPrEs7sjcQ2lk-gKO7z-85", "target": "vNPrEs7sjcQ2lk-gKO7z-86", "label": "", "dashed": false, "stroke": "#475569", "points": []}, {"id": "vNPrEs7sjcQ2lk-gKO7z-103", "source": "vNPrEs7sjcQ2lk-gKO7z-86", "target": "vNPrEs7sjcQ2lk-gKO7z-87", "label": "", "dashed": false, "stroke": "#475569", "points": [[428.0, 732.0], [428.0, 212.0]]}, {"id": "vNPrEs7sjcQ2lk-gKO7z-104", "source": "vNPrEs7sjcQ2lk-gKO7z-87", "target": "vNPrEs7sjcQ2lk-gKO7z-88", "label": "", "dashed": false, "stroke": "#475569", "points": []}, {"id": "vNPrEs7sjcQ2lk-gKO7z-105", "source": "vNPrEs7sjcQ2lk-gKO7z-88", "target": "vNPrEs7sjcQ2lk-gKO7z-89", "label": "Yes", "dashed": false, "stroke": "#475569", "points": [[888.0, 181.0], [888.0, 146.0]]}, {"id": "vNPrEs7sjcQ2lk-gKO7z-106", "source": "vNPrEs7sjcQ2lk-gKO7z-88", "target": "vNPrEs7sjcQ2lk-gKO7z-90", "label": "No", "dashed": false, "stroke": "#475569", "points": [[888.0, 243.0], [888.0, 344.0]]}, {"id": "vNPrEs7sjcQ2lk-gKO7z-107", "source": "vNPrEs7sjcQ2lk-gKO7z-90", "target": "vNPrEs7sjcQ2lk-gKO7z-91", "label": "Offline", "dashed": false, "stroke": "#475569", "points": [[1241.0, 312.0], [1241.0, 286.0]]}, {"id": "vNPrEs7sjcQ2lk-gKO7z-108", "source": "vNPrEs7sjcQ2lk-gKO7z-90", "target": "vNPrEs7sjcQ2lk-gKO7z-92", "label": "Online", "dashed": false, "stroke": "#475569", "points": [[1241.0, 375.0], [1241.0, 402.0]]}, {"id": "vNPrEs7sjcQ2lk-gKO7z-109", "source": "vNPrEs7sjcQ2lk-gKO7z-86", "target": "vNPrEs7sjcQ2lk-gKO7z-93", "label": "", "dashed": false, "stroke": "#475569", "points": [[448.0, 742.0], [448.0, 613.0]]}, {"id": "vNPrEs7sjcQ2lk-gKO7z-110", "source": "vNPrEs7sjcQ2lk-gKO7z-93", "target": "vNPrEs7sjcQ2lk-gKO7z-94", "label": "", "dashed": false, "stroke": "#475569", "points": []}, {"id": "vNPrEs7sjcQ2lk-gKO7z-111", "source": "vNPrEs7sjcQ2lk-gKO7z-94", "target": "vNPrEs7sjcQ2lk-gKO7z-95", "label": "Offline", "dashed": false, "stroke": "#475569", "points": [[888.0, 566.0], [888.0, 531.0]]}, {"id": "vNPrEs7sjcQ2lk-gKO7z-112", "source": "vNPrEs7sjcQ2lk-gKO7z-94", "target": "vNPrEs7sjcQ2lk-gKO7z-96", "label": "Overlap", "dashed": false, "stroke": "#475569", "points": [[888.0, 613.0], [888.0, 648.0]]}, {"id": "vNPrEs7sjcQ2lk-gKO7z-113", "source": "vNPrEs7sjcQ2lk-gKO7z-94", "target": "vNPrEs7sjcQ2lk-gKO7z-97", "label": "Available", "dashed": false, "stroke": "#475569", "points": [[888.0, 660.0], [888.0, 775.0]]}, {"id": "vNPrEs7sjcQ2lk-gKO7z-114", "source": "vNPrEs7sjcQ2lk-gKO7z-86", "target": "vNPrEs7sjcQ2lk-gKO7z-98", "label": "", "dashed": false, "stroke": "#475569", "points": [[448.0, 751.0], [448.0, 811.0]]}, {"id": "vNPrEs7sjcQ2lk-gKO7z-115", "source": "vNPrEs7sjcQ2lk-gKO7z-98", "target": "vNPrEs7sjcQ2lk-gKO7z-99", "label": "", "dashed": false, "stroke": "#475569", "points": []}, {"id": "vNPrEs7sjcQ2lk-gKO7z-116", "source": "vNPrEs7sjcQ2lk-gKO7z-86", "target": "vNPrEs7sjcQ2lk-gKO7z-100", "label": "", "dashed": false, "stroke": "#475569", "points": [[428.0, 760.0], [428.0, 938.0]]}, {"id": "vNPrEs7sjcQ2lk-gKO7z-117", "source": "vNPrEs7sjcQ2lk-gKO7z-100", "target": "vNPrEs7sjcQ2lk-gKO7z-101", "label": "", "dashed": false, "stroke": "#475569", "points": []}], "number": "1.4", "navGroup": "Workflows", "cleanTitle": "Receptionist Role Flowchart", "shortDesc": "Details Front Desk operations: fast offline patient search, duplicate candidate flagging, appointment booking with conflict checks, and read-only catalog access."}, {"category": "Role Flowcharts", "title": "5. Patient Role Flowchart", "type": "flowchart", "width": 2178.0, "height": 1309.0, "containers": [], "frames": [], "texts": [], "nodes": [{"id": "vNPrEs7sjcQ2lk-gKO7z-120", "kind": "rounded", "label": "Patient Login / Register\nStrict Own-Data Scope", "x": 45.0, "y": 515.0, "w": 171.0, "h": 108.0, "fill": "#1e3a8a", "stroke": "#1e40af", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-121", "kind": "rounded", "label": "Patient Portal", "x": 256.0, "y": 547.0, "w": 152.0, "h": 45.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-122", "kind": "rounded", "label": "Profile & Records", "x": 468.0, "y": 187.0, "w": 152.0, "h": 45.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-123", "kind": "rounded", "label": "Edit Profile & View Own\nEMR / Rx / Summaries", "x": 660.0, "y": 92.0, "w": 152.0, "h": 108.0, "fill": "#dcfce7", "stroke": "#16a34a", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-124", "kind": "rounded", "label": "Other Patient Data", "x": 688.0, "y": 240.0, "w": 152.0, "h": 67.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-125", "kind": "rounded", "label": "Denied (403)", "x": 908.0, "y": 250.0, "w": 152.0, "h": 45.0, "fill": "#fee2e2", "stroke": "#dc2626", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-126", "kind": "rounded", "label": "Appointments", "x": 468.0, "y": 446.0, "w": 152.0, "h": 45.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-127", "kind": "rounded", "label": "Book / Cancel Own Appt", "x": 660.0, "y": 346.0, "w": 152.0, "h": 67.0, "fill": "#dcfce7", "stroke": "#16a34a", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-128", "kind": "diamond", "label": "Visit Type?", "x": 673.0, "y": 465.0, "w": 140.0, "h": 140.0, "fill": "#fef3c7", "stroke": "#d97706", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-129", "kind": "rounded", "label": "Emergency Notice -> Join URL", "x": 1173.0, "y": 440.0, "w": 175.0, "h": 72.0, "fill": "#dcfce7", "stroke": "#16a34a", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-130", "kind": "rounded", "label": "Unavailable Offline", "x": 1173.0, "y": 550.0, "w": 165.0, "h": 58.0, "fill": "#fee2e2", "stroke": "#dc2626", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-131", "kind": "rounded", "label": "Knowledge Hub (EN/MY)", "x": 468.0, "y": 721.0, "w": 152.0, "h": 67.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-132", "kind": "rounded", "label": "Browse 8 Categories &\nSearch (pg_trgm / FTS5)", "x": 688.0, "y": 701.0, "w": 152.0, "h": 108.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-133", "kind": "rounded", "label": "Offline Packs (SHA-256),\nBookmarks & Feedback", "x": 908.0, "y": 701.0, "w": 152.0, "h": 108.0, "fill": "#e0f2fe", "stroke": "#0284c7", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-134", "kind": "rounded", "label": "AI Health Assistant", "x": 468.0, "y": 951.0, "w": 152.0, "h": 67.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-135", "kind": "diamond", "label": "Online?", "x": 660.0, "y": 880.0, "w": 208.0, "h": 208.0, "fill": "#fef3c7", "stroke": "#d97706", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-136", "kind": "rounded", "label": "Fallback: Offline\nKnowledge Search", "x": 1100.0, "y": 847.0, "w": 152.0, "h": 87.0, "fill": "#e0f2fe", "stroke": "#0284c7", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-137", "kind": "diamond", "label": "Red-Flag\nEmergency?", "x": 1100.0, "y": 974.0, "w": 208.0, "h": 208.0, "fill": "#fef3c7", "stroke": "#d97706", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-138", "kind": "rounded", "label": "Urgent-Care Hotline Notice\n(Log ai_safety_events)", "x": 1412.0, "y": 955.0, "w": 196.0, "h": 108.0, "fill": "#fee2e2", "stroke": "#dc2626", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-139", "kind": "rounded", "label": "Hybrid RAG (PUBLISHED Only)\nEMR Isolated", "x": 1412.0, "y": 1103.0, "w": 152.0, "h": 87.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-140", "kind": "diamond", "label": "Grounded?", "x": 1669.0, "y": 1042.0, "w": 208.0, "h": 208.0, "fill": "#fef3c7", "stroke": "#d97706", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-141", "kind": "rounded", "label": "Abstain -> Advise Clinician", "x": 1981.0, "y": 1049.0, "w": 152.0, "h": 67.0, "fill": "#f8fafc", "stroke": "#64748b", "dashed": false}, {"id": "vNPrEs7sjcQ2lk-gKO7z-142", "kind": "rounded", "label": "Cited Answer + Disclaimer\n(No Diagnosis / Dosing)", "x": 1981.0, "y": 1156.0, "w": 152.0, "h": 108.0, "fill": "#dcfce7", "stroke": "#16a34a", "dashed": false}, {"id": "pat-ApC", "kind": "rounded", "label": "Confirmed Clinic Visit", "x": 903.0, "y": 378.0, "w": 175.0, "h": 60.0, "fill": "#dcfce7", "stroke": "#16a34a", "dashed": false}, {"id": "pat-ApT", "kind": "diamond", "label": "Online?", "x": 918.0, "y": 470.0, "w": 130.0, "h": 130.0, "fill": "#fef3c7", "stroke": "#d97706", "dashed": false}], "edges": [{"id": "vNPrEs7sjcQ2lk-gKO7z-143", "source": "vNPrEs7sjcQ2lk-gKO7z-120", "target": "vNPrEs7sjcQ2lk-gKO7z-121", "label": "", "dashed": false, "stroke": "#475569", "points": []}, {"id": "vNPrEs7sjcQ2lk-gKO7z-144", "source": "vNPrEs7sjcQ2lk-gKO7z-121", "target": "vNPrEs7sjcQ2lk-gKO7z-122", "label": "", "dashed": false, "stroke": "#475569", "points": [[428.0, 562.0], [428.0, 209.0]]}, {"id": "vNPrEs7sjcQ2lk-gKO7z-145", "source": "vNPrEs7sjcQ2lk-gKO7z-122", "target": "vNPrEs7sjcQ2lk-gKO7z-123", "label": "", "dashed": false, "stroke": "#475569", "points": [[640.0, 205.0], [640.0, 146.0]]}, {"id": "vNPrEs7sjcQ2lk-gKO7z-146", "source": "vNPrEs7sjcQ2lk-gKO7z-122", "target": "vNPrEs7sjcQ2lk-gKO7z-124", "label": "", "dashed": false, "stroke": "#475569", "points": [[640.0, 214.0], [640.0, 273.0]]}, {"id": "vNPrEs7sjcQ2lk-gKO7z-147", "source": "vNPrEs7sjcQ2lk-gKO7z-124", "target": "vNPrEs7sjcQ2lk-gKO7z-125", "label": "", "dashed": false, "stroke": "#475569", "points": []}, {"id": "vNPrEs7sjcQ2lk-gKO7z-148", "source": "vNPrEs7sjcQ2lk-gKO7z-121", "target": "vNPrEs7sjcQ2lk-gKO7z-126", "label": "", "dashed": false, "stroke": "#475569", "points": [[448.0, 567.0], [448.0, 468.0]]}, {"id": "vNPrEs7sjcQ2lk-gKO7z-149", "source": "vNPrEs7sjcQ2lk-gKO7z-126", "target": "vNPrEs7sjcQ2lk-gKO7z-127", "label": "", "dashed": false, "stroke": "#475569", "points": [[640.0, 464.0], [640.0, 380.0]]}, {"id": "vNPrEs7sjcQ2lk-gKO7z-150", "source": "vNPrEs7sjcQ2lk-gKO7z-126", "target": "vNPrEs7sjcQ2lk-gKO7z-128", "label": "", "dashed": false, "stroke": "#475569", "points": [[638.0, 535.0]]}, {"id": "vNPrEs7sjcQ2lk-gKO7z-151", "source": "vNPrEs7sjcQ2lk-gKO7z-128", "target": "pat-ApC", "label": "Clinic", "dashed": false, "stroke": "#475569", "points": [[848.0, 514.0], [848.0, 408.0]]}, {"id": "vNPrEs7sjcQ2lk-gKO7z-152", "source": "vNPrEs7sjcQ2lk-gKO7z-128", "target": "pat-ApT", "label": "Tele-Health", "dashed": false, "stroke": "#475569", "points": [[848.0, 556.0], [848.0, 535.0]]}, {"id": "vNPrEs7sjcQ2lk-gKO7z-153", "source": "vNPrEs7sjcQ2lk-gKO7z-121", "target": "vNPrEs7sjcQ2lk-gKO7z-131", "label": "", "dashed": false, "stroke": "#475569", "points": [[448.0, 572.0], [448.0, 755.0]]}, {"id": "vNPrEs7sjcQ2lk-gKO7z-154", "source": "vNPrEs7sjcQ2lk-gKO7z-131", "target": "vNPrEs7sjcQ2lk-gKO7z-132", "label": "", "dashed": false, "stroke": "#475569", "points": []}, {"id": "vNPrEs7sjcQ2lk-gKO7z-155", "source": "vNPrEs7sjcQ2lk-gKO7z-132", "target": "vNPrEs7sjcQ2lk-gKO7z-133", "label": "", "dashed": false, "stroke": "#475569", "points": []}, {"id": "vNPrEs7sjcQ2lk-gKO7z-156", "source": "vNPrEs7sjcQ2lk-gKO7z-121", "target": "vNPrEs7sjcQ2lk-gKO7z-134", "label": "", "dashed": false, "stroke": "#475569", "points": [[428.0, 577.0], [428.0, 984.0]]}, {"id": "vNPrEs7sjcQ2lk-gKO7z-157", "source": "vNPrEs7sjcQ2lk-gKO7z-134", "target": "vNPrEs7sjcQ2lk-gKO7z-135", "label": "", "dashed": false, "stroke": "#475569", "points": []}, {"id": "vNPrEs7sjcQ2lk-gKO7z-158", "source": "vNPrEs7sjcQ2lk-gKO7z-135", "target": "vNPrEs7sjcQ2lk-gKO7z-136", "label": "Offline", "dashed": false, "stroke": "#475569", "points": [[888.0, 953.0], [888.0, 890.0]]}, {"id": "vNPrEs7sjcQ2lk-gKO7z-159", "source": "vNPrEs7sjcQ2lk-gKO7z-135", "target": "vNPrEs7sjcQ2lk-gKO7z-137", "label": "Online", "dashed": false, "stroke": "#475569", "points": [[888.0, 1015.0], [888.0, 1078.0]]}, {"id": "vNPrEs7sjcQ2lk-gKO7z-160", "source": "vNPrEs7sjcQ2lk-gKO7z-137", "target": "vNPrEs7sjcQ2lk-gKO7z-138", "label": "Yes", "dashed": false, "stroke": "#475569", "points": [[1328.0, 1046.0], [1328.0, 1009.0]]}, {"id": "vNPrEs7sjcQ2lk-gKO7z-161", "source": "vNPrEs7sjcQ2lk-gKO7z-137", "target": "vNPrEs7sjcQ2lk-gKO7z-139", "label": "No", "dashed": false, "stroke": "#475569", "points": [[1328.0, 1109.0], [1328.0, 1146.0]]}, {"id": "vNPrEs7sjcQ2lk-gKO7z-162", "source": "vNPrEs7sjcQ2lk-gKO7z-139", "target": "vNPrEs7sjcQ2lk-gKO7z-140", "label": "", "dashed": false, "stroke": "#475569", "points": []}, {"id": "vNPrEs7sjcQ2lk-gKO7z-163", "source": "vNPrEs7sjcQ2lk-gKO7z-140", "target": "vNPrEs7sjcQ2lk-gKO7z-141", "label": "No", "dashed": false, "stroke": "#475569", "points": [[1897.0, 1115.0], [1897.0, 1083.0]]}, {"id": "vNPrEs7sjcQ2lk-gKO7z-164", "source": "vNPrEs7sjcQ2lk-gKO7z-140", "target": "vNPrEs7sjcQ2lk-gKO7z-142", "label": "Yes", "dashed": false, "stroke": "#475569", "points": [[1897.0, 1177.0], [1897.0, 1210.0]]}, {"id": "pat-eApTYes", "source": "pat-ApT", "target": "vNPrEs7sjcQ2lk-gKO7z-129", "label": "Yes", "dashed": false, "stroke": "#475569", "points": [[1108.0, 516.0], [1108.0, 476.0]]}, {"id": "pat-eApTNo", "source": "pat-ApT", "target": "vNPrEs7sjcQ2lk-gKO7z-130", "label": "No", "dashed": false, "stroke": "#475569", "points": [[1108.0, 554.0], [1108.0, 579.0]]}], "number": "1.5", "navGroup": "Workflows", "cleanTitle": "Patient Role Flowchart", "shortDesc": "Shows the Patient Portal's strict own-data scope for viewing records, booking appointments, browsing the bilingual Knowledge Hub, and querying the AI Health Assistant."}, {"category": "ER Diagrams", "title": "1. EMR Core, Pharmacy & Sync \u2014 ER Diagram", "type": "er", "width": 3418.0, "height": 3216.0, "containers": [], "frames": [], "texts": [], "nodes": [{"id": "0q3Yms4ZXkUl187UHays-2", "kind": "table", "label": "USERS", "x": 1142.0, "y": 84.0, "w": 275.0, "h": 279.0, "fill": "#FDF4FF", "stroke": "#E879F9", "rows": [{"type": "uuid", "name": "id", "key": "PK"}, {"type": "varchar", "name": "email", "key": "UK"}, {"type": "varchar", "name": "password_hash", "key": ""}, {"type": "varchar", "name": "full_name", "key": ""}, {"type": "boolean", "name": "is_active", "key": ""}, {"type": "timestamp", "name": "created_at", "key": ""}]}, {"id": "0q3Yms4ZXkUl187UHays-27", "kind": "table", "label": "ROLES", "x": 40.0, "y": 243.0, "w": 178.0, "h": 119.0, "fill": "#F0FDFA", "stroke": "#2DD4BF", "rows": [{"type": "uuid", "name": "id", "key": "PK"}, {"type": "varchar", "name": "code", "key": "UK"}]}, {"id": "0q3Yms4ZXkUl187UHays-36", "kind": "table", "label": "USER_ROLES", "x": 62.0, "y": 563.0, "w": 192.0, "h": 119.0, "fill": "#FFF7ED", "stroke": "#FB923C", "rows": [{"type": "uuid", "name": "user_id", "key": "PK,FK"}, {"type": "uuid", "name": "role_id", "key": "PK,FK"}]}, {"id": "0q3Yms4ZXkUl187UHays-45", "kind": "table", "label": "USER_PERMISSIONS", "x": 931.0, "y": 563.0, "w": 282.0, "h": 119.0, "fill": "#ECFEFF", "stroke": "#22D3EE", "rows": [{"type": "uuid", "name": "user_id", "key": "PK,FK"}, {"type": "varchar", "name": "permission_code", "key": "PK"}]}, {"id": "0q3Yms4ZXkUl187UHays-54", "kind": "table", "label": "REFRESH_TOKENS", "x": 1949.0, "y": 563.0, "w": 279.0, "h": 279.0, "fill": "#F0FDF4", "stroke": "#4ADE80", "rows": [{"type": "uuid", "name": "id", "key": "PK"}, {"type": "uuid", "name": "user_id", "key": "FK"}, {"type": "uuid", "name": "jti", "key": "UK"}, {"type": "uuid", "name": "token_family_id", "key": ""}, {"type": "timestamp", "name": "revoked_at", "key": ""}, {"type": "timestamp", "name": "expires_at", "key": ""}]}, {"id": "0q3Yms4ZXkUl187UHays-79", "kind": "table", "label": "USER_DEVICES", "x": 631.0, "y": 563.0, "w": 260.0, "h": 199.0, "fill": "#F5F3FF", "stroke": "#A78BFA", "rows": [{"type": "uuid", "name": "id", "key": "PK"}, {"type": "uuid", "name": "user_id", "key": "FK"}, {"type": "varchar", "name": "device_name", "key": ""}, {"type": "bigint", "name": "last_change_seq", "key": ""}]}, {"id": "0q3Yms4ZXkUl187UHays-96", "kind": "table", "label": "PATIENTS", "x": 2268.0, "y": 563.0, "w": 268.0, "h": 439.0, "fill": "#FEF2F2", "stroke": "#F87171", "rows": [{"type": "uuid", "name": "id", "key": "PK"}, {"type": "uuid", "name": "user_id", "key": "FK"}, {"type": "varchar", "name": "clinic_patient_no", "key": "UK"}, {"type": "varchar", "name": "full_name", "key": ""}, {"type": "date", "name": "dob", "key": ""}, {"type": "varchar", "name": "gender", "key": ""}, {"type": "varchar", "name": "phone", "key": ""}, {"type": "varchar", "name": "blood_type", "key": ""}, {"type": "int", "name": "version", "key": ""}, {"type": "boolean", "name": "is_deleted", "key": ""}]}, {"id": "0q3Yms4ZXkUl187UHays-137", "kind": "table", "label": "PATIENT_CONTACTS", "x": 1616.0, "y": 1142.0, "w": 230.0, "h": 239.0, "fill": "#FEFCE8", "stroke": "#FACC15", "rows": [{"type": "uuid", "name": "id", "key": "PK"}, {"type": "uuid", "name": "patient_id", "key": "FK"}, {"type": "varchar", "name": "name", "key": ""}, {"type": "varchar", "name": "relationship", "key": ""}, {"type": "varchar", "name": "phone", "key": ""}]}, {"id": "0q3Yms4ZXkUl187UHays-158", "kind": "table", "label": "PATIENT_ALLERGIES", "x": 2180.0, "y": 1142.0, "w": 247.0, "h": 199.0, "fill": "#EEF2FF", "stroke": "#818CF8", "rows": [{"type": "uuid", "name": "id", "key": "PK"}, {"type": "uuid", "name": "patient_id", "key": "FK"}, {"type": "varchar", "name": "allergen_name", "key": ""}, {"type": "varchar", "name": "severity", "key": ""}]}, {"id": "0q3Yms4ZXkUl187UHays-175", "kind": "table", "label": "PATIENT_CONDITIONS", "x": 2579.0, "y": 1142.0, "w": 255.0, "h": 199.0, "fill": "#F7FEE7", "stroke": "#A3E635", "rows": [{"type": "uuid", "name": "id", "key": "PK"}, {"type": "uuid", "name": "patient_id", "key": "FK"}, {"type": "varchar", "name": "condition_name", "key": ""}, {"type": "varchar", "name": "status", "key": ""}]}, {"id": "0q3Yms4ZXkUl187UHays-192", "kind": "table", "label": "APPOINTMENTS", "x": 2874.0, "y": 1142.0, "w": 290.0, "h": 359.0, "fill": "#F0F9FF", "stroke": "#38BDF8", "rows": [{"type": "uuid", "name": "id", "key": "PK"}, {"type": "uuid", "name": "patient_id", "key": "FK"}, {"type": "uuid", "name": "doctor_id", "key": "FK"}, {"type": "timestamp", "name": "scheduled_at", "key": ""}, {"type": "int", "name": "duration_minutes", "key": ""}, {"type": "varchar", "name": "visit_type", "key": ""}, {"type": "varchar", "name": "status", "key": ""}, {"type": "int", "name": "version", "key": ""}]}, {"id": "0q3Yms4ZXkUl187UHays-225", "kind": "table", "label": "TELEHEALTH_SESSIONS", "x": 2337.0, "y": 1640.0, "w": 255.0, "h": 239.0, "fill": "#FFF1F2", "stroke": "#FB7185", "rows": [{"type": "uuid", "name": "id", "key": "PK"}, {"type": "uuid", "name": "appointment_id", "key": "FK"}, {"type": "varchar", "name": "provider_name", "key": ""}, {"type": "varchar", "name": "meeting_url", "key": ""}, {"type": "varchar", "name": "status", "key": ""}]}, {"id": "0q3Yms4ZXkUl187UHays-246", "kind": "table", "label": "CLINICAL_ENCOUNTERS", "x": 2782.0, "y": 1640.0, "w": 277.0, "h": 359.0, "fill": "#FDF4FF", "stroke": "#E879F9", "rows": [{"type": "uuid", "name": "id", "key": "PK"}, {"type": "uuid", "name": "patient_id", "key": "FK"}, {"type": "uuid", "name": "doctor_id", "key": "FK"}, {"type": "uuid", "name": "appointment_id", "key": "FK"}, {"type": "text", "name": "chief_complaint", "key": ""}, {"type": "varchar", "name": "status", "key": ""}, {"type": "int", "name": "version", "key": ""}, {"type": "timestamp", "name": "created_at", "key": ""}]}, {"id": "0q3Yms4ZXkUl187UHays-279", "kind": "table", "label": "VITAL_SIGNS", "x": 2526.0, "y": 2139.0, "w": 283.0, "h": 519.0, "fill": "#F0FDFA", "stroke": "#2DD4BF", "rows": [{"type": "uuid", "name": "id", "key": "PK"}, {"type": "uuid", "name": "encounter_id", "key": "FK"}, {"type": "uuid", "name": "recorded_by", "key": "FK"}, {"type": "int", "name": "bp_systolic", "key": ""}, {"type": "int", "name": "bp_diastolic", "key": ""}, {"type": "int", "name": "heart_rate", "key": ""}, {"type": "numeric", "name": "temperature_c", "key": ""}, {"type": "int", "name": "respiratory_rate", "key": ""}, {"type": "int", "name": "spo2_pct", "key": ""}, {"type": "numeric", "name": "weight_kg", "key": ""}, {"type": "numeric", "name": "height_cm", "key": ""}, {"type": "timestamp", "name": "measured_at", "key": ""}]}, {"id": "0q3Yms4ZXkUl187UHays-328", "kind": "table", "label": "CLINICAL_NOTES", "x": 3143.0, "y": 2139.0, "w": 235.0, "h": 239.0, "fill": "#FFF7ED", "stroke": "#FB923C", "rows": [{"type": "uuid", "name": "id", "key": "PK"}, {"type": "uuid", "name": "encounter_id", "key": "FK"}, {"type": "uuid", "name": "author_id", "key": "FK"}, {"type": "varchar", "name": "note_type", "key": ""}, {"type": "text", "name": "content", "key": ""}]}, {"id": "0q3Yms4ZXkUl187UHays-349", "kind": "table", "label": "DIAGNOSES", "x": 2849.0, "y": 2139.0, "w": 254.0, "h": 279.0, "fill": "#ECFEFF", "stroke": "#22D3EE", "rows": [{"type": "uuid", "name": "id", "key": "PK"}, {"type": "uuid", "name": "encounter_id", "key": "FK"}, {"type": "varchar", "name": "icd10_code", "key": ""}, {"type": "text", "name": "description", "key": ""}, {"type": "text", "name": "treatment_plan", "key": ""}, {"type": "date", "name": "follow_up_date", "key": ""}]}, {"id": "0q3Yms4ZXkUl187UHays-374", "kind": "table", "label": "CLINICAL_AMENDMENTS", "x": 2229.0, "y": 2139.0, "w": 257.0, "h": 279.0, "fill": "#F0FDF4", "stroke": "#4ADE80", "rows": [{"type": "uuid", "name": "id", "key": "PK"}, {"type": "uuid", "name": "encounter_id", "key": "FK"}, {"type": "uuid", "name": "amended_by", "key": "FK"}, {"type": "jsonb", "name": "diff_payload", "key": ""}, {"type": "text", "name": "reason", "key": ""}, {"type": "timestamp", "name": "created_at", "key": ""}]}, {"id": "0q3Yms4ZXkUl187UHays-399", "kind": "table", "label": "PRESCRIPTIONS", "x": 1731.0, "y": 2234.0, "w": 266.0, "h": 279.0, "fill": "#F5F3FF", "stroke": "#A78BFA", "rows": [{"type": "uuid", "name": "id", "key": "PK"}, {"type": "uuid", "name": "patient_id", "key": "FK"}, {"type": "uuid", "name": "encounter_id", "key": "FK"}, {"type": "uuid", "name": "prescriber_id", "key": "FK"}, {"type": "varchar", "name": "status", "key": ""}, {"type": "timestamp", "name": "authorized_at", "key": ""}]}, {"id": "0q3Yms4ZXkUl187UHays-424", "kind": "table", "label": "PRESCRIPTION_ITEMS", "x": 1717.0, "y": 2777.0, "w": 287.0, "h": 319.0, "fill": "#FEF2F2", "stroke": "#F87171", "rows": [{"type": "uuid", "name": "id", "key": "PK"}, {"type": "uuid", "name": "prescription_id", "key": "FK"}, {"type": "uuid", "name": "medicine_id", "key": "FK"}, {"type": "varchar", "name": "dosage_instructions", "key": ""}, {"type": "varchar", "name": "frequency", "key": ""}, {"type": "int", "name": "duration_days", "key": ""}, {"type": "int", "name": "quantity", "key": ""}]}, {"id": "0q3Yms4ZXkUl187UHays-453", "kind": "table", "label": "MEDICINES", "x": 1197.0, "y": 1640.0, "w": 243.0, "h": 359.0, "fill": "#FEFCE8", "stroke": "#FACC15", "rows": [{"type": "uuid", "name": "id", "key": "PK"}, {"type": "varchar", "name": "name", "key": ""}, {"type": "varchar", "name": "generic_name", "key": ""}, {"type": "varchar", "name": "strength", "key": ""}, {"type": "varchar", "name": "formulation", "key": ""}, {"type": "numeric", "name": "unit_price", "key": ""}, {"type": "int", "name": "stock_qty", "key": ""}, {"type": "int", "name": "reorder_level", "key": ""}]}, {"id": "0q3Yms4ZXkUl187UHays-486", "kind": "table", "label": "MEDICINE_BATCHES", "x": 955.0, "y": 2278.0, "w": 243.0, "h": 239.0, "fill": "#EEF2FF", "stroke": "#818CF8", "rows": [{"type": "uuid", "name": "id", "key": "PK"}, {"type": "uuid", "name": "medicine_id", "key": "FK"}, {"type": "varchar", "name": "batch_number", "key": ""}, {"type": "date", "name": "expiry_date", "key": ""}, {"type": "int", "name": "batch_qty", "key": ""}]}, {"id": "0q3Yms4ZXkUl187UHays-507", "kind": "table", "label": "INVENTORY_TRANSACTIONS", "x": 1072.0, "y": 2777.0, "w": 273.0, "h": 399.0, "fill": "#F7FEE7", "stroke": "#A3E635", "rows": [{"type": "uuid", "name": "id", "key": "PK"}, {"type": "uuid", "name": "medicine_id", "key": "FK"}, {"type": "uuid", "name": "batch_id", "key": "FK"}, {"type": "uuid", "name": "prescription_id", "key": "FK"}, {"type": "uuid", "name": "actor_id", "key": "FK"}, {"type": "varchar", "name": "txn_type", "key": ""}, {"type": "int", "name": "qty_delta", "key": ""}, {"type": "text", "name": "reason", "key": ""}, {"type": "timestamp", "name": "created_at", "key": ""}]}, {"id": "0q3Yms4ZXkUl187UHays-544", "kind": "table", "label": "SYNC_LOGS", "x": 302.0, "y": 563.0, "w": 289.0, "h": 279.0, "fill": "#F0F9FF", "stroke": "#38BDF8", "rows": [{"type": "uuid", "name": "id", "key": "PK"}, {"type": "uuid", "name": "user_id", "key": "FK"}, {"type": "uuid", "name": "idempotency_key", "key": "UK"}, {"type": "varchar", "name": "request_hash", "key": ""}, {"type": "varchar", "name": "status", "key": ""}, {"type": "timestamp", "name": "created_at", "key": ""}]}, {"id": "0q3Yms4ZXkUl187UHays-569", "kind": "table", "label": "SYNC_CHANGE_LOG", "x": 504.0, "y": 84.0, "w": 249.0, "h": 279.0, "fill": "#FFF1F2", "stroke": "#FB7185", "rows": [{"type": "bigint", "name": "change_seq", "key": "PK"}, {"type": "varchar", "name": "entity_type", "key": ""}, {"type": "uuid", "name": "entity_id", "key": ""}, {"type": "varchar", "name": "operation", "key": ""}, {"type": "boolean", "name": "is_deleted", "key": ""}, {"type": "timestamp", "name": "changed_at", "key": ""}]}, {"id": "0q3Yms4ZXkUl187UHays-594", "kind": "table", "label": "AUDIT_LOGS", "x": 1253.0, "y": 563.0, "w": 255.0, "h": 319.0, "fill": "#FDF4FF", "stroke": "#E879F9", "rows": [{"type": "uuid", "name": "id", "key": "PK"}, {"type": "uuid", "name": "actor_id", "key": "FK"}, {"type": "varchar", "name": "action", "key": ""}, {"type": "varchar", "name": "entity_type", "key": ""}, {"type": "uuid", "name": "entity_id", "key": ""}, {"type": "jsonb", "name": "before_after", "key": ""}, {"type": "timestamp", "name": "created_at", "key": ""}]}], "edges": [{"id": "0q3Yms4ZXkUl187UHays-623", "source": "0q3Yms4ZXkUl187UHays-2", "target": "0q3Yms4ZXkUl187UHays-36", "label": "has", "dashed": false, "stroke": "#000000", "points": [[1176.0, 382.0], [204.0, 382.0], [204.0, 543.0], [186.0, 543.0]]}, {"id": "0q3Yms4ZXkUl187UHays-624", "source": "0q3Yms4ZXkUl187UHays-27", "target": "0q3Yms4ZXkUl187UHays-36", "label": "assigned_to", "dashed": false, "stroke": "#000000", "points": []}, {"id": "0q3Yms4ZXkUl187UHays-625", "source": "0q3Yms4ZXkUl187UHays-2", "target": "0q3Yms4ZXkUl187UHays-45", "label": "holds", "dashed": false, "stroke": "#000000", "points": [[1245.0, 442.0], [1072.0, 442.0]]}, {"id": "0q3Yms4ZXkUl187UHays-626", "source": "0q3Yms4ZXkUl187UHays-2", "target": "0q3Yms4ZXkUl187UHays-54", "label": "owns", "dashed": false, "stroke": "#000000", "points": [[1315.0, 442.0], [2089.0, 442.0]]}, {"id": "0q3Yms4ZXkUl187UHays-627", "source": "0q3Yms4ZXkUl187UHays-2", "target": "0q3Yms4ZXkUl187UHays-79", "label": "registers", "dashed": false, "stroke": "#000000", "points": [[1222.0, 422.0], [761.0, 422.0]]}, {"id": "0q3Yms4ZXkUl187UHays-628", "source": "0q3Yms4ZXkUl187UHays-2", "target": "0q3Yms4ZXkUl187UHays-96", "label": "links_portal", "dashed": false, "stroke": "#000000", "points": [[1338.0, 422.0], [2402.0, 422.0]]}, {"id": "0q3Yms4ZXkUl187UHays-629", "source": "0q3Yms4ZXkUl187UHays-2", "target": "0q3Yms4ZXkUl187UHays-192", "label": "doctor_for", "dashed": false, "stroke": "#000000", "points": [[1361.0, 402.0], [3039.0, 402.0], [3039.0, 513.0], [3039.0, 1091.0], [3039.0, 1122.0], [3064.0, 1122.0]]}, {"id": "0q3Yms4ZXkUl187UHays-630", "source": "0q3Yms4ZXkUl187UHays-2", "target": "0q3Yms4ZXkUl187UHays-246", "label": "leads", "dashed": false, "stroke": "#000000", "points": [[1384.0, 382.0], [3259.0, 382.0], [3259.0, 513.0], [3259.0, 782.0], [3259.0, 1320.0], [3259.0, 1570.0], [3259.0, 1620.0], [2985.0, 1620.0]]}, {"id": "0q3Yms4ZXkUl187UHays-631", "source": "0q3Yms4ZXkUl187UHays-2", "target": "0q3Yms4ZXkUl187UHays-399", "label": "authorizes", "dashed": false, "stroke": "#000000", "points": [[1291.0, 462.0], [1538.0, 462.0], [1538.0, 513.0], [1538.0, 782.0], [1538.0, 1091.0], [1538.0, 1570.0], [1538.0, 1819.0], [1538.0, 2089.0], [1538.0, 2119.0], [1803.0, 2119.0]]}, {"id": "0q3Yms4ZXkUl187UHays-632", "source": "0q3Yms4ZXkUl187UHays-2", "target": "0q3Yms4ZXkUl187UHays-544", "label": "pushes", "dashed": false, "stroke": "#000000", "points": [[1199.0, 402.0], [447.0, 402.0]]}, {"id": "0q3Yms4ZXkUl187UHays-633", "source": "0q3Yms4ZXkUl187UHays-2", "target": "0q3Yms4ZXkUl187UHays-594", "label": "triggers", "dashed": false, "stroke": "#000000", "points": [[1268.0, 482.0], [1381.0, 482.0]]}, {"id": "0q3Yms4ZXkUl187UHays-634", "source": "0q3Yms4ZXkUl187UHays-96", "target": "0q3Yms4ZXkUl187UHays-137", "label": "has", "dashed": false, "stroke": "#000000", "points": [[2314.0, 1021.0], [1731.0, 1021.0]]}, {"id": "0q3Yms4ZXkUl187UHays-635", "source": "0q3Yms4ZXkUl187UHays-96", "target": "0q3Yms4ZXkUl187UHays-158", "label": "has", "dashed": false, "stroke": "#000000", "points": [[2385.0, 1061.0], [2303.0, 1061.0]]}, {"id": "0q3Yms4ZXkUl187UHays-636", "source": "0q3Yms4ZXkUl187UHays-96", "target": "0q3Yms4ZXkUl187UHays-175", "label": "has", "dashed": false, "stroke": "#000000", "points": [[2456.0, 1041.0], [2706.0, 1041.0]]}, {"id": "0q3Yms4ZXkUl187UHays-637", "source": "0q3Yms4ZXkUl187UHays-96", "target": "0q3Yms4ZXkUl187UHays-192", "label": "books", "dashed": false, "stroke": "#000000", "points": [[2491.0, 1021.0], [2974.0, 1021.0]]}, {"id": "0q3Yms4ZXkUl187UHays-638", "source": "0q3Yms4ZXkUl187UHays-96", "target": "0q3Yms4ZXkUl187UHays-246", "label": "undergoes", "dashed": false, "stroke": "#000000", "points": [[2420.0, 1061.0], [2503.0, 1061.0], [2503.0, 1091.0], [2503.0, 1539.0], [2608.0, 1539.0], [2608.0, 1570.0], [2608.0, 1600.0], [2856.0, 1600.0]]}, {"id": "0q3Yms4ZXkUl187UHays-639", "source": "0q3Yms4ZXkUl187UHays-96", "target": "0q3Yms4ZXkUl187UHays-399", "label": "receives", "dashed": false, "stroke": "#000000", "points": [[2349.0, 1041.0], [1866.0, 1041.0], [1866.0, 1091.0], [1866.0, 1320.0], [1866.0, 1819.0], [1866.0, 2089.0], [1866.0, 2119.0], [1864.0, 2119.0]]}, {"id": "0q3Yms4ZXkUl187UHays-640", "source": "0q3Yms4ZXkUl187UHays-192", "target": "0q3Yms4ZXkUl187UHays-225", "label": "spawns", "dashed": false, "stroke": "#000000", "points": [[2974.0, 1519.0], [2464.0, 1519.0]]}, {"id": "0q3Yms4ZXkUl187UHays-641", "source": "0q3Yms4ZXkUl187UHays-192", "target": "0q3Yms4ZXkUl187UHays-246", "label": "results_in", "dashed": false, "stroke": "#000000", "points": [[3064.0, 1519.0], [3169.0, 1519.0], [3169.0, 1600.0], [2921.0, 1600.0]]}, {"id": "0q3Yms4ZXkUl187UHays-642", "source": "0q3Yms4ZXkUl187UHays-246", "target": "0q3Yms4ZXkUl187UHays-279", "label": "records", "dashed": false, "stroke": "#000000", "points": [[2921.0, 2058.0], [2667.0, 2058.0]]}, {"id": "0q3Yms4ZXkUl187UHays-643", "source": "0q3Yms4ZXkUl187UHays-246", "target": "0q3Yms4ZXkUl187UHays-328", "label": "contains", "dashed": false, "stroke": "#000000", "points": [[3006.0, 2018.0], [3260.0, 2018.0]]}, {"id": "0q3Yms4ZXkUl187UHays-644", "source": "0q3Yms4ZXkUl187UHays-246", "target": "0q3Yms4ZXkUl187UHays-349", "label": "has", "dashed": false, "stroke": "#000000", "points": [[2964.0, 2018.0], [2976.0, 2018.0]]}, {"id": "0q3Yms4ZXkUl187UHays-645", "source": "0q3Yms4ZXkUl187UHays-246", "target": "0q3Yms4ZXkUl187UHays-374", "label": "amended_by", "dashed": false, "stroke": "#000000", "points": [[2878.0, 2038.0], [2357.0, 2038.0]]}, {"id": "0q3Yms4ZXkUl187UHays-646", "source": "0q3Yms4ZXkUl187UHays-246", "target": "0q3Yms4ZXkUl187UHays-399", "label": "generates", "dashed": false, "stroke": "#000000", "points": [[2835.0, 2018.0], [1997.0, 2018.0], [1997.0, 2119.0], [1926.0, 2119.0]]}, {"id": "0q3Yms4ZXkUl187UHays-647", "source": "0q3Yms4ZXkUl187UHays-399", "target": "0q3Yms4ZXkUl187UHays-424", "label": "includes", "dashed": false, "stroke": "#000000", "points": []}, {"id": "0q3Yms4ZXkUl187UHays-648", "source": "0q3Yms4ZXkUl187UHays-399", "target": "0q3Yms4ZXkUl187UHays-507", "label": "dispenses_via", "dashed": false, "stroke": "#000000", "points": [[1823.0, 2676.0], [1347.0, 2676.0], [1347.0, 2757.0], [1272.0, 2757.0]]}, {"id": "0q3Yms4ZXkUl187UHays-649", "source": "0q3Yms4ZXkUl187UHays-453", "target": "0q3Yms4ZXkUl187UHays-424", "label": "prescribed_in", "dashed": false, "stroke": "#000000", "points": [[1374.0, 2018.0], [1416.0, 2018.0], [1416.0, 2089.0], [1416.0, 2706.0], [1416.0, 2737.0], [1816.0, 2737.0]]}, {"id": "0q3Yms4ZXkUl187UHays-650", "source": "0q3Yms4ZXkUl187UHays-453", "target": "0q3Yms4ZXkUl187UHays-486", "label": "stocked_as", "dashed": false, "stroke": "#000000", "points": [[1263.0, 2018.0], [1077.0, 2018.0]]}, {"id": "0q3Yms4ZXkUl187UHays-651", "source": "0q3Yms4ZXkUl187UHays-453", "target": "0q3Yms4ZXkUl187UHays-507", "label": "tracked_by", "dashed": false, "stroke": "#000000", "points": [[1319.0, 2018.0], [1277.0, 2018.0], [1277.0, 2089.0], [1277.0, 2706.0], [1277.0, 2737.0], [1209.0, 2737.0]]}, {"id": "0q3Yms4ZXkUl187UHays-652", "source": "0q3Yms4ZXkUl187UHays-486", "target": "0q3Yms4ZXkUl187UHays-507", "label": "deducted_from", "dashed": false, "stroke": "#000000", "points": [[1077.0, 2737.0], [1145.0, 2737.0]]}, {"id": "er-users-vitals", "source": "0q3Yms4ZXkUl187UHays-2", "target": "0q3Yms4ZXkUl187UHays-279", "label": "records", "dashed": false, "stroke": "#000000", "points": [[1885.0, 210.0], [1885.0, 2044.0], [2665.0, 2044.0]]}, {"id": "er-users-notes", "source": "0q3Yms4ZXkUl187UHays-2", "target": "0q3Yms4ZXkUl187UHays-328", "label": "authors", "dashed": false, "stroke": "#000000", "points": [[3315.0, 154.0]]}, {"id": "er-users-amendments", "source": "0q3Yms4ZXkUl187UHays-2", "target": "0q3Yms4ZXkUl187UHays-374", "label": "amends", "dashed": false, "stroke": "#000000", "points": [[1915.0, 265.0], [1915.0, 2074.0], [2319.0, 2074.0]]}, {"id": "er-users-invtx", "source": "0q3Yms4ZXkUl187UHays-2", "target": "0q3Yms4ZXkUl187UHays-507", "label": "executes", "dashed": false, "stroke": "#000000", "points": [[1565.0, 321.0], [1565.0, 2724.0], [1280.0, 2724.0]]}], "number": "2.1", "navGroup": "Database", "cleanTitle": "EMR Core, Pharmacy & Sync \u2014 ER Diagram", "shortDesc": "Defines the 25 relational tables for RBAC/PBAC auth, patient demographics & allergies, encounters, prescriptions, batch pharmacy inventory, sync change logs, and audit logs."}, {"category": "ER Diagrams", "title": "2. Medical Knowledge Hub & AI Assistant \u2014 ER Diagram", "type": "er", "width": 2110.0, "height": 2178.0, "containers": [], "frames": [], "texts": [], "nodes": [{"id": "0q3Yms4ZXkUl187UHays-654", "kind": "table", "label": "USERS", "x": 1234.0, "y": 583.0, "w": 213.0, "h": 119.0, "fill": "#FDF4FF", "stroke": "#E879F9", "rows": [{"type": "uuid", "name": "id", "key": "PK"}, {"type": "varchar", "name": "full_name", "key": ""}]}, {"id": "0q3Yms4ZXkUl187UHays-663", "kind": "table", "label": "KNOWLEDGE_CATEGORIES", "x": 720.0, "y": 124.0, "w": 220.0, "h": 199.0, "fill": "#F0FDFA", "stroke": "#2DD4BF", "rows": [{"type": "uuid", "name": "id", "key": "PK"}, {"type": "varchar", "name": "slug", "key": "UK"}, {"type": "varchar", "name": "name_en", "key": ""}, {"type": "varchar", "name": "name_my", "key": ""}]}, {"id": "0q3Yms4ZXkUl187UHays-680", "kind": "table", "label": "KNOWLEDGE_SOURCES", "x": 419.0, "y": 84.0, "w": 261.0, "h": 239.0, "fill": "#FFF7ED", "stroke": "#FB923C", "rows": [{"type": "uuid", "name": "id", "key": "PK"}, {"type": "varchar", "name": "organization", "key": ""}, {"type": "varchar", "name": "license_code", "key": ""}, {"type": "text", "name": "attribution_text", "key": ""}, {"type": "varchar", "name": "reuse_status", "key": ""}]}, {"id": "0q3Yms4ZXkUl187UHays-701", "kind": "table", "label": "KNOWLEDGE_ARTICLES", "x": 508.0, "y": 424.0, "w": 250.0, "h": 279.0, "fill": "#ECFEFF", "stroke": "#22D3EE", "rows": [{"type": "uuid", "name": "id", "key": "PK"}, {"type": "uuid", "name": "category_id", "key": "FK"}, {"type": "uuid", "name": "source_id", "key": "FK"}, {"type": "varchar", "name": "slug", "key": "UK"}, {"type": "boolean", "name": "ai_assisted", "key": ""}, {"type": "timestamp", "name": "created_at", "key": ""}]}, {"id": "0q3Yms4ZXkUl187UHays-726", "kind": "table", "label": "KNOWLEDGE_VERSIONS", "x": 339.0, "y": 863.0, "w": 313.0, "h": 599.0, "fill": "#F0FDF4", "stroke": "#4ADE80", "rows": [{"type": "uuid", "name": "id", "key": "PK"}, {"type": "uuid", "name": "article_id", "key": "FK"}, {"type": "varchar", "name": "language_code", "key": ""}, {"type": "int", "name": "version_number", "key": ""}, {"type": "varchar", "name": "title", "key": ""}, {"type": "text", "name": "summary", "key": ""}, {"type": "jsonb", "name": "body_json", "key": ""}, {"type": "varchar", "name": "status", "key": ""}, {"type": "boolean", "name": "is_current_published", "key": ""}, {"type": "varchar", "name": "content_hash", "key": ""}, {"type": "timestamp", "name": "published_at", "key": ""}, {"type": "timestamp", "name": "last_reviewed_at", "key": ""}, {"type": "date", "name": "next_review_due", "key": ""}, {"type": "timestamp", "name": "withdrawn_at", "key": ""}]}, {"id": "0q3Yms4ZXkUl187UHays-783", "kind": "table", "label": "KNOWLEDGE_REVIEWS", "x": 1152.0, "y": 1560.0, "w": 253.0, "h": 319.0, "fill": "#F5F3FF", "stroke": "#A78BFA", "rows": [{"type": "uuid", "name": "id", "key": "PK"}, {"type": "uuid", "name": "version_id", "key": "FK"}, {"type": "uuid", "name": "reviewer_id", "key": "FK"}, {"type": "varchar", "name": "review_type", "key": ""}, {"type": "varchar", "name": "decision", "key": ""}, {"type": "text", "name": "comments", "key": ""}, {"type": "timestamp", "name": "reviewed_at", "key": ""}]}, {"id": "0q3Yms4ZXkUl187UHays-812", "kind": "table", "label": "KNOWLEDGE_CHUNKS", "x": 207.0, "y": 1580.0, "w": 238.0, "h": 279.0, "fill": "#FEF2F2", "stroke": "#F87171", "rows": [{"type": "uuid", "name": "id", "key": "PK"}, {"type": "uuid", "name": "version_id", "key": "FK"}, {"type": "int", "name": "chunk_index", "key": ""}, {"type": "text", "name": "chunk_text", "key": ""}, {"type": "tsvector", "name": "fts_vector", "key": ""}, {"type": "vector", "name": "embedding", "key": ""}]}, {"id": "0q3Yms4ZXkUl187UHays-837", "kind": "table", "label": "KNOWLEDGE_TAGS", "x": 40.0, "y": 583.0, "w": 183.0, "h": 119.0, "fill": "#FEFCE8", "stroke": "#FACC15", "rows": [{"type": "uuid", "name": "id", "key": "PK"}, {"type": "varchar", "name": "name", "key": "UK"}]}, {"id": "0q3Yms4ZXkUl187UHays-846", "kind": "table", "label": "KNOWLEDGE_ARTICLE_TAGS", "x": 64.0, "y": 863.0, "w": 234.0, "h": 119.0, "fill": "#EEF2FF", "stroke": "#818CF8", "rows": [{"type": "uuid", "name": "article_id", "key": "PK,FK"}, {"type": "uuid", "name": "tag_id", "key": "PK,FK"}]}, {"id": "0q3Yms4ZXkUl187UHays-855", "kind": "table", "label": "KNOWLEDGE_PACKS", "x": 132.0, "y": 84.0, "w": 247.0, "h": 239.0, "fill": "#F7FEE7", "stroke": "#A3E635", "rows": [{"type": "uuid", "name": "id", "key": "PK"}, {"type": "varchar", "name": "name", "key": ""}, {"type": "varchar", "name": "language_code", "key": ""}, {"type": "varchar", "name": "content_hash", "key": ""}, {"type": "int", "name": "size_bytes", "key": ""}]}, {"id": "0q3Yms4ZXkUl187UHays-876", "kind": "table", "label": "PATIENT_BOOKMARKS", "x": 692.0, "y": 863.0, "w": 263.0, "h": 159.0, "fill": "#F0F9FF", "stroke": "#38BDF8", "rows": [{"type": "uuid", "name": "user_id", "key": "PK,FK"}, {"type": "uuid", "name": "article_id", "key": "PK,FK"}, {"type": "timestamp", "name": "created_at", "key": ""}]}, {"id": "0q3Yms4ZXkUl187UHays-889", "kind": "table", "label": "KNOWLEDGE_READING_HISTORY", "x": 1091.0, "y": 863.0, "w": 262.0, "h": 199.0, "fill": "#FFF1F2", "stroke": "#FB7185", "rows": [{"type": "uuid", "name": "id", "key": "PK"}, {"type": "uuid", "name": "user_id", "key": "FK"}, {"type": "uuid", "name": "article_id", "key": "FK"}, {"type": "timestamp", "name": "last_read_at", "key": ""}]}, {"id": "0q3Yms4ZXkUl187UHays-906", "kind": "table", "label": "KNOWLEDGE_FEEDBACK", "x": 597.0, "y": 1560.0, "w": 243.0, "h": 279.0, "fill": "#FDF4FF", "stroke": "#E879F9", "rows": [{"type": "uuid", "name": "id", "key": "PK"}, {"type": "uuid", "name": "user_id", "key": "FK"}, {"type": "uuid", "name": "version_id", "key": "FK"}, {"type": "text", "name": "message", "key": ""}, {"type": "varchar", "name": "status", "key": ""}, {"type": "timestamp", "name": "created_at", "key": ""}]}, {"id": "0q3Yms4ZXkUl187UHays-931", "kind": "table", "label": "AI_CONVERSATIONS", "x": 1712.0, "y": 1101.0, "w": 304.0, "h": 239.0, "fill": "#F0FDFA", "stroke": "#2DD4BF", "rows": [{"type": "uuid", "name": "id", "key": "PK"}, {"type": "uuid", "name": "user_id", "key": "FK"}, {"type": "varchar", "name": "language_code", "key": ""}, {"type": "timestamp", "name": "created_at", "key": ""}, {"type": "timestamp", "name": "deleted_by_user_at", "key": ""}]}, {"id": "0q3Yms4ZXkUl187UHays-952", "kind": "table", "label": "AI_MESSAGES", "x": 1792.0, "y": 1560.0, "w": 278.0, "h": 319.0, "fill": "#FFF7ED", "stroke": "#FB923C", "rows": [{"type": "uuid", "name": "id", "key": "PK"}, {"type": "uuid", "name": "conversation_id", "key": "FK"}, {"type": "varchar", "name": "role", "key": ""}, {"type": "text", "name": "content", "key": ""}, {"type": "boolean", "name": "abstained", "key": ""}, {"type": "varchar", "name": "safety_state", "key": ""}, {"type": "timestamp", "name": "created_at", "key": ""}]}, {"id": "0q3Yms4ZXkUl187UHays-981", "kind": "table", "label": "AI_MESSAGE_SOURCES", "x": 1117.0, "y": 1979.0, "w": 248.0, "h": 159.0, "fill": "#ECFEFF", "stroke": "#22D3EE", "rows": [{"type": "uuid", "name": "message_id", "key": "PK,FK"}, {"type": "uuid", "name": "chunk_id", "key": "PK,FK"}, {"type": "numeric", "name": "rrf_score", "key": ""}]}, {"id": "0q3Yms4ZXkUl187UHays-994", "kind": "table", "label": "AI_SAFETY_EVENTS", "x": 1474.0, "y": 1560.0, "w": 278.0, "h": 279.0, "fill": "#F0FDF4", "stroke": "#4ADE80", "rows": [{"type": "uuid", "name": "id", "key": "PK"}, {"type": "uuid", "name": "user_id", "key": "FK"}, {"type": "uuid", "name": "conversation_id", "key": "FK"}, {"type": "varchar", "name": "event_type", "key": ""}, {"type": "text", "name": "trigger_excerpt", "key": ""}, {"type": "timestamp", "name": "created_at", "key": ""}]}], "edges": [{"id": "0q3Yms4ZXkUl187UHays-1019", "source": "0q3Yms4ZXkUl187UHays-663", "target": "0q3Yms4ZXkUl187UHays-701", "label": "groups", "dashed": false, "stroke": "#000000", "points": [[830.0, 404.0], [671.0, 404.0]]}, {"id": "0q3Yms4ZXkUl187UHays-1020", "source": "0q3Yms4ZXkUl187UHays-680", "target": "0q3Yms4ZXkUl187UHays-701", "label": "cited_by", "dashed": false, "stroke": "#000000", "points": [[550.0, 404.0], [594.0, 404.0]]}, {"id": "0q3Yms4ZXkUl187UHays-1021", "source": "0q3Yms4ZXkUl187UHays-701", "target": "0q3Yms4ZXkUl187UHays-726", "label": "has_versions", "dashed": false, "stroke": "#000000", "points": [[610.0, 742.0], [495.0, 742.0]]}, {"id": "0q3Yms4ZXkUl187UHays-1022", "source": "0q3Yms4ZXkUl187UHays-701", "target": "0q3Yms4ZXkUl187UHays-846", "label": "tagged_with", "dashed": false, "stroke": "#000000", "points": [[564.0, 722.0], [217.0, 722.0]]}, {"id": "0q3Yms4ZXkUl187UHays-1023", "source": "0q3Yms4ZXkUl187UHays-837", "target": "0q3Yms4ZXkUl187UHays-846", "label": "applied_to", "dashed": false, "stroke": "#000000", "points": [[132.0, 843.0], [146.0, 843.0]]}, {"id": "0q3Yms4ZXkUl187UHays-1024", "source": "0q3Yms4ZXkUl187UHays-726", "target": "0q3Yms4ZXkUl187UHays-783", "label": "audited_by", "dashed": false, "stroke": "#000000", "points": [[568.0, 1479.0], [1184.0, 1479.0], [1184.0, 1540.0], [1240.0, 1540.0]]}, {"id": "0q3Yms4ZXkUl187UHays-1025", "source": "0q3Yms4ZXkUl187UHays-726", "target": "0q3Yms4ZXkUl187UHays-812", "label": "indexed_into", "dashed": false, "stroke": "#000000", "points": [[422.0, 1479.0], [326.0, 1479.0]]}, {"id": "0q3Yms4ZXkUl187UHays-1026", "source": "0q3Yms4ZXkUl187UHays-726", "target": "0q3Yms4ZXkUl187UHays-906", "label": "receives", "dashed": false, "stroke": "#000000", "points": [[495.0, 1540.0], [681.0, 1540.0]]}, {"id": "0q3Yms4ZXkUl187UHays-1027", "source": "0q3Yms4ZXkUl187UHays-654", "target": "0q3Yms4ZXkUl187UHays-783", "label": "reviews", "dashed": false, "stroke": "#000000", "points": [[1355.0, 762.0], [1420.0, 762.0], [1420.0, 812.0], [1420.0, 1510.0], [1420.0, 1540.0], [1318.0, 1540.0]]}, {"id": "0q3Yms4ZXkUl187UHays-1028", "source": "0q3Yms4ZXkUl187UHays-654", "target": "0q3Yms4ZXkUl187UHays-876", "label": "saves", "dashed": false, "stroke": "#000000", "points": [[1272.0, 742.0], [864.0, 742.0]]}, {"id": "0q3Yms4ZXkUl187UHays-1029", "source": "0q3Yms4ZXkUl187UHays-701", "target": "0q3Yms4ZXkUl187UHays-876", "label": "bookmarked_in", "dashed": false, "stroke": "#000000", "points": [[656.0, 742.0], [783.0, 742.0]]}, {"id": "0q3Yms4ZXkUl187UHays-1030", "source": "0q3Yms4ZXkUl187UHays-654", "target": "0q3Yms4ZXkUl187UHays-889", "label": "reads", "dashed": false, "stroke": "#000000", "points": [[1327.0, 782.0], [1262.0, 782.0]]}, {"id": "0q3Yms4ZXkUl187UHays-1031", "source": "0q3Yms4ZXkUl187UHays-701", "target": "0q3Yms4ZXkUl187UHays-889", "label": "tracked_in", "dashed": false, "stroke": "#000000", "points": [[702.0, 722.0], [1181.0, 722.0]]}, {"id": "0q3Yms4ZXkUl187UHays-1032", "source": "0q3Yms4ZXkUl187UHays-654", "target": "0q3Yms4ZXkUl187UHays-906", "label": "submits", "dashed": false, "stroke": "#000000", "points": [[1300.0, 762.0], [1023.0, 762.0], [1023.0, 812.0], [1022.0, 1510.0], [1022.0, 1540.0], [756.0, 1540.0]]}, {"id": "0q3Yms4ZXkUl187UHays-1033", "source": "0q3Yms4ZXkUl187UHays-654", "target": "0q3Yms4ZXkUl187UHays-931", "label": "starts", "dashed": false, "stroke": "#000000", "points": [[1410.0, 722.0], [1864.0, 722.0]]}, {"id": "0q3Yms4ZXkUl187UHays-1034", "source": "0q3Yms4ZXkUl187UHays-931", "target": "0q3Yms4ZXkUl187UHays-952", "label": "contains", "dashed": false, "stroke": "#000000", "points": [[1912.0, 1479.0], [1931.0, 1479.0]]}, {"id": "0q3Yms4ZXkUl187UHays-1035", "source": "0q3Yms4ZXkUl187UHays-952", "target": "0q3Yms4ZXkUl187UHays-981", "label": "cites", "dashed": false, "stroke": "#000000", "points": [[1931.0, 1959.0], [1279.0, 1959.0]]}, {"id": "0q3Yms4ZXkUl187UHays-1036", "source": "0q3Yms4ZXkUl187UHays-812", "target": "0q3Yms4ZXkUl187UHays-981", "label": "grounds", "dashed": false, "stroke": "#000000", "points": [[326.0, 1959.0], [1203.0, 1959.0]]}, {"id": "0q3Yms4ZXkUl187UHays-1037", "source": "0q3Yms4ZXkUl187UHays-654", "target": "0q3Yms4ZXkUl187UHays-994", "label": "triggers", "dashed": false, "stroke": "#000000", "points": [[1382.0, 742.0], [1595.0, 742.0], [1595.0, 812.0], [1595.0, 1510.0], [1595.0, 1540.0], [1570.0, 1540.0]]}, {"id": "0q3Yms4ZXkUl187UHays-1038", "source": "0q3Yms4ZXkUl187UHays-931", "target": "0q3Yms4ZXkUl187UHays-994", "label": "logs", "dashed": false, "stroke": "#000000", "points": [[1817.0, 1479.0], [1699.0, 1479.0], [1699.0, 1540.0], [1656.0, 1540.0]]}, {"id": "er-packs-versions", "source": "0q3Yms4ZXkUl187UHays-855", "target": "0q3Yms4ZXkUl187UHays-726", "label": "bundles", "dashed": false, "stroke": "#000000", "points": [[355.0, 722.0]]}], "number": "2.2", "navGroup": "Database", "cleanTitle": "Medical Knowledge Hub & AI Assistant \u2014 ER Diagram", "shortDesc": "Defines the 17 tables for bilingual medical articles, versioning, editorial reviews, FTS5/pgvector chunks, offline packs, patient bookmarks, and AI safety events."}, {"category": "Use Case & Sequence", "title": "1. System Use Case Diagram \u2014 Smart Clinic EMR & Medical Knowledge Hub", "type": "usecase", "width": 1460.0, "height": 1140.0, "containers": [{"id": "uc-sys", "label": "Smart Clinic EMR & Medical Knowledge Hub", "x": 265.0, "y": 75.0, "w": 860.0, "h": 1025.0, "fill": "#F8FAFC", "stroke": "#64748B", "dashed": false}], "frames": [], "texts": [], "nodes": [{"id": "uc-act-admin", "kind": "actor", "label": "Administrator", "x": 70.0, "y": 135.0, "w": 48.0, "h": 84.0, "fill": "#EEF2FF", "stroke": "#1E3A8A", "dashed": false}, {"id": "uc-act-recep", "kind": "actor", "label": "Receptionist", "x": 70.0, "y": 385.0, "w": 48.0, "h": 84.0, "fill": "#EEF2FF", "stroke": "#1E3A8A", "dashed": false}, {"id": "uc-act-nurse", "kind": "actor", "label": "Nurse", "x": 70.0, "y": 630.0, "w": 48.0, "h": 84.0, "fill": "#EEF2FF", "stroke": "#1E3A8A", "dashed": false}, {"id": "uc-act-doctor", "kind": "actor", "label": "Doctor", "x": 70.0, "y": 875.0, "w": 48.0, "h": 84.0, "fill": "#EEF2FF", "stroke": "#1E3A8A", "dashed": false}, {"id": "uc-act-patient", "kind": "actor", "label": "Patient", "x": 1270.0, "y": 300.0, "w": 48.0, "h": 84.0, "fill": "#EEF2FF", "stroke": "#1E3A8A", "dashed": false}, {"id": "uc-act-gov", "kind": "actor", "label": "Content Governance\n(Author / Reviewer / Publisher)", "x": 1270.0, "y": 815.0, "w": 48.0, "h": 84.0, "fill": "#EEF2FF", "stroke": "#1E3A8A", "dashed": false}, {"id": "uc-1", "kind": "ellipse", "label": "Manage Users, Roles, Settings\n& Immutable Audit Logs", "x": 310.0, "y": 130.0, "w": 310.0, "h": 80.0, "fill": "#FFFFFF", "stroke": "#475569", "dashed": false}, {"id": "uc-3", "kind": "ellipse", "label": "Review Duplicate Candidates\n& Audited Manual Merge", "x": 310.0, "y": 243.0, "w": 310.0, "h": 80.0, "fill": "#FFFFFF", "stroke": "#475569", "dashed": false}, {"id": "uc-2", "kind": "ellipse", "label": "Register Patients &\nManage Demographics / Allergies", "x": 310.0, "y": 356.0, "w": 310.0, "h": 80.0, "fill": "#FFFFFF", "stroke": "#475569", "dashed": false}, {"id": "uc-4", "kind": "ellipse", "label": "Book / Manage Appointments\n& Clinic Waiting Queue", "x": 310.0, "y": 469.0, "w": 310.0, "h": 80.0, "fill": "#FFFFFF", "stroke": "#475569", "dashed": false}, {"id": "uc-8", "kind": "ellipse", "label": "Manage Medicine Catalog,\nBatches & ACID Dispensing", "x": 310.0, "y": 582.0, "w": 310.0, "h": 80.0, "fill": "#FFFFFF", "stroke": "#475569", "dashed": false}, {"id": "uc-5", "kind": "ellipse", "label": "Record Pre-Consult Vitals\n& Nursing Triage Notes", "x": 310.0, "y": 695.0, "w": 310.0, "h": 80.0, "fill": "#FFFFFF", "stroke": "#475569", "dashed": false}, {"id": "uc-6", "kind": "ellipse", "label": "Conduct / View EMR Encounter,\nSOAP, Diagnosis & Amendments", "x": 310.0, "y": 808.0, "w": 310.0, "h": 80.0, "fill": "#FFFFFF", "stroke": "#475569", "dashed": false}, {"id": "uc-7", "kind": "ellipse", "label": "Create, Authorize & View\nPrescriptions", "x": 310.0, "y": 921.0, "w": 310.0, "h": 80.0, "fill": "#FFFFFF", "stroke": "#475569", "dashed": false}, {"id": "uc-11", "kind": "ellipse", "label": "Ask Safety-Gated AI\nHealth Assistant (RAG)", "x": 770.0, "y": 170.0, "w": 310.0, "h": 86.0, "fill": "#FFFFFF", "stroke": "#475569", "dashed": false}, {"id": "uc-10", "kind": "ellipse", "label": "Browse, Search & Download\nOffline Knowledge Hub (EN/MY)", "x": 770.0, "y": 343.0, "w": 310.0, "h": 86.0, "fill": "#FFFFFF", "stroke": "#475569", "dashed": false}, {"id": "uc-9", "kind": "ellipse", "label": "Join Protected Tele-Health\nConsultation", "x": 770.0, "y": 516.0, "w": 310.0, "h": 86.0, "fill": "#FFFFFF", "stroke": "#475569", "dashed": false}, {"id": "uc-13", "kind": "ellipse", "label": "Offline-First Sync\n(SQLCipher + Transactional Outbox)", "x": 770.0, "y": 689.0, "w": 310.0, "h": 86.0, "fill": "#FFFFFF", "stroke": "#475569", "dashed": false}, {"id": "uc-12", "kind": "ellipse", "label": "Author, Review, Publish &\nWithdraw Knowledge Articles", "x": 770.0, "y": 862.0, "w": 310.0, "h": 86.0, "fill": "#FFFFFF", "stroke": "#475569", "dashed": false}], "edges": [{"id": "uc-e1", "source": "uc-act-admin", "target": "uc-1", "label": "", "dashed": false, "stroke": "#1E3A8A", "points": [[190.0, 160.0], [190.0, 170.0]]}, {"id": "uc-e2", "source": "uc-act-admin", "target": "uc-3", "label": "", "dashed": false, "stroke": "#1E3A8A", "points": [[180.0, 173.0], [180.0, 283.0]]}, {"id": "uc-e3", "source": "uc-act-admin", "target": "uc-2", "label": "", "dashed": false, "stroke": "#1E3A8A", "points": [[170.0, 185.0], [170.0, 380.0]]}, {"id": "uc-e4", "source": "uc-act-admin", "target": "uc-4", "label": "", "dashed": false, "stroke": "#1E3A8A", "points": [[160.0, 198.0], [160.0, 489.0]]}, {"id": "uc-e5", "source": "uc-act-admin", "target": "uc-8", "label": "", "dashed": false, "stroke": "#1E3A8A", "points": [[150.0, 210.0], [150.0, 602.0]]}, {"id": "uc-e6", "source": "uc-act-admin", "target": "uc-10", "label": "", "dashed": false, "stroke": "#1E3A8A", "points": [[205.0, 148.0], [205.0, 110.0], [660.0, 110.0], [660.0, 365.0]]}, {"id": "uc-e7", "source": "uc-act-admin", "target": "uc-12", "label": "Publish/Withdraw", "dashed": true, "stroke": "#1E3A8A", "points": [[215.0, 152.0], [215.0, 100.0], [672.0, 100.0], [672.0, 884.0]]}, {"id": "uc-e8", "source": "uc-act-recep", "target": "uc-2", "label": "", "dashed": false, "stroke": "#0F766E", "points": [[190.0, 406.0], [190.0, 412.0]]}, {"id": "uc-e9", "source": "uc-act-recep", "target": "uc-4", "label": "", "dashed": false, "stroke": "#0F766E", "points": [[190.0, 427.0], [190.0, 509.0]]}, {"id": "uc-e10", "source": "uc-act-recep", "target": "uc-10", "label": "", "dashed": false, "stroke": "#0F766E", "points": [[225.0, 414.0], [225.0, 339.0], [684.0, 339.0], [684.0, 383.0]]}, {"id": "uc-e11", "source": "uc-act-recep", "target": "uc-13", "label": "", "dashed": false, "stroke": "#0F766E", "points": [[225.0, 444.0], [225.0, 452.0], [684.0, 452.0], [684.0, 711.0]]}, {"id": "uc-e12", "source": "uc-act-nurse", "target": "uc-2", "label": "", "dashed": false, "stroke": "#0369A1", "points": [[180.0, 638.0], [180.0, 424.0]]}, {"id": "uc-e13", "source": "uc-act-nurse", "target": "uc-4", "label": "", "dashed": false, "stroke": "#0369A1", "points": [[195.0, 651.0], [195.0, 529.0]]}, {"id": "uc-e14", "source": "uc-act-nurse", "target": "uc-8", "label": "Dispense", "dashed": false, "stroke": "#0369A1", "points": [[210.0, 664.0], [210.0, 622.0]]}, {"id": "uc-e15", "source": "uc-act-nurse", "target": "uc-5", "label": "", "dashed": false, "stroke": "#0369A1", "points": [[210.0, 676.0], [210.0, 735.0]]}, {"id": "uc-e16", "source": "uc-act-nurse", "target": "uc-6", "label": "Triage Notes", "dashed": true, "stroke": "#0369A1", "points": [[195.0, 701.0], [195.0, 828.0]]}, {"id": "uc-e17", "source": "uc-act-nurse", "target": "uc-9", "label": "Readiness", "dashed": true, "stroke": "#0369A1", "points": [[235.0, 685.0], [235.0, 565.0], [696.0, 565.0], [696.0, 559.0]]}, {"id": "uc-e18", "source": "uc-act-nurse", "target": "uc-10", "label": "", "dashed": false, "stroke": "#0369A1", "points": [[245.0, 647.0], [245.0, 560.0], [708.0, 560.0], [708.0, 400.0]]}, {"id": "uc-e19", "source": "uc-act-nurse", "target": "uc-13", "label": "", "dashed": false, "stroke": "#0369A1", "points": [[235.0, 693.0], [235.0, 678.0], [696.0, 678.0], [696.0, 733.0]]}, {"id": "uc-e20", "source": "uc-act-doctor", "target": "uc-2", "label": "", "dashed": false, "stroke": "#7C3AED", "points": [[140.0, 883.0], [140.0, 432.0]]}, {"id": "uc-e21", "source": "uc-act-doctor", "target": "uc-4", "label": "", "dashed": false, "stroke": "#7C3AED", "points": [[155.0, 892.0], [155.0, 541.0]]}, {"id": "uc-e22", "source": "uc-act-doctor", "target": "uc-8", "label": "", "dashed": false, "stroke": "#7C3AED", "points": [[170.0, 900.0], [170.0, 646.0]]}, {"id": "uc-e23", "source": "uc-act-doctor", "target": "uc-5", "label": "", "dashed": false, "stroke": "#7C3AED", "points": [[185.0, 909.0], [185.0, 759.0]]}, {"id": "uc-e24", "source": "uc-act-doctor", "target": "uc-6", "label": "", "dashed": false, "stroke": "#7C3AED", "points": [[205.0, 917.0], [205.0, 856.0]]}, {"id": "uc-e25", "source": "uc-act-doctor", "target": "uc-7", "label": "", "dashed": false, "stroke": "#7C3AED", "points": [[205.0, 942.0], [205.0, 961.0]]}, {"id": "uc-e26", "source": "uc-act-doctor", "target": "uc-9", "label": "", "dashed": false, "stroke": "#7C3AED", "points": [[235.0, 925.0], [235.0, 791.0], [720.0, 791.0], [720.0, 581.0]]}, {"id": "uc-e27", "source": "uc-act-doctor", "target": "uc-10", "label": "", "dashed": false, "stroke": "#7C3AED", "points": [[245.0, 921.0], [245.0, 786.0], [732.0, 786.0], [732.0, 418.0]]}, {"id": "uc-e28", "source": "uc-act-doctor", "target": "uc-13", "label": "", "dashed": false, "stroke": "#7C3AED", "points": [[225.0, 932.0], [225.0, 904.0], [720.0, 904.0], [720.0, 755.0]]}, {"id": "uc-e29", "source": "uc-act-doctor", "target": "uc-12", "label": "Optional Review", "dashed": true, "stroke": "#7C3AED", "points": [[225.0, 951.0], [225.0, 1025.0], [732.0, 1025.0], [732.0, 919.0]]}, {"id": "uc-e30", "source": "uc-act-patient", "target": "uc-11", "label": "", "dashed": false, "stroke": "#059669", "points": [[1190.0, 317.0], [1190.0, 223.0]]}, {"id": "uc-e31", "source": "uc-act-patient", "target": "uc-10", "label": "", "dashed": false, "stroke": "#059669", "points": [[1190.0, 329.0], [1190.0, 393.0]]}, {"id": "uc-e32", "source": "uc-act-patient", "target": "uc-9", "label": "", "dashed": false, "stroke": "#059669", "points": [[1190.0, 342.0], [1190.0, 559.0]]}, {"id": "uc-e33", "source": "uc-act-patient", "target": "uc-4", "label": "Own", "dashed": false, "stroke": "#059669", "points": [[1175.0, 355.0], [1175.0, 471.0], [744.0, 471.0], [744.0, 509.0]]}, {"id": "uc-e34", "source": "uc-act-patient", "target": "uc-2", "label": "Own Profile", "dashed": false, "stroke": "#059669", "points": [[1160.0, 324.0], [1160.0, 298.0], [744.0, 298.0], [744.0, 400.0]]}, {"id": "uc-e35", "source": "uc-act-patient", "target": "uc-6", "label": "View Own", "dashed": true, "stroke": "#059669", "points": [[1205.0, 367.0], [1205.0, 644.0], [752.0, 644.0], [752.0, 848.0]]}, {"id": "uc-e36", "source": "uc-act-patient", "target": "uc-7", "label": "View Own", "dashed": true, "stroke": "#059669", "points": [[1220.0, 376.0], [1220.0, 817.0], [756.0, 817.0], [756.0, 961.0]]}, {"id": "uc-e37", "source": "uc-act-gov", "target": "uc-10", "label": "", "dashed": false, "stroke": "#B45309", "points": [[1235.0, 840.0], [1235.0, 415.0]]}, {"id": "uc-e38", "source": "uc-act-gov", "target": "uc-12", "label": "", "dashed": false, "stroke": "#B45309", "points": [[1235.0, 865.0], [1235.0, 904.0]]}], "number": "3.1", "navGroup": "User Interactions", "cleanTitle": "System Use Case Diagram", "shortDesc": "Maps all 6 system actors (Admin, Receptionist, Nurse, Doctor, Patient, Content Governance) to the 13 core use cases inside the Smart Clinic boundary."}, {"category": "Use Case & Sequence", "title": "2. Offline-First Sync & Conflict Resolution \u2014 Sequence Diagram", "type": "sequence", "width": 1969.0, "height": 1362.0, "containers": [], "frames": [{"id": "Omh43l3M1BjxYgF8KbZt-7", "kind": "umlFrame", "label": "alt", "x": 110.0, "y": 584.0, "w": 1749.0, "h": 406.0}], "texts": [], "nodes": [{"id": "Omh43l3M1BjxYgF8KbZt-2", "kind": "lifeline", "label": "Clinician / Staff", "x": 45.0, "y": 88.0, "w": 150.0, "h": 1234.0, "fill": "#FDF4FF", "stroke": "#E879F9", "dashed": false}, {"id": "Omh43l3M1BjxYgF8KbZt-3", "kind": "lifeline", "label": "Flutter UI / BLoC", "x": 459.0, "y": 88.0, "w": 150.0, "h": 1217.0, "fill": "#F0FDFA", "stroke": "#2DD4BF", "dashed": false}, {"id": "Omh43l3M1BjxYgF8KbZt-4", "kind": "lifeline", "label": "SQLCipher (Local DB)", "x": 887.0, "y": 88.0, "w": 167.0, "h": 1217.0, "fill": "#FFF7ED", "stroke": "#FB923C", "dashed": false}, {"id": "Omh43l3M1BjxYgF8KbZt-5", "kind": "lifeline", "label": "FastAPI (/sync)", "x": 1131.0, "y": 88.0, "w": 150.0, "h": 1217.0, "fill": "#ECFEFF", "stroke": "#22D3EE", "dashed": false}, {"id": "Omh43l3M1BjxYgF8KbZt-6", "kind": "lifeline", "label": "PostgreSQL", "x": 1774.0, "y": 88.0, "w": 150.0, "h": 1217.0, "fill": "#F0FDF4", "stroke": "#4ADE80", "dashed": false}, {"id": "Omh43l3M1BjxYgF8KbZt-14", "kind": "rounded", "label": "Write Entity (UUIDv4) + Insert sync_outbox\n(idempotency_key, request_hash)", "x": 1017.0, "y": 280.0, "w": 275.0, "h": 58.0, "fill": "#FFFFFF", "stroke": "#CBD5E1", "dashed": false}, {"id": "Omh43l3M1BjxYgF8KbZt-31", "kind": "rect", "label": "Connectivity Restored (Bounded Exponential Backoff)", "x": 509.0, "y": 431.0, "w": 722.0, "h": 37.0, "fill": "#fff5ad", "stroke": "#FACC15", "dashed": false}, {"id": "Omh43l3M1BjxYgF8KbZt-8", "kind": "rect", "label": "[Replay (Same Hash) -> 200 already_synced | Mutated Hash or Version Mismatch -> 409 Conflict]", "x": 164.0, "y": 586.0, "w": 1695.0, "h": 16.0, "fill": "none", "stroke": "none", "dashed": false}, {"id": "Omh43l3M1BjxYgF8KbZt-9", "kind": "rect", "label": "", "x": 110.0, "y": 772.0, "w": 1749.0, "h": 1.0, "fill": "#ffffff", "stroke": "#28253D", "dashed": true}, {"id": "Omh43l3M1BjxYgF8KbZt-10", "kind": "rect", "label": "[Valid Change (base_version == server.version)]", "x": 110.0, "y": 774.0, "w": 1749.0, "h": 16.0, "fill": "none", "stroke": "none", "dashed": false}], "edges": [{"id": "Omh43l3M1BjxYgF8KbZt-11", "source": "Omh43l3M1BjxYgF8KbZt-2", "target": "Omh43l3M1BjxYgF8KbZt-3", "label": "Create / Edit Record (Offline)", "dashed": false, "stroke": "#28253D", "points": [[327.0, 207.0]]}, {"id": "Omh43l3M1BjxYgF8KbZt-12", "source": "Omh43l3M1BjxYgF8KbZt-3", "target": "Omh43l3M1BjxYgF8KbZt-4", "label": "BEGIN TRANSACTION", "dashed": false, "stroke": "#28253D", "points": [[752.0, 253.0]]}, {"id": "Omh43l3M1BjxYgF8KbZt-13", "source": "Omh43l3M1BjxYgF8KbZt-4", "target": "Omh43l3M1BjxYgF8KbZt-4", "label": "", "dashed": false, "stroke": "#28253D", "points": [[1006.0, 299.0], [1010.0, 311.0], [1006.0, 323.0]]}, {"id": "Omh43l3M1BjxYgF8KbZt-15", "source": "Omh43l3M1BjxYgF8KbZt-4", "target": "Omh43l3M1BjxYgF8KbZt-3", "label": "COMMIT (Status: PENDING_SYNC)", "dashed": true, "stroke": "#28253D", "points": [[752.0, 375.0]]}, {"id": "Omh43l3M1BjxYgF8KbZt-16", "source": "Omh43l3M1BjxYgF8KbZt-3", "target": "Omh43l3M1BjxYgF8KbZt-2", "label": "Show Pending Sync Badge", "dashed": true, "stroke": "#28253D", "points": [[327.0, 421.0]]}, {"id": "Omh43l3M1BjxYgF8KbZt-17", "source": "Omh43l3M1BjxYgF8KbZt-3", "target": "Omh43l3M1BjxYgF8KbZt-5", "label": "POST /api/v1/sync/push (Batch Outbox Items + JWT)", "dashed": false, "stroke": "#28253D", "points": [[870.0, 514.0]]}, {"id": "Omh43l3M1BjxYgF8KbZt-18", "source": "Omh43l3M1BjxYgF8KbZt-5", "target": "Omh43l3M1BjxYgF8KbZt-6", "label": "Validate RBAC/Ownership, idempotency_key + request_hash & version", "dashed": false, "stroke": "#28253D", "points": [[1528.0, 556.0]]}, {"id": "Omh43l3M1BjxYgF8KbZt-19", "source": "Omh43l3M1BjxYgF8KbZt-6", "target": "Omh43l3M1BjxYgF8KbZt-5", "label": "Conflict / Replay Check Result (No Silent Overwrite)", "dashed": true, "stroke": "#28253D", "points": [[1528.0, 651.0]]}, {"id": "Omh43l3M1BjxYgF8KbZt-20", "source": "Omh43l3M1BjxYgF8KbZt-5", "target": "Omh43l3M1BjxYgF8KbZt-3", "label": "409 Conflict (Snapshot) / 403-422 FAILED_PERMANENT", "dashed": true, "stroke": "#28253D", "points": [[870.0, 697.0]]}, {"id": "Omh43l3M1BjxYgF8KbZt-21", "source": "Omh43l3M1BjxYgF8KbZt-3", "target": "Omh43l3M1BjxYgF8KbZt-2", "label": "Show Conflict Diff UI (Amend / Accept Server)", "dashed": true, "stroke": "#28253D", "points": [[327.0, 743.0]]}, {"id": "Omh43l3M1BjxYgF8KbZt-22", "source": "Omh43l3M1BjxYgF8KbZt-5", "target": "Omh43l3M1BjxYgF8KbZt-6", "label": "Commit Entity, Increment version & Append sync_change_log (change_seq)", "dashed": false, "stroke": "#28253D", "points": [[1528.0, 834.0]]}, {"id": "Omh43l3M1BjxYgF8KbZt-23", "source": "Omh43l3M1BjxYgF8KbZt-6", "target": "Omh43l3M1BjxYgF8KbZt-5", "label": "Success", "dashed": true, "stroke": "#28253D", "points": [[1528.0, 880.0]]}, {"id": "Omh43l3M1BjxYgF8KbZt-24", "source": "Omh43l3M1BjxYgF8KbZt-5", "target": "Omh43l3M1BjxYgF8KbZt-3", "label": "200 OK (Synced)", "dashed": true, "stroke": "#28253D", "points": [[870.0, 926.0]]}, {"id": "Omh43l3M1BjxYgF8KbZt-25", "source": "Omh43l3M1BjxYgF8KbZt-3", "target": "Omh43l3M1BjxYgF8KbZt-4", "label": "Mark Outbox Synced & Update Local Version", "dashed": false, "stroke": "#28253D", "points": [[752.0, 972.0]]}, {"id": "Omh43l3M1BjxYgF8KbZt-26", "source": "Omh43l3M1BjxYgF8KbZt-3", "target": "Omh43l3M1BjxYgF8KbZt-5", "label": "GET /api/v1/sync/pull?cursor=last_seq&limit=100 (Independent Pull Cycle)", "dashed": false, "stroke": "#28253D", "points": [[870.0, 1028.0]]}, {"id": "Omh43l3M1BjxYgF8KbZt-27", "source": "Omh43l3M1BjxYgF8KbZt-5", "target": "Omh43l3M1BjxYgF8KbZt-6", "label": "Fetch Delta & Tombstones WHERE change_seq > cursor", "dashed": false, "stroke": "#28253D", "points": [[1528.0, 1074.0]]}, {"id": "Omh43l3M1BjxYgF8KbZt-28", "source": "Omh43l3M1BjxYgF8KbZt-6", "target": "Omh43l3M1BjxYgF8KbZt-5", "label": "Records + next_cursor + has_more", "dashed": true, "stroke": "#28253D", "points": [[1528.0, 1120.0]]}, {"id": "Omh43l3M1BjxYgF8KbZt-29", "source": "Omh43l3M1BjxYgF8KbZt-5", "target": "Omh43l3M1BjxYgF8KbZt-3", "label": "200 OK (Delta Payload)", "dashed": true, "stroke": "#28253D", "points": [[870.0, 1166.0]]}, {"id": "Omh43l3M1BjxYgF8KbZt-30", "source": "Omh43l3M1BjxYgF8KbZt-3", "target": "Omh43l3M1BjxYgF8KbZt-4", "label": "Apply Updates / Tombstones & Save next_cursor", "dashed": false, "stroke": "#28253D", "points": [[752.0, 1212.0]]}], "number": "3.2", "navGroup": "User Interactions", "cleanTitle": "Offline-First Sync & Conflict Resolution", "shortDesc": "Sequence of offline SQLCipher transactional outbox writes, batch push with idempotency keys, 409 conflict diff resolution, and delta pull by change_seq cursor."}, {"category": "Use Case & Sequence", "title": "3. Prescription Authorization & Stock-Locked Dispensing \u2014 Sequence Diagram", "type": "sequence", "width": 1920.0, "height": 1570.0, "containers": [], "frames": [{"id": "JQte71-OZgd1N_vKfe0f-7", "kind": "umlFrame", "label": "alt", "x": 110.0, "y": 293.0, "w": 622.0, "h": 91.0}, {"id": "JQte71-OZgd1N_vKfe0f-9", "kind": "umlFrame", "label": "alt", "x": 315.0, "y": 813.0, "w": 1495.0, "h": 416.0}], "texts": [], "nodes": [{"id": "JQte71-OZgd1N_vKfe0f-2", "kind": "lifeline", "label": "Doctor", "x": 45.0, "y": 88.0, "w": 150.0, "h": 1442.0, "fill": "#FDF4FF", "stroke": "#E879F9", "dashed": false}, {"id": "JQte71-OZgd1N_vKfe0f-3", "kind": "lifeline", "label": "Nurse / Dispenser", "x": 250.0, "y": 88.0, "w": 150.0, "h": 1442.0, "fill": "#F0FDFA", "stroke": "#2DD4BF", "dashed": false}, {"id": "JQte71-OZgd1N_vKfe0f-4", "kind": "lifeline", "label": "Flutter App", "x": 647.0, "y": 88.0, "w": 150.0, "h": 1425.0, "fill": "#FFF7ED", "stroke": "#FB923C", "dashed": false}, {"id": "JQte71-OZgd1N_vKfe0f-5", "kind": "lifeline", "label": "FastAPI (/prescriptions & /dispensing)", "x": 1008.0, "y": 88.0, "w": 312.0, "h": 1425.0, "fill": "#ECFEFF", "stroke": "#22D3EE", "dashed": false}, {"id": "JQte71-OZgd1N_vKfe0f-6", "kind": "lifeline", "label": "PostgreSQL", "x": 1725.0, "y": 88.0, "w": 150.0, "h": 1425.0, "fill": "#F0FDF4", "stroke": "#4ADE80", "dashed": false}, {"id": "JQte71-OZgd1N_vKfe0f-15", "kind": "rounded", "label": "Cross-Check patient_allergies\nvs medicine.generic_name", "x": 768.0, "y": 238.0, "w": 235.0, "h": 50.0, "fill": "#FFFFFF", "stroke": "#CBD5E1", "dashed": false}, {"id": "s2-noteVoid", "kind": "rect", "label": "Optional: Doctor Voids Dispensed Rx (Audit + Compensating Return)", "x": 106.0, "y": 1258.0, "w": 1070.0, "h": 36.0, "fill": "#fff5ad", "stroke": "#FACC15", "dashed": false}, {"id": "JQte71-OZgd1N_vKfe0f-8", "kind": "rect", "label": "[Potential Allergy Match]", "x": 164.0, "y": 295.0, "w": 568.0, "h": 16.0, "fill": "none", "stroke": "none", "dashed": false}, {"id": "JQte71-OZgd1N_vKfe0f-10", "kind": "rect", "label": "[Sufficient Stock & Non-Expired Batch]", "x": 369.0, "y": 815.0, "w": 1441.0, "h": 16.0, "fill": "none", "stroke": "none", "dashed": false}, {"id": "JQte71-OZgd1N_vKfe0f-11", "kind": "rect", "label": "", "x": 315.0, "y": 1047.0, "w": 1495.0, "h": 1.0, "fill": "#ffffff", "stroke": "#28253D", "dashed": true}, {"id": "JQte71-OZgd1N_vKfe0f-12", "kind": "rect", "label": "[Insufficient Stock or Expired Batch]", "x": 315.0, "y": 1049.0, "w": 1495.0, "h": 16.0, "fill": "none", "stroke": "none", "dashed": false}], "edges": [{"id": "JQte71-OZgd1N_vKfe0f-13", "source": "JQte71-OZgd1N_vKfe0f-2", "target": "JQte71-OZgd1N_vKfe0f-4", "label": "Select Medicine for Encounter", "dashed": false, "stroke": "#28253D", "points": [[421.0, 207.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-14", "source": "JQte71-OZgd1N_vKfe0f-4", "target": "JQte71-OZgd1N_vKfe0f-4", "label": "", "dashed": false, "stroke": "#28253D", "points": [[757.0, 253.0], [761.0, 265.0], [757.0, 277.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-16", "source": "JQte71-OZgd1N_vKfe0f-4", "target": "JQte71-OZgd1N_vKfe0f-2", "label": "Show Allergy Warning Alert (Doctor Verifies)", "dashed": true, "stroke": "#28253D", "points": [[421.0, 374.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-17", "source": "JQte71-OZgd1N_vKfe0f-2", "target": "JQte71-OZgd1N_vKfe0f-4", "label": "Authorize Prescription (AUTHORIZE)", "dashed": false, "stroke": "#28253D", "points": [[421.0, 430.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-18", "source": "JQte71-OZgd1N_vKfe0f-4", "target": "JQte71-OZgd1N_vKfe0f-5", "label": "POST /api/v1/prescriptions/{id}/authorize", "dashed": false, "stroke": "#28253D", "points": [[943.0, 476.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-19", "source": "JQte71-OZgd1N_vKfe0f-5", "target": "JQte71-OZgd1N_vKfe0f-6", "label": "Verify Role == DOCTOR (or Offline DRAFT / PENDING_SYNC) -> AUTHORIZED", "dashed": false, "stroke": "#28253D", "points": [[1482.0, 522.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-20", "source": "JQte71-OZgd1N_vKfe0f-6", "target": "JQte71-OZgd1N_vKfe0f-5", "label": "Saved", "dashed": true, "stroke": "#28253D", "points": [[1482.0, 568.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-21", "source": "JQte71-OZgd1N_vKfe0f-5", "target": "JQte71-OZgd1N_vKfe0f-4", "label": "200 OK (AUTHORIZED)", "dashed": true, "stroke": "#28253D", "points": [[943.0, 614.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-22", "source": "JQte71-OZgd1N_vKfe0f-3", "target": "JQte71-OZgd1N_vKfe0f-4", "label": "Dispense Authorized Prescription", "dashed": false, "stroke": "#28253D", "points": [[524.0, 660.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-23", "source": "JQte71-OZgd1N_vKfe0f-4", "target": "JQte71-OZgd1N_vKfe0f-5", "label": "POST /api/v1/dispensing (prescription_id, items)", "dashed": false, "stroke": "#28253D", "points": [[943.0, 706.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-24", "source": "JQte71-OZgd1N_vKfe0f-5", "target": "JQte71-OZgd1N_vKfe0f-6", "label": "BEGIN ACID TRANSACTION", "dashed": false, "stroke": "#28253D", "points": [[1482.0, 752.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-25", "source": "JQte71-OZgd1N_vKfe0f-5", "target": "JQte71-OZgd1N_vKfe0f-6", "label": "SELECT medicines & medicine_batches FOR UPDATE (UUID Ascending Order)", "dashed": false, "stroke": "#28253D", "points": [[1482.0, 783.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-26", "source": "JQte71-OZgd1N_vKfe0f-5", "target": "JQte71-OZgd1N_vKfe0f-6", "label": "Deduct stock_qty & batch_qty, Insert inventory_transactions (DISPENSE)", "dashed": false, "stroke": "#28253D", "points": [[1482.0, 889.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-27", "source": "JQte71-OZgd1N_vKfe0f-5", "target": "JQte71-OZgd1N_vKfe0f-6", "label": "Update Prescription Status = DISPENSED + Append audit_logs", "dashed": false, "stroke": "#28253D", "points": [[1482.0, 935.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-28", "source": "JQte71-OZgd1N_vKfe0f-5", "target": "JQte71-OZgd1N_vKfe0f-6", "label": "COMMIT", "dashed": false, "stroke": "#28253D", "points": [[1482.0, 981.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-29", "source": "JQte71-OZgd1N_vKfe0f-5", "target": "JQte71-OZgd1N_vKfe0f-4", "label": "200 OK (DISPENSED)", "dashed": true, "stroke": "#28253D", "points": [[943.0, 1027.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-30", "source": "JQte71-OZgd1N_vKfe0f-5", "target": "JQte71-OZgd1N_vKfe0f-6", "label": "ROLLBACK (Zero Stock Deduction) + Flag REJECTED_INSUFFICIENT_STOCK", "dashed": false, "stroke": "#28253D", "points": [[1482.0, 1118.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-31", "source": "JQte71-OZgd1N_vKfe0f-5", "target": "JQte71-OZgd1N_vKfe0f-4", "label": "409 Conflict (REJECTED_INSUFFICIENT_STOCK)", "dashed": true, "stroke": "#28253D", "points": [[943.0, 1164.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-32", "source": "JQte71-OZgd1N_vKfe0f-4", "target": "JQte71-OZgd1N_vKfe0f-3", "label": "Show Rejection Notice (Doctor Must Revise)", "dashed": true, "stroke": "#28253D", "points": [[524.0, 1210.0]]}, {"id": "s2-void1", "source": "JQte71-OZgd1N_vKfe0f-2", "target": "JQte71-OZgd1N_vKfe0f-4", "label": "Void Prescription (Reason)", "dashed": false, "stroke": "#28253D", "points": [[421.0, 1328.0]]}, {"id": "s2-void2", "source": "JQte71-OZgd1N_vKfe0f-4", "target": "JQte71-OZgd1N_vKfe0f-5", "label": "POST /api/v1/prescriptions/{id}/void", "dashed": false, "stroke": "#28253D", "points": [[943.0, 1375.0]]}, {"id": "s2-void3", "source": "JQte71-OZgd1N_vKfe0f-5", "target": "JQte71-OZgd1N_vKfe0f-6", "label": "Insert VOID_RETURN + CANCELLED + audit_logs", "dashed": false, "stroke": "#28253D", "points": [[1482.0, 1422.0]]}, {"id": "s2-void4", "source": "JQte71-OZgd1N_vKfe0f-5", "target": "JQte71-OZgd1N_vKfe0f-4", "label": "200 OK (CANCELLED / Stock Restored)", "dashed": true, "stroke": "#28253D", "points": [[943.0, 1469.0]]}], "number": "3.3", "navGroup": "User Interactions", "cleanTitle": "Prescription Authorization & Stock-Locked Dispensing", "shortDesc": "Sequence of allergy cross-checking, doctor prescription authorization, and PostgreSQL ACID FOR UPDATE stock and batch deduction."}, {"category": "Use Case & Sequence", "title": "4. AI Health Assistant (RAG & Safety Guardrails) \u2014 Sequence Diagram", "type": "sequence", "width": 2237.0, "height": 1586.0, "containers": [], "frames": [{"id": "JQte71-OZgd1N_vKfe0f-40", "kind": "umlFrame", "label": "alt", "x": 90.0, "y": 217.0, "w": 2042.0, "h": 1219.0}, {"id": "JQte71-OZgd1N_vKfe0f-44", "kind": "umlFrame", "label": "alt", "x": 100.0, "y": 445.0, "w": 2022.0, "h": 981.0}, {"id": "JQte71-OZgd1N_vKfe0f-48", "kind": "umlFrame", "label": "alt", "x": 110.0, "y": 974.0, "w": 2002.0, "h": 442.0}], "texts": [], "nodes": [{"id": "JQte71-OZgd1N_vKfe0f-34", "kind": "lifeline", "label": "Patient", "x": 45.0, "y": 88.0, "w": 150.0, "h": 1458.0, "fill": "#FDF4FF", "stroke": "#E879F9", "dashed": false}, {"id": "JQte71-OZgd1N_vKfe0f-35", "kind": "lifeline", "label": "Flutter App", "x": 551.0, "y": 88.0, "w": 150.0, "h": 1441.0, "fill": "#F0FDFA", "stroke": "#2DD4BF", "dashed": false}, {"id": "JQte71-OZgd1N_vKfe0f-36", "kind": "lifeline", "label": "FastAPI (/ai/ask)", "x": 993.0, "y": 88.0, "w": 150.0, "h": 1441.0, "fill": "#FFF7ED", "stroke": "#FB923C", "dashed": false}, {"id": "JQte71-OZgd1N_vKfe0f-37", "kind": "lifeline", "label": "Pre-LLM Red-Flag Classifier", "x": 1424.0, "y": 88.0, "w": 223.0, "h": 1441.0, "fill": "#ECFEFF", "stroke": "#22D3EE", "dashed": false}, {"id": "JQte71-OZgd1N_vKfe0f-38", "kind": "lifeline", "label": "PostgreSQL (pg_trgm + pgvector)", "x": 1697.0, "y": 88.0, "w": 265.0, "h": 1441.0, "fill": "#F0FDF4", "stroke": "#4ADE80", "dashed": false}, {"id": "JQte71-OZgd1N_vKfe0f-39", "kind": "lifeline", "label": "External LLM Provider", "x": 2012.0, "y": 88.0, "w": 180.0, "h": 1441.0, "fill": "#F5F3FF", "stroke": "#A78BFA", "dashed": false}, {"id": "JQte71-OZgd1N_vKfe0f-66", "kind": "rounded", "label": "Pre-Display Citation Validator\n(Verify Chunk IDs & Versions)", "x": 1113.0, "y": 1222.0, "w": 250.0, "h": 50.0, "fill": "#FFFFFF", "stroke": "#CBD5E1", "dashed": false}, {"id": "JQte71-OZgd1N_vKfe0f-41", "kind": "rect", "label": "[Offline]", "x": 144.0, "y": 219.0, "w": 1988.0, "h": 16.0, "fill": "none", "stroke": "none", "dashed": false}, {"id": "JQte71-OZgd1N_vKfe0f-42", "kind": "rect", "label": "", "x": 90.0, "y": 313.0, "w": 2042.0, "h": 1.0, "fill": "#ffffff", "stroke": "#28253D", "dashed": true}, {"id": "JQte71-OZgd1N_vKfe0f-43", "kind": "rect", "label": "[Online]", "x": 90.0, "y": 315.0, "w": 2042.0, "h": 16.0, "fill": "none", "stroke": "none", "dashed": false}, {"id": "JQte71-OZgd1N_vKfe0f-45", "kind": "rect", "label": "[Red-Flag Emergency Detected]", "x": 154.0, "y": 447.0, "w": 1968.0, "h": 16.0, "fill": "none", "stroke": "none", "dashed": false}, {"id": "JQte71-OZgd1N_vKfe0f-46", "kind": "rect", "label": "", "x": 100.0, "y": 824.0, "w": 2022.0, "h": 1.0, "fill": "#ffffff", "stroke": "#28253D", "dashed": true}, {"id": "JQte71-OZgd1N_vKfe0f-47", "kind": "rect", "label": "[Safe Educational Query]", "x": 100.0, "y": 826.0, "w": 2022.0, "h": 16.0, "fill": "none", "stroke": "none", "dashed": false}, {"id": "s3-inj-div", "kind": "rect", "label": "", "x": 100.0, "y": 685.0, "w": 2022.0, "h": 1.0, "fill": "#ffffff", "stroke": "#28253D", "dashed": true}, {"id": "s3-inj-lbl", "kind": "rect", "label": "[Prompt Injection / Clinical Dosing Request Detected]", "x": 100.0, "y": 689.0, "w": 2022.0, "h": 16.0, "fill": "none", "stroke": "none", "dashed": false}, {"id": "JQte71-OZgd1N_vKfe0f-49", "kind": "rect", "label": "[Score < MIN_GROUNDING_THRESHOLD]", "x": 164.0, "y": 976.0, "w": 1948.0, "h": 16.0, "fill": "none", "stroke": "none", "dashed": false}, {"id": "JQte71-OZgd1N_vKfe0f-50", "kind": "rect", "label": "", "x": 110.0, "y": 1070.0, "w": 2002.0, "h": 1.0, "fill": "#ffffff", "stroke": "#28253D", "dashed": true}, {"id": "JQte71-OZgd1N_vKfe0f-51", "kind": "rect", "label": "[Grounded Context Found]", "x": 110.0, "y": 1072.0, "w": 2002.0, "h": 16.0, "fill": "none", "stroke": "none", "dashed": false}], "edges": [{"id": "JQte71-OZgd1N_vKfe0f-52", "source": "JQte71-OZgd1N_vKfe0f-34", "target": "JQte71-OZgd1N_vKfe0f-35", "label": "Ask Health Question (EN / MY)", "dashed": false, "stroke": "#28253D", "points": [[373.0, 207.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-53", "source": "JQte71-OZgd1N_vKfe0f-35", "target": "JQte71-OZgd1N_vKfe0f-34", "label": "Unavailable Offline -> Fallback to FTS5 Knowledge Search", "dashed": true, "stroke": "#28253D", "points": [[373.0, 298.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-54", "source": "JQte71-OZgd1N_vKfe0f-35", "target": "JQte71-OZgd1N_vKfe0f-36", "label": "POST /api/v1/ai/ask (Prompt + JWT)", "dashed": false, "stroke": "#28253D", "points": [[847.0, 389.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-55", "source": "JQte71-OZgd1N_vKfe0f-36", "target": "JQte71-OZgd1N_vKfe0f-37", "label": "Check EN/MY Red-Flag Symptoms & Prompt Injection", "dashed": false, "stroke": "#28253D", "points": [[1302.0, 435.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-56", "source": "JQte71-OZgd1N_vKfe0f-37", "target": "JQte71-OZgd1N_vKfe0f-38", "label": "Log ai_safety_events", "dashed": false, "stroke": "#28253D", "points": [[1683.0, 526.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-57", "source": "JQte71-OZgd1N_vKfe0f-37", "target": "JQte71-OZgd1N_vKfe0f-36", "label": "Emergency Triggered", "dashed": true, "stroke": "#28253D", "points": [[1302.0, 572.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-58", "source": "JQte71-OZgd1N_vKfe0f-36", "target": "JQte71-OZgd1N_vKfe0f-35", "label": "Urgent-Care & Local Emergency Hotline Notice", "dashed": true, "stroke": "#28253D", "points": [[847.0, 618.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-59", "source": "JQte71-OZgd1N_vKfe0f-35", "target": "JQte71-OZgd1N_vKfe0f-34", "label": "Display Red-Flag Emergency Banner", "dashed": true, "stroke": "#28253D", "points": [[373.0, 664.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-60", "source": "JQte71-OZgd1N_vKfe0f-36", "target": "JQte71-OZgd1N_vKfe0f-38", "label": "Hybrid Search (pg_trgm + pgvector + RRF Top-5)\nONLY status='PUBLISHED' & withdrawn_at IS NULL (EMR Isolated)", "dashed": false, "stroke": "#28253D", "points": [[1449.0, 918.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-61", "source": "JQte71-OZgd1N_vKfe0f-38", "target": "JQte71-OZgd1N_vKfe0f-36", "label": "Ranked Chunks + Relevance Scores", "dashed": true, "stroke": "#28253D", "points": [[1449.0, 964.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-62", "source": "JQte71-OZgd1N_vKfe0f-36", "target": "JQte71-OZgd1N_vKfe0f-35", "label": "Abstain (No Reliable Source -> Consult Clinician)", "dashed": true, "stroke": "#28253D", "points": [[847.0, 1055.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-63", "source": "JQte71-OZgd1N_vKfe0f-36", "target": "JQte71-OZgd1N_vKfe0f-39", "label": "Generate Answer Strictly From Retrieved Chunks", "dashed": false, "stroke": "#28253D", "points": [[1585.0, 1146.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-64", "source": "JQte71-OZgd1N_vKfe0f-39", "target": "JQte71-OZgd1N_vKfe0f-36", "label": "Draft Answer + Citations", "dashed": true, "stroke": "#28253D", "points": [[1585.0, 1192.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-65", "source": "JQte71-OZgd1N_vKfe0f-36", "target": "JQte71-OZgd1N_vKfe0f-36", "label": "", "dashed": false, "stroke": "#28253D", "points": [[1103.0, 1238.0], [1107.0, 1250.0], [1103.0, 1262.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-67", "source": "JQte71-OZgd1N_vKfe0f-36", "target": "JQte71-OZgd1N_vKfe0f-38", "label": "Save ai_messages & ai_message_sources", "dashed": false, "stroke": "#28253D", "points": [[1449.0, 1314.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-68", "source": "JQte71-OZgd1N_vKfe0f-36", "target": "JQte71-OZgd1N_vKfe0f-35", "label": "200 OK (Answer + Verified Citations + Disclaimer)", "dashed": true, "stroke": "#28253D", "points": [[847.0, 1360.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-69", "source": "JQte71-OZgd1N_vKfe0f-35", "target": "JQte71-OZgd1N_vKfe0f-34", "label": "Display Grounded Answer & Source Cards", "dashed": true, "stroke": "#28253D", "points": [[373.0, 1406.0]]}, {"id": "s3-inj1", "source": "JQte71-OZgd1N_vKfe0f-37", "target": "JQte71-OZgd1N_vKfe0f-38", "label": "Log ai_safety_events (Zero EMR Query)", "dashed": false, "stroke": "#28253D", "points": [[1683.0, 737.0]]}, {"id": "s3-inj2", "source": "JQte71-OZgd1N_vKfe0f-36", "target": "JQte71-OZgd1N_vKfe0f-35", "label": "403 / Safe Policy Refusal (No Diagnosis / Dosing)", "dashed": true, "stroke": "#28253D", "points": [[847.0, 783.0]]}, {"id": "s3-inj3", "source": "JQte71-OZgd1N_vKfe0f-35", "target": "JQte71-OZgd1N_vKfe0f-34", "label": "Display Refusal + Advise Clinician", "dashed": true, "stroke": "#28253D", "points": [[373.0, 815.0]]}], "number": "3.4", "navGroup": "User Interactions", "cleanTitle": "AI Health Assistant (RAG & Safety Guardrails)", "shortDesc": "Sequence of offline FTS5 fallback, pre-LLM EN/MY red-flag & prompt-injection classification, hybrid pg_trgm + pgvector search, and strict citation validation."}, {"category": "Use Case & Sequence", "title": "5. Authentication, Token Rotation, Logout & 72h Offline TTL \u2014 Sequence Diagram", "type": "sequence", "width": 1741.0, "height": 1718.0, "containers": [], "frames": [{"id": "JQte71-OZgd1N_vKfe0f-75", "kind": "umlFrame", "label": "alt", "x": 337.0, "y": 309.0, "w": 1295.0, "h": 398.0}, {"id": "JQte71-OZgd1N_vKfe0f-79", "kind": "umlFrame", "label": "alt", "x": 532.0, "y": 856.0, "w": 1099.0, "h": 274.0}], "texts": [], "nodes": [{"id": "JQte71-OZgd1N_vKfe0f-71", "kind": "lifeline", "label": "User (Staff / Patient)", "x": 45.0, "y": 88.0, "w": 174.0, "h": 1590.0, "fill": "#FDF4FF", "stroke": "#E879F9", "dashed": false}, {"id": "JQte71-OZgd1N_vKfe0f-72", "kind": "lifeline", "label": "Flutter App + Secure Storage", "x": 425.0, "y": 88.0, "w": 234.0, "h": 1573.0, "fill": "#F0FDFA", "stroke": "#2DD4BF", "dashed": false}, {"id": "JQte71-OZgd1N_vKfe0f-73", "kind": "lifeline", "label": "FastAPI (/auth)", "x": 994.0, "y": 88.0, "w": 150.0, "h": 1573.0, "fill": "#FFF7ED", "stroke": "#FB923C", "dashed": false}, {"id": "JQte71-OZgd1N_vKfe0f-74", "kind": "lifeline", "label": "PostgreSQL", "x": 1546.0, "y": 88.0, "w": 150.0, "h": 1573.0, "fill": "#ECFEFF", "stroke": "#22D3EE", "dashed": false}, {"id": "JQte71-OZgd1N_vKfe0f-91", "kind": "rounded", "label": "Store Tokens & SQLCipher Key in secure storage\nSet session_expires_at = now + 72h", "x": 586.0, "y": 608.0, "w": 330.0, "h": 52.0, "fill": "#FFFFFF", "stroke": "#CBD5E1", "dashed": false}, {"id": "JQte71-OZgd1N_vKfe0f-100", "kind": "rounded", "label": "Check now > session_expires_at (72h TTL)", "x": 586.0, "y": 1248.0, "w": 265.0, "h": 42.0, "fill": "#FFFFFF", "stroke": "#CBD5E1", "dashed": false}, {"id": "JQte71-OZgd1N_vKfe0f-102", "kind": "rect", "label": "Access Token Expires (Online)", "x": 517.0, "y": 717.0, "w": 577.0, "h": 37.0, "fill": "#fff5ad", "stroke": "#FACC15", "dashed": false}, {"id": "JQte71-OZgd1N_vKfe0f-103", "kind": "rect", "label": "Offline Session > 72 Hours", "x": 107.0, "y": 1140.0, "w": 460.0, "h": 37.0, "fill": "#fff5ad", "stroke": "#FACC15", "dashed": false}, {"id": "s4-noteLogout", "kind": "rect", "label": "Explicit Logout (Token Family Revocation + Cache Clear)", "x": 107.0, "y": 1394.0, "w": 980.0, "h": 36.0, "fill": "#fff5ad", "stroke": "#FACC15", "dashed": false}, {"id": "JQte71-OZgd1N_vKfe0f-76", "kind": "rect", "label": "[Invalid Credentials or Inactive Account]", "x": 391.0, "y": 311.0, "w": 1241.0, "h": 16.0, "fill": "none", "stroke": "none", "dashed": false}, {"id": "JQte71-OZgd1N_vKfe0f-77", "kind": "rect", "label": "", "x": 337.0, "y": 451.0, "w": 1295.0, "h": 1.0, "fill": "#ffffff", "stroke": "#28253D", "dashed": true}, {"id": "JQte71-OZgd1N_vKfe0f-78", "kind": "rect", "label": "[Valid Credentials]", "x": 337.0, "y": 453.0, "w": 1295.0, "h": 16.0, "fill": "none", "stroke": "none", "dashed": false}, {"id": "JQte71-OZgd1N_vKfe0f-80", "kind": "rect", "label": "[Token Already Revoked (Replay Attack)]", "x": 586.0, "y": 858.0, "w": 1045.0, "h": 16.0, "fill": "none", "stroke": "none", "dashed": false}, {"id": "JQte71-OZgd1N_vKfe0f-81", "kind": "rect", "label": "", "x": 532.0, "y": 998.0, "w": 1099.0, "h": 1.0, "fill": "#ffffff", "stroke": "#28253D", "dashed": true}, {"id": "JQte71-OZgd1N_vKfe0f-82", "kind": "rect", "label": "[Valid Refresh Token]", "x": 532.0, "y": 1000.0, "w": 1099.0, "h": 16.0, "fill": "none", "stroke": "none", "dashed": false}], "edges": [{"id": "JQte71-OZgd1N_vKfe0f-83", "source": "JQte71-OZgd1N_vKfe0f-71", "target": "JQte71-OZgd1N_vKfe0f-72", "label": "Enter Email & Password", "dashed": false, "stroke": "#28253D", "points": [[337.0, 207.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-84", "source": "JQte71-OZgd1N_vKfe0f-72", "target": "JQte71-OZgd1N_vKfe0f-73", "label": "POST /api/v1/auth/login", "dashed": false, "stroke": "#28253D", "points": [[806.0, 253.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-85", "source": "JQte71-OZgd1N_vKfe0f-73", "target": "JQte71-OZgd1N_vKfe0f-74", "label": "Check Rate Limit (10 fails / 5 min) & Verify Argon2id Hash", "dashed": false, "stroke": "#28253D", "points": [[1345.0, 299.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-86", "source": "JQte71-OZgd1N_vKfe0f-73", "target": "JQte71-OZgd1N_vKfe0f-74", "label": "Log Failed Attempt in audit_logs", "dashed": false, "stroke": "#28253D", "points": [[1345.0, 390.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-87", "source": "JQte71-OZgd1N_vKfe0f-73", "target": "JQte71-OZgd1N_vKfe0f-72", "label": "401 Unauthorized / 403 Forbidden / 429 Too Many Requests", "dashed": true, "stroke": "#28253D", "points": [[806.0, 436.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-88", "source": "JQte71-OZgd1N_vKfe0f-73", "target": "JQte71-OZgd1N_vKfe0f-74", "label": "Create refresh_tokens (jti, token_family_id) + Log audit_logs", "dashed": false, "stroke": "#28253D", "points": [[1345.0, 527.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-89", "source": "JQte71-OZgd1N_vKfe0f-73", "target": "JQte71-OZgd1N_vKfe0f-72", "label": "Access Token (15-30m) + Refresh Token (7d)", "dashed": true, "stroke": "#28253D", "points": [[806.0, 573.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-90", "source": "JQte71-OZgd1N_vKfe0f-72", "target": "JQte71-OZgd1N_vKfe0f-72", "label": "", "dashed": false, "stroke": "#28253D", "points": [[577.0, 637.0], [581.0, 649.0], [577.0, 661.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-92", "source": "JQte71-OZgd1N_vKfe0f-72", "target": "JQte71-OZgd1N_vKfe0f-73", "label": "POST /api/v1/auth/refresh (Old Refresh Token)", "dashed": false, "stroke": "#28253D", "points": [[806.0, 800.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-93", "source": "JQte71-OZgd1N_vKfe0f-73", "target": "JQte71-OZgd1N_vKfe0f-74", "label": "Check refresh_tokens.revoked_at", "dashed": false, "stroke": "#28253D", "points": [[1345.0, 846.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-94", "source": "JQte71-OZgd1N_vKfe0f-73", "target": "JQte71-OZgd1N_vKfe0f-74", "label": "Revoke Entire token_family_id + Log Security Event", "dashed": false, "stroke": "#28253D", "points": [[1345.0, 937.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-95", "source": "JQte71-OZgd1N_vKfe0f-73", "target": "JQte71-OZgd1N_vKfe0f-72", "label": "401 Unauthorized (Force Re-Login)", "dashed": true, "stroke": "#28253D", "points": [[806.0, 983.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-96", "source": "JQte71-OZgd1N_vKfe0f-73", "target": "JQte71-OZgd1N_vKfe0f-74", "label": "Revoke Old Token & Issue New Rotating Refresh + Access Token", "dashed": false, "stroke": "#28253D", "points": [[1345.0, 1074.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-97", "source": "JQte71-OZgd1N_vKfe0f-73", "target": "JQte71-OZgd1N_vKfe0f-72", "label": "200 OK (New Token Pair)", "dashed": true, "stroke": "#28253D", "points": [[806.0, 1120.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-98", "source": "JQte71-OZgd1N_vKfe0f-71", "target": "JQte71-OZgd1N_vKfe0f-72", "label": "Open Clinical Screen Offline", "dashed": false, "stroke": "#28253D", "points": [[337.0, 1223.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-99", "source": "JQte71-OZgd1N_vKfe0f-72", "target": "JQte71-OZgd1N_vKfe0f-72", "label": "", "dashed": false, "stroke": "#28253D", "points": [[577.0, 1269.0], [581.0, 1281.0], [577.0, 1293.0]]}, {"id": "JQte71-OZgd1N_vKfe0f-101", "source": "JQte71-OZgd1N_vKfe0f-72", "target": "JQte71-OZgd1N_vKfe0f-71", "label": "Lock Clinical Views & Require Online Re-Login", "dashed": true, "stroke": "#28253D", "points": [[337.0, 1345.0]]}, {"id": "s4-lo1", "source": "JQte71-OZgd1N_vKfe0f-71", "target": "JQte71-OZgd1N_vKfe0f-72", "label": "Tap Logout", "dashed": false, "stroke": "#28253D", "points": [[337.0, 1464.0]]}, {"id": "s4-lo2", "source": "JQte71-OZgd1N_vKfe0f-72", "target": "JQte71-OZgd1N_vKfe0f-73", "label": "POST /api/v1/auth/logout", "dashed": false, "stroke": "#28253D", "points": [[805.5, 1508.0]]}, {"id": "s4-lo3", "source": "JQte71-OZgd1N_vKfe0f-73", "target": "JQte71-OZgd1N_vKfe0f-74", "label": "Revoke token_family_id + Log audit_logs", "dashed": false, "stroke": "#28253D", "points": [[1345.0, 1552.0]]}, {"id": "s4-lo4", "source": "JQte71-OZgd1N_vKfe0f-73", "target": "JQte71-OZgd1N_vKfe0f-72", "label": "200 OK -> Wipe Tokens & Local Clinical Cache", "dashed": true, "stroke": "#28253D", "points": [[805.5, 1596.0]]}], "number": "3.5", "navGroup": "User Interactions", "cleanTitle": "Auth, Token Rotation, Logout & 72h Offline TTL", "shortDesc": "Sequence of Argon2id login with rate limiting, rotating refresh token family replay detection, 72-hour offline session TTL enforcement, and secure logout."}, {"category": "UI & State Machine", "title": "1. UI Navigation Flow Diagram", "type": "flowchart", "width": 1860.0, "height": 1340.0, "containers": [{"id": "IzoZZ9_NsRfzlgkP8lQA-2", "label": "Public Educational Domain (Distinct Visual Theme)", "x": 980.0, "y": 950.0, "w": 760.0, "h": 360.0, "fill": "#F0FDFA", "stroke": "#2DD4BF", "dashed": false}, {"id": "IzoZZ9_NsRfzlgkP8lQA-8", "label": "Private Clinical Domain (Clinical Theme + Persistent SyncStatusBar)", "x": 980.0, "y": 80.0, "w": 760.0, "h": 830.0, "fill": "#FDF4FF", "stroke": "#E879F9", "dashed": false}], "frames": [], "texts": [], "nodes": [{"id": "IzoZZ9_NsRfzlgkP8lQA-9", "kind": "diamond", "label": "Role-Based\nRouter", "x": 720.0, "y": 480.0, "w": 160.0, "h": 160.0, "fill": "#FEF3C7", "stroke": "#D97706", "dashed": false}, {"id": "IzoZZ9_NsRfzlgkP8lQA-25", "kind": "rounded", "label": "Splash & Session Check\n(SQLCipher Key / 72h TTL)", "x": 40.0, "y": 506.0, "w": 200.0, "h": 96.0, "fill": "#1e3a8a", "stroke": "#1e40af", "dashed": false}, {"id": "IzoZZ9_NsRfzlgkP8lQA-26", "kind": "diamond", "label": "Valid Session?", "x": 290.0, "y": 480.0, "w": 160.0, "h": 160.0, "fill": "#ffffff", "stroke": "#28253D", "dashed": false}, {"id": "IzoZZ9_NsRfzlgkP8lQA-27", "kind": "rect", "label": "Login / Patient Register Screen", "x": 500.0, "y": 340.0, "w": 190.0, "h": 72.0, "fill": "#1e3a8a", "stroke": "#1e40af", "dashed": false}, {"id": "IzoZZ9_NsRfzlgkP8lQA-3", "kind": "rect", "label": "Patient Portal\nOwn Profile \u2022 Own EMR/Rx\nBook/Cancel Appt \u2022 Tele-Health URL", "x": 1010.0, "y": 1045.0, "w": 250.0, "h": 145.0, "fill": "#eff6ff", "stroke": "#2563eb", "dashed": false}, {"id": "IzoZZ9_NsRfzlgkP8lQA-4", "kind": "rect", "label": "Medical Knowledge Hub (EN/MY)\n8 Categories \u2022 Search (FTS5/pg_trgm)\nOffline Packs \u2022 Bookmarks \u2022 Feedback", "x": 1340.0, "y": 1000.0, "w": 365.0, "h": 135.0, "fill": "#eff6ff", "stroke": "#2563eb", "dashed": false}, {"id": "IzoZZ9_NsRfzlgkP8lQA-5", "kind": "rect", "label": "AI Health Assistant\nRed-Flag Banner \u2022 Citations\nDisclaimer \u2022 Offline Fallback", "x": 1340.0, "y": 1155.0, "w": 365.0, "h": 120.0, "fill": "#eff6ff", "stroke": "#2563eb", "dashed": false}, {"id": "IzoZZ9_NsRfzlgkP8lQA-10", "kind": "rect", "label": "Admin Dashboard\nUsers \u2022 Settings \u2022 Catalog\nDuplicates \u2022 Governance \u2022 Audit", "x": 1010.0, "y": 245.0, "w": 250.0, "h": 115.0, "fill": "#f0fdfa", "stroke": "#0f766e", "dashed": false}, {"id": "IzoZZ9_NsRfzlgkP8lQA-11", "kind": "rect", "label": "Doctor Dashboard\nQueue \u2022 Tele-Health \u2022 Conflict UI", "x": 1010.0, "y": 395.0, "w": 250.0, "h": 105.0, "fill": "#f0fdfa", "stroke": "#0f766e", "dashed": false}, {"id": "IzoZZ9_NsRfzlgkP8lQA-12", "kind": "rect", "label": "Patient Header + Allergy Banner\nEncounter \u2022 Vitals/BMI \u2022 SOAP\nAmendments \u2022 Create/Authorize Rx", "x": 1340.0, "y": 380.0, "w": 365.0, "h": 135.0, "fill": "#f0fdfa", "stroke": "#0f766e", "dashed": false}, {"id": "IzoZZ9_NsRfzlgkP8lQA-13", "kind": "rect", "label": "Nurse Dashboard\nQueue Check-in \u2022 Patient Intake", "x": 1010.0, "y": 545.0, "w": 250.0, "h": 95.0, "fill": "#f0fdfa", "stroke": "#0f766e", "dashed": false}, {"id": "IzoZZ9_NsRfzlgkP8lQA-14", "kind": "rect", "label": "Pre-Consult Vitals & Triage Notes\nDispensing Support (Read-Only Rx)", "x": 1340.0, "y": 540.0, "w": 365.0, "h": 105.0, "fill": "#f0fdfa", "stroke": "#0f766e", "dashed": false}, {"id": "IzoZZ9_NsRfzlgkP8lQA-15", "kind": "rect", "label": "Front Desk Dashboard\nPatient Register/Search (Duplicate Guard)\nAppointments \u2022 Queue \u2022 Catalog (RO)", "x": 1010.0, "y": 680.0, "w": 250.0, "h": 145.0, "fill": "#f0fdfa", "stroke": "#0f766e", "dashed": false}, {"id": "IzoZZ9_NsRfzlgkP8lQA-16", "kind": "rect", "label": "Global Sync Status Bar\n(Online/Offline \u2022 Pending Count)", "x": 1010.0, "y": 125.0, "w": 210.0, "h": 86.0, "fill": "#fef3c7", "stroke": "#d97706", "dashed": false}, {"id": "IzoZZ9_NsRfzlgkP8lQA-17", "kind": "rect", "label": "Sync Conflict Diff UI\n(Keep Local / Accept Server)", "x": 1290.0, "y": 125.0, "w": 220.0, "h": 86.0, "fill": "#fef3c7", "stroke": "#d97706", "dashed": false}], "edges": [{"id": "IzoZZ9_NsRfzlgkP8lQA-28", "source": "IzoZZ9_NsRfzlgkP8lQA-25", "target": "IzoZZ9_NsRfzlgkP8lQA-26", "label": "", "dashed": false, "stroke": "#000000", "points": []}, {"id": "IzoZZ9_NsRfzlgkP8lQA-29", "source": "IzoZZ9_NsRfzlgkP8lQA-26", "target": "IzoZZ9_NsRfzlgkP8lQA-27", "label": "No / Expired", "dashed": false, "stroke": "#000000", "points": []}, {"id": "IzoZZ9_NsRfzlgkP8lQA-30", "source": "IzoZZ9_NsRfzlgkP8lQA-27", "target": "IzoZZ9_NsRfzlgkP8lQA-9", "label": "", "dashed": false, "stroke": "#000000", "points": []}, {"id": "IzoZZ9_NsRfzlgkP8lQA-31", "source": "IzoZZ9_NsRfzlgkP8lQA-26", "target": "IzoZZ9_NsRfzlgkP8lQA-9", "label": "Yes", "dashed": false, "stroke": "#000000", "points": []}, {"id": "IzoZZ9_NsRfzlgkP8lQA-32", "source": "IzoZZ9_NsRfzlgkP8lQA-9", "target": "IzoZZ9_NsRfzlgkP8lQA-3", "label": "PATIENT", "dashed": false, "stroke": "#000000", "points": []}, {"id": "IzoZZ9_NsRfzlgkP8lQA-33", "source": "IzoZZ9_NsRfzlgkP8lQA-10", "target": "IzoZZ9_NsRfzlgkP8lQA-4", "label": "Browse", "dashed": true, "stroke": "#000000", "points": [[920.0, 328.0], [920.0, 922.0], [1280.0, 922.0], [1280.0, 1040.0]]}, {"id": "IzoZZ9_NsRfzlgkP8lQA-34", "source": "IzoZZ9_NsRfzlgkP8lQA-11", "target": "IzoZZ9_NsRfzlgkP8lQA-4", "label": "Browse / Review", "dashed": true, "stroke": "#000000", "points": [[932.0, 471.0], [932.0, 928.0], [1292.0, 928.0], [1292.0, 1058.0]]}, {"id": "IzoZZ9_NsRfzlgkP8lQA-35", "source": "IzoZZ9_NsRfzlgkP8lQA-13", "target": "IzoZZ9_NsRfzlgkP8lQA-4", "label": "Browse", "dashed": true, "stroke": "#000000", "points": [[944.0, 613.0], [944.0, 934.0], [1304.0, 934.0], [1304.0, 1076.0]]}, {"id": "IzoZZ9_NsRfzlgkP8lQA-36", "source": "IzoZZ9_NsRfzlgkP8lQA-15", "target": "IzoZZ9_NsRfzlgkP8lQA-4", "label": "Browse", "dashed": true, "stroke": "#000000", "points": [[956.0, 784.0], [956.0, 940.0], [1316.0, 940.0], [1316.0, 1094.0]]}, {"id": "IzoZZ9_NsRfzlgkP8lQA-6", "source": "IzoZZ9_NsRfzlgkP8lQA-3", "target": "IzoZZ9_NsRfzlgkP8lQA-4", "label": "", "dashed": false, "stroke": "#000000", "points": []}, {"id": "IzoZZ9_NsRfzlgkP8lQA-7", "source": "IzoZZ9_NsRfzlgkP8lQA-3", "target": "IzoZZ9_NsRfzlgkP8lQA-5", "label": "", "dashed": false, "stroke": "#000000", "points": []}, {"id": "IzoZZ9_NsRfzlgkP8lQA-18", "source": "IzoZZ9_NsRfzlgkP8lQA-9", "target": "IzoZZ9_NsRfzlgkP8lQA-10", "label": "ADMIN", "dashed": false, "stroke": "#000000", "points": []}, {"id": "IzoZZ9_NsRfzlgkP8lQA-19", "source": "IzoZZ9_NsRfzlgkP8lQA-9", "target": "IzoZZ9_NsRfzlgkP8lQA-11", "label": "DOCTOR", "dashed": false, "stroke": "#000000", "points": []}, {"id": "IzoZZ9_NsRfzlgkP8lQA-20", "source": "IzoZZ9_NsRfzlgkP8lQA-11", "target": "IzoZZ9_NsRfzlgkP8lQA-12", "label": "", "dashed": false, "stroke": "#000000", "points": []}, {"id": "IzoZZ9_NsRfzlgkP8lQA-21", "source": "IzoZZ9_NsRfzlgkP8lQA-9", "target": "IzoZZ9_NsRfzlgkP8lQA-13", "label": "NURSE", "dashed": false, "stroke": "#000000", "points": []}, {"id": "IzoZZ9_NsRfzlgkP8lQA-22", "source": "IzoZZ9_NsRfzlgkP8lQA-13", "target": "IzoZZ9_NsRfzlgkP8lQA-14", "label": "", "dashed": false, "stroke": "#000000", "points": []}, {"id": "IzoZZ9_NsRfzlgkP8lQA-23", "source": "IzoZZ9_NsRfzlgkP8lQA-9", "target": "IzoZZ9_NsRfzlgkP8lQA-15", "label": "RECEPTIONIST", "dashed": false, "stroke": "#000000", "points": []}, {"id": "IzoZZ9_NsRfzlgkP8lQA-24", "source": "IzoZZ9_NsRfzlgkP8lQA-16", "target": "IzoZZ9_NsRfzlgkP8lQA-17", "label": "", "dashed": false, "stroke": "#000000", "points": []}], "number": "4.1", "navGroup": "Workflows", "cleanTitle": "UI Navigation Flow Diagram", "shortDesc": "Maps screen transitions from Splash/72h TTL check and Role-Based Router to the Private Clinical Domain, Public Educational Domain, and Sync Conflict Diff UI."}, {"category": "UI & State Machine", "title": "2. Prescription State Machine Diagram", "type": "state", "width": 929.0, "height": 927.0, "containers": [], "frames": [], "texts": [], "nodes": [{"id": "IzoZZ9_NsRfzlgkP8lQA-38", "kind": "state_dot", "label": "", "x": 631.0, "y": 92.0, "w": 14.0, "h": 14.0, "fill": "#000000", "stroke": "#28253D", "dashed": false}, {"id": "IzoZZ9_NsRfzlgkP8lQA-39", "kind": "rounded", "label": "DRAFT", "x": 570.0, "y": 207.0, "w": 136.0, "h": 37.0, "fill": "#ffffff", "stroke": "#28253D", "dashed": false}, {"id": "IzoZZ9_NsRfzlgkP8lQA-40", "kind": "rounded", "label": "PENDING_SYNC", "x": 544.0, "y": 365.0, "w": 136.0, "h": 37.0, "fill": "#ffffff", "stroke": "#28253D", "dashed": false}, {"id": "IzoZZ9_NsRfzlgkP8lQA-41", "kind": "rounded", "label": "AUTHORIZED", "x": 292.0, "y": 504.0, "w": 136.0, "h": 37.0, "fill": "#ffffff", "stroke": "#28253D", "dashed": false}, {"id": "IzoZZ9_NsRfzlgkP8lQA-42", "kind": "rounded", "label": "REJECTED_INSUFFICIENT_STOCK", "x": 593.0, "y": 642.0, "w": 276.0, "h": 42.0, "fill": "#ffffff", "stroke": "#28253D", "dashed": false}, {"id": "IzoZZ9_NsRfzlgkP8lQA-43", "kind": "rounded", "label": "DISPENSED", "x": 60.0, "y": 642.0, "w": 136.0, "h": 37.0, "fill": "#ffffff", "stroke": "#28253D", "dashed": false}, {"id": "IzoZZ9_NsRfzlgkP8lQA-44", "kind": "rounded", "label": "CANCELLED", "x": 150.0, "y": 780.0, "w": 136.0, "h": 37.0, "fill": "#ffffff", "stroke": "#28253D", "dashed": false}, {"id": "IzoZZ9_NsRfzlgkP8lQA-45", "kind": "state_dot", "label": "", "x": 208.0, "y": 862.0, "w": 20.0, "h": 20.0, "fill": "#ffffff", "stroke": "#28253D", "dashed": false}], "edges": [{"id": "IzoZZ9_NsRfzlgkP8lQA-46", "source": "IzoZZ9_NsRfzlgkP8lQA-38", "target": "IzoZZ9_NsRfzlgkP8lQA-39", "label": "Doctor creates Rx (Offline / In-Progress)", "dashed": false, "stroke": "#000000", "points": []}, {"id": "IzoZZ9_NsRfzlgkP8lQA-47", "source": "IzoZZ9_NsRfzlgkP8lQA-39", "target": "IzoZZ9_NsRfzlgkP8lQA-40", "label": "Saved offline in SQLCipher + Outbox", "dashed": false, "stroke": "#000000", "points": [[638.0, 284.0], [612.0, 284.0]]}, {"id": "IzoZZ9_NsRfzlgkP8lQA-48", "source": "IzoZZ9_NsRfzlgkP8lQA-39", "target": "IzoZZ9_NsRfzlgkP8lQA-41", "label": "Doctor authorizes online", "dashed": false, "stroke": "#000000", "points": [[609.0, 264.0], [298.0, 264.0], [298.0, 315.0], [298.0, 453.0], [298.0, 484.0], [341.0, 484.0]]}, {"id": "IzoZZ9_NsRfzlgkP8lQA-49", "source": "IzoZZ9_NsRfzlgkP8lQA-40", "target": "IzoZZ9_NsRfzlgkP8lQA-41", "label": "Synced & verified on server", "dashed": false, "stroke": "#000000", "points": [[593.0, 423.0], [434.0, 423.0], [434.0, 484.0], [379.0, 484.0]]}, {"id": "IzoZZ9_NsRfzlgkP8lQA-50", "source": "IzoZZ9_NsRfzlgkP8lQA-40", "target": "IzoZZ9_NsRfzlgkP8lQA-42", "label": "Server rejects (stock/batch)", "dashed": false, "stroke": "#000000", "points": [[632.0, 423.0], [753.0, 423.0], [753.0, 453.0], [753.0, 591.0], [753.0, 622.0], [727.0, 622.0]]}, {"id": "IzoZZ9_NsRfzlgkP8lQA-51", "source": "IzoZZ9_NsRfzlgkP8lQA-41", "target": "IzoZZ9_NsRfzlgkP8lQA-43", "label": "Server ACID stock & batch deduction succeeds", "dashed": false, "stroke": "#000000", "points": [[331.0, 561.0], [128.0, 561.0]]}, {"id": "IzoZZ9_NsRfzlgkP8lQA-52", "source": "IzoZZ9_NsRfzlgkP8lQA-41", "target": "IzoZZ9_NsRfzlgkP8lQA-42", "label": "ACID rollback (409) \u2014 stock low or expired batch", "dashed": false, "stroke": "#000000", "points": [[389.0, 561.0], [557.0, 561.0], [557.0, 622.0], [688.0, 622.0]]}, {"id": "IzoZZ9_NsRfzlgkP8lQA-53", "source": "IzoZZ9_NsRfzlgkP8lQA-41", "target": "IzoZZ9_NsRfzlgkP8lQA-44", "label": "Doctor cancels before dispensing", "dashed": false, "stroke": "#000000", "points": [[360.0, 591.0], [360.0, 730.0], [360.0, 760.0], [237.0, 760.0]]}, {"id": "IzoZZ9_NsRfzlgkP8lQA-54", "source": "IzoZZ9_NsRfzlgkP8lQA-43", "target": "IzoZZ9_NsRfzlgkP8lQA-44", "label": "Void Rx -> Compensating VOID_RETURN + Audit Log", "dashed": false, "stroke": "#000000", "points": [[128.0, 760.0], [199.0, 760.0]]}, {"id": "IzoZZ9_NsRfzlgkP8lQA-55", "source": "IzoZZ9_NsRfzlgkP8lQA-42", "target": "IzoZZ9_NsRfzlgkP8lQA-39", "label": "Doctor revises Rx", "dashed": false, "stroke": "#000000", "points": [[766.0, 622.0], [884.0, 622.0], [884.0, 591.0], [884.0, 522.0], [884.0, 384.0], [884.0, 315.0], [884.0, 264.0], [667.0, 264.0]]}, {"id": "IzoZZ9_NsRfzlgkP8lQA-56", "source": "IzoZZ9_NsRfzlgkP8lQA-44", "target": "IzoZZ9_NsRfzlgkP8lQA-45", "label": "", "dashed": false, "stroke": "#000000", "points": []}, {"id": "rx-dispensed-end", "source": "IzoZZ9_NsRfzlgkP8lQA-43", "target": "IzoZZ9_NsRfzlgkP8lQA-45", "label": "Rx Fulfilled", "dashed": false, "stroke": "#000000", "points": [[94.0, 872.0]]}], "number": "4.2", "navGroup": "Workflows", "cleanTitle": "Prescription State Machine Diagram", "shortDesc": "Illustrates every valid prescription status transition across DRAFT, PENDING_SYNC, AUTHORIZED, DISPENSED, REJECTED_INSUFFICIENT_STOCK, and CANCELLED."}, {"category": "Deployment", "title": "1. System & Deployment Architecture Diagram", "type": "architecture", "width": 1750.0, "height": 820.0, "containers": [{"id": "IzoZZ9_NsRfzlgkP8lQA-58", "label": "External Services", "x": 1460.0, "y": 195.0, "w": 240.0, "h": 335.0, "fill": "#FFF7ED", "stroke": "#FB923C", "dashed": false}, {"id": "IzoZZ9_NsRfzlgkP8lQA-61", "label": "Docker / Docker Compose Host (Clinic LAN / Cloud)", "x": 780.0, "y": 145.0, "w": 465.0, "h": 415.0, "fill": "#F0FDFA", "stroke": "#2DD4BF", "dashed": false}, {"id": "IzoZZ9_NsRfzlgkP8lQA-67", "label": "Client Device (Android API 26+ / iOS 13+)", "x": 45.0, "y": 95.0, "w": 535.0, "h": 560.0, "fill": "#FDF4FF", "stroke": "#E879F9", "dashed": false}], "frames": [], "texts": [], "nodes": [{"id": "IzoZZ9_NsRfzlgkP8lQA-59", "kind": "rect", "label": "Tele-Health Provider\n(Jitsi Adapter)", "x": 1484.0, "y": 395.0, "w": 192.0, "h": 92.0, "fill": "#ffffff", "stroke": "#28253D", "dashed": false}, {"id": "IzoZZ9_NsRfzlgkP8lQA-60", "kind": "rect", "label": "External LLM &\nEmbedding API", "x": 1484.0, "y": 251.0, "w": 192.0, "h": 86.0, "fill": "#ffffff", "stroke": "#28253D", "dashed": false}, {"id": "IzoZZ9_NsRfzlgkP8lQA-62", "kind": "rect", "label": "FastAPI Modular Monolith\n(Python 3.11+ / Uvicorn)", "x": 804.0, "y": 390.0, "w": 188.0, "h": 112.0, "fill": "#ffffff", "stroke": "#28253D", "dashed": false}, {"id": "IzoZZ9_NsRfzlgkP8lQA-63", "kind": "rect", "label": "Background Worker\n(Embeddings & Daily Review Expiry)", "x": 804.0, "y": 197.0, "w": 188.0, "h": 126.0, "fill": "#ffffff", "stroke": "#28253D", "dashed": false}, {"id": "IzoZZ9_NsRfzlgkP8lQA-64", "kind": "cylinder", "label": "PostgreSQL 16+\nCore EMR, Ledger, Audit,\npgvector + pg_trgm", "x": 1048.0, "y": 260.0, "w": 175.0, "h": 178.0, "fill": "#ffffff", "stroke": "#28253D", "dashed": false}, {"id": "IzoZZ9_NsRfzlgkP8lQA-68", "kind": "rect", "label": "Flutter 3.x App (BLoC + Dio)", "x": 69.0, "y": 405.0, "w": 175.0, "h": 72.0, "fill": "#ffffff", "stroke": "#28253D", "dashed": false}, {"id": "IzoZZ9_NsRfzlgkP8lQA-69", "kind": "rect", "label": "flutter_secure_storage\n(JWT & SQLCipher Key)", "x": 310.0, "y": 317.0, "w": 242.0, "h": 92.0, "fill": "#ffffff", "stroke": "#28253D", "dashed": false}, {"id": "IzoZZ9_NsRfzlgkP8lQA-70", "kind": "cylinder", "label": "smart_clinic_secure.db\nSQLCipher AES-256 + Outbox", "x": 310.0, "y": 147.0, "w": 242.0, "h": 132.0, "fill": "#ffffff", "stroke": "#28253D", "dashed": false}, {"id": "IzoZZ9_NsRfzlgkP8lQA-71", "kind": "cylinder", "label": "smart_clinic_knowledge.db\nSQLite + FTS5 Packs", "x": 310.0, "y": 455.0, "w": 248.0, "h": 132.0, "fill": "#ffffff", "stroke": "#28253D", "dashed": false}], "edges": [{"id": "IzoZZ9_NsRfzlgkP8lQA-75", "source": "IzoZZ9_NsRfzlgkP8lQA-68", "target": "IzoZZ9_NsRfzlgkP8lQA-62", "label": "HTTPS (TLS 1.2+)\nREST JSON + JWT", "dashed": false, "stroke": "#000000", "points": [[156.0, 695.0], [720.0, 695.0], [720.0, 446.0]]}, {"id": "IzoZZ9_NsRfzlgkP8lQA-76", "source": "IzoZZ9_NsRfzlgkP8lQA-62", "target": "IzoZZ9_NsRfzlgkP8lQA-59", "label": "Server-Side Adapter", "dashed": false, "stroke": "#000000", "points": [[898.0, 595.0], [1355.0, 595.0], [1355.0, 436.0]]}, {"id": "IzoZZ9_NsRfzlgkP8lQA-77", "source": "IzoZZ9_NsRfzlgkP8lQA-62", "target": "IzoZZ9_NsRfzlgkP8lQA-60", "label": "Grounded RAG Prompts", "dashed": false, "stroke": "#000000", "points": [[1025.0, 429.0], [1025.0, 505.0], [1315.0, 505.0], [1315.0, 307.0]]}, {"id": "IzoZZ9_NsRfzlgkP8lQA-78", "source": "IzoZZ9_NsRfzlgkP8lQA-63", "target": "IzoZZ9_NsRfzlgkP8lQA-60", "label": "Chunk Vectorization", "dashed": false, "stroke": "#000000", "points": [[898.0, 110.0], [1580.0, 110.0]]}, {"id": "dep-app-jitsi", "source": "IzoZZ9_NsRfzlgkP8lQA-68", "target": "IzoZZ9_NsRfzlgkP8lQA-59", "label": "Join Meeting URL\n(When Online)", "dashed": true, "stroke": "#475569", "points": [[156.0, 750.0], [1580.0, 750.0]]}, {"id": "IzoZZ9_NsRfzlgkP8lQA-65", "source": "IzoZZ9_NsRfzlgkP8lQA-62", "target": "IzoZZ9_NsRfzlgkP8lQA-64", "label": "", "dashed": false, "stroke": "#000000", "points": []}, {"id": "IzoZZ9_NsRfzlgkP8lQA-66", "source": "IzoZZ9_NsRfzlgkP8lQA-63", "target": "IzoZZ9_NsRfzlgkP8lQA-64", "label": "", "dashed": false, "stroke": "#000000", "points": []}, {"id": "IzoZZ9_NsRfzlgkP8lQA-72", "source": "IzoZZ9_NsRfzlgkP8lQA-68", "target": "IzoZZ9_NsRfzlgkP8lQA-69", "label": "", "dashed": false, "stroke": "#000000", "points": []}, {"id": "IzoZZ9_NsRfzlgkP8lQA-73", "source": "IzoZZ9_NsRfzlgkP8lQA-68", "target": "IzoZZ9_NsRfzlgkP8lQA-70", "label": "", "dashed": false, "stroke": "#000000", "points": []}, {"id": "IzoZZ9_NsRfzlgkP8lQA-74", "source": "IzoZZ9_NsRfzlgkP8lQA-68", "target": "IzoZZ9_NsRfzlgkP8lQA-71", "label": "", "dashed": false, "stroke": "#000000", "points": []}], "number": "5.1", "navGroup": "Architecture", "cleanTitle": "System & Deployment Architecture Diagram", "shortDesc": "Shows how the Flutter 3.x mobile client (SQLCipher + FTS5) communicates with the Dockerized FastAPI monolith, PostgreSQL 16+ (pgvector/pg_trgm), and external Jitsi/LLM APIs."}];

// Application State
const state = {
  activeNav: 'Overview',
  activeDiagramIdx: 0,
  scale: 1,
  panX: 0,
  panY: 0,
  isDragging: false,
  dragStartX: 0,
  dragStartY: 0,
  steps: [],
  currentStep: -1, // -1 = Overview / Ready
  isPlaying: false,
  hasStarted: false,
  playTimer: null,
  speed: 1.0,
  packetAnimId: null,
  packetOffset: 0
};

// DOM Elements
const overviewView = document.getElementById('overviewView');
const viewerView = document.getElementById('viewerView');
const overviewGrid = document.getElementById('overviewGrid');
const sidebar = document.getElementById('sidebar');
const sidebarList = document.getElementById('sidebarList');
const searchInput = document.getElementById('searchInput');

const viewerNumBadge = document.getElementById('viewerNumBadge');
const viewerCatBadge = document.getElementById('viewerCatBadge');
const viewerTitle = document.getElementById('viewerTitle');
const viewerDesc = document.getElementById('viewerDesc');

const svgViewport = document.getElementById('svgViewport');
const panZoomLayer = document.getElementById('panZoomLayer');
const layerContainers = document.getElementById('layerContainers');
const layerFrames = document.getElementById('layerFrames');
const layerEdges = document.getElementById('layerEdges');
const layerPackets = document.getElementById('layerPackets');
const layerNodes = document.getElementById('layerNodes');
const layerTexts = document.getElementById('layerTexts');

const btnPlayPause = document.getElementById('btnPlayPause');
const iconPlay = document.getElementById('iconPlay');
const iconPause = document.getElementById('iconPause');
const lblPlayBtn = document.getElementById('lblPlayBtn');
const btnSpeed = document.getElementById('btnSpeed');
const lblZoom = document.getElementById('lblZoom');
const lblStepProgress = document.getElementById('lblStepProgress');
const progressTrack = document.getElementById('progressTrack');
const progressFill = document.getElementById('progressFill');
const expStepBadge = document.getElementById('expStepBadge');
const expBody = document.getElementById('expBody');

// SVG Helper
function svgEl(tag, attrs = {}, text = null) {
  const el = document.createElementNS('http://www.w3.org/2000/svg', tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v !== undefined && v !== null) el.setAttribute(k, v);
  }
  if (text !== null) el.textContent = text;
  return el;
}

function cleanText(s) {
  return (s || '').replace(/\n+/g, ' ').replace(/\s+/g, ' ').trim();
}

// Light SaaS Semantic Palette Mapper
function getNodeStyle(node) {
  const fill = (node.fill || '').toLowerCase();
  const stroke = (node.stroke || '').toLowerCase();

  if (fill === '#dcfce7' || stroke === '#16a34a' || stroke === '#15803d') {
    return { bg: '#dcfce7', border: '#16a34a', text: '#14532d', kindLabel: 'Success / Committed' };
  }
  if (fill === '#fee2e2' || fill === '#fecaca' || stroke === '#dc2626' || stroke === '#b91c1c' || stroke === '#ef4444') {
    return { bg: '#fee2e2', border: '#dc2626', text: '#7f1d1d', kindLabel: 'Blocked / Alert' };
  }
  if (fill === '#fef3c7' || fill === '#fef9c3' || stroke === '#d97706' || stroke === '#b45309' || stroke === '#ca8a04') {
    return { bg: '#fef3c7', border: '#d97706', text: '#78350f', kindLabel: 'Decision / Guard' };
  }
  if (fill === '#ede9fe' || fill === '#f3e8ff' || stroke === '#7c3aed' || stroke === '#9333ea') {
    return { bg: '#ede9fe', border: '#7c3aed', text: '#4c1d95', kindLabel: 'AI / Knowledge' };
  }
  if (fill === '#e0f2fe' || fill === '#dbeafe' || fill === '#eff6ff' || stroke === '#0284c7' || stroke === '#2563eb' || stroke === '#1d4ed8') {
    return { bg: '#e0f2fe', border: '#0284c7', text: '#0c4a6e', kindLabel: 'Primary Component' };
  }
  if (fill === '#f0fdfa' || stroke === '#0d9488' || stroke === '#0f766e') {
    return { bg: '#ccfbf1', border: '#0d9488', text: '#134e4a', kindLabel: 'Clinical Module' };
  }
  if (fill === '#1e293b' || fill === '#0f172a') {
    return { bg: '#0f172a', border: '#0f172a', text: '#ffffff', kindLabel: 'Core Entry' };
  }
  return { bg: '#ffffff', border: '#475569', text: '#0f172a', kindLabel: 'Process Step' };
}

function appendWrappedText(parent, text, cx, cy, maxW, fontSize = 11.5, color = '#0f172a', weight = '600') {
  if (!text) return;
  const rawLines = text.split('\n');
  const lines = [];
  const charW = fontSize * 0.56;
  const maxChars = Math.max(8, Math.floor((maxW - 14) / charW));

  for (const rl of rawLines) {
    const words = rl.trim().split(/\s+/);
    let cur = '';
    for (const w of words) {
      if ((cur + ' ' + w).trim().length <= maxChars) {
        cur = (cur + ' ' + w).trim();
      } else {
        if (cur) lines.push(cur);
        cur = w;
      }
    }
    if (cur) lines.push(cur);
  }

  const lineH = fontSize * 1.32;
  const startY = cy - (lines.length * lineH) / 2 + fontSize * 0.85;
  const t = svgEl('text', {
    x: cx, y: startY, 'text-anchor': 'middle', fill: color,
    'font-size': fontSize, 'font-weight': weight, 'font-family': 'Inter, sans-serif',
    'pointer-events': 'none'
  });
  lines.forEach((ln, i) => {
    t.appendChild(svgEl('tspan', { x: cx, y: startY + i * lineH }, ln));
  });
  parent.appendChild(t);
}

function getBoundaryAnchor(node, tx, ty) {
  const cx = node.x + node.w / 2;
  const cy = node.y + node.h / 2;
  const dx = tx - cx;
  const dy = ty - cy;
  if (dx === 0 && dy === 0) return [cx, cy];

  if (node.kind === 'diamond') {
    const hw = node.w / 2;
    const hh = node.h / 2;
    const t = 1 / (Math.abs(dx) / hw + Math.abs(dy) / hh);
    return [cx + dx * t, cy + dy * t];
  }
  if (node.kind === 'ellipse' || node.kind === 'state_dot') {
    const angle = Math.atan2(dy, dx);
    return [cx + (node.w / 2) * Math.cos(angle), cy + (node.h / 2) * Math.sin(angle)];
  }
  const hw = node.w / 2;
  const hh = node.h / 2;
  const s = Math.min(dx !== 0 ? hw / Math.abs(dx) : Infinity, dy !== 0 ? hh / Math.abs(dy) : Infinity);
  return [cx + dx * s, cy + dy * s];
}

function computeEdgeGeometry(edge, nodeMap, diagType) {
  const src = nodeMap[edge.source];
  const tgt = nodeMap[edge.target];

  if (diagType === 'sequence' && src && tgt) {
    const sx = src.x + src.w / 2;
    const tx = tgt.x + tgt.w / 2;
    const py = (edge.points && edge.points.length > 0) ? edge.points[0][1] : (src.y + 100);
    if (src.id === tgt.id) {
      const y1 = py - 12;
      const y2 = py + 14;
      return {
        d: `M ${sx} ${y1} L ${sx + 48} ${y1} L ${sx + 48} ${y2} L ${sx} ${y2}`,
        lx: sx + 56,
        ly: (y1 + y2) / 2
      };
    }
    return { d: `M ${sx} ${py} L ${tx} ${py}`, lx: (sx + tx) / 2, ly: py - 10 };
  }

  if (!src || !tgt) {
    if (edge.points && edge.points.length >= 2) {
      const d = edge.points.map((p, i) => `${i === 0 ? 'M' : 'L'} ${p[0]} ${p[1]}`).join(' ');
      const mid = edge.points[Math.floor(edge.points.length / 2)];
      return { d, lx: mid[0], ly: mid[1] };
    }
    return null;
  }

  if (edge.points && edge.points.length > 0) {
    const pStart = getBoundaryAnchor(src, edge.points[0][0], edge.points[0][1]);
    const pEnd = getBoundaryAnchor(tgt, edge.points[edge.points.length - 1][0], edge.points[edge.points.length - 1][1]);
    const pts = [pStart, ...edge.points, pEnd];
    const d = pts.map((p, i) => `${i === 0 ? 'M' : 'L'} ${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(' ');
    const mid = pts[Math.floor(pts.length / 2)];
    return { d, lx: mid[0], ly: mid[1] - 8 };
  }

  const pStart = getBoundaryAnchor(src, tgt.x + tgt.w / 2, tgt.y + tgt.h / 2);
  const pEnd = getBoundaryAnchor(tgt, src.x + src.w / 2, src.y + src.h / 2);
  const dx = pEnd[0] - pStart[0];
  const dy = pEnd[1] - pStart[1];
  let d;
  if (Math.abs(dx) > Math.abs(dy) * 0.4) {
    const c1x = pStart[0] + dx * 0.45;
    const c2x = pEnd[0] - dx * 0.45;
    d = `M ${pStart[0].toFixed(1)} ${pStart[1].toFixed(1)} C ${c1x.toFixed(1)} ${pStart[1].toFixed(1)}, ${c2x.toFixed(1)} ${pEnd[1].toFixed(1)}, ${pEnd[0].toFixed(1)} ${pEnd[1].toFixed(1)}`;
  } else {
    const c1y = pStart[1] + dy * 0.45;
    const c2y = pEnd[1] - dy * 0.45;
    d = `M ${pStart[0].toFixed(1)} ${pStart[1].toFixed(1)} C ${pStart[0].toFixed(1)} ${c1y.toFixed(1)}, ${pEnd[0].toFixed(1)} ${c2y.toFixed(1)}, ${pEnd[0].toFixed(1)} ${pEnd[1].toFixed(1)}`;
  }
  return { d, lx: (pStart[0] + pEnd[0]) / 2, ly: (pStart[1] + pEnd[1]) / 2 - 8 };
}

// Build Grounded Step-by-Step Workflow Sequence
function buildSteps(diag, nodeMap) {
  const orderedEdges = [];

  if (diag.type === 'sequence') {
    const sorted = [...diag.edges].sort((a, b) => {
      const ya = (a.points && a.points[0]) ? a.points[0][1] : 0;
      const yb = (b.points && b.points[0]) ? b.points[0][1] : 0;
      return ya - yb;
    });
    orderedEdges.push(...sorted);
  } else {
    const inDeg = {};
    diag.nodes.forEach(n => inDeg[n.id] = 0);
    diag.edges.forEach(e => { if (inDeg[e.target] !== undefined) inDeg[e.target]++; });
    const roots = diag.nodes.filter(n => inDeg[n.id] === 0).map(n => n.id);
    if (roots.length === 0 && diag.nodes.length > 0) roots.push(diag.nodes[0].id);

    const visitedEdges = new Set();
    const visitedNodes = new Set(roots);
    const queue = [...roots];

    while (queue.length > 0) {
      const curr = queue.shift();
      for (const e of diag.edges) {
        if (e.source === curr && !visitedEdges.has(e.id)) {
          visitedEdges.add(e.id);
          orderedEdges.push(e);
          if (e.target && !visitedNodes.has(e.target)) {
            visitedNodes.add(e.target);
            queue.push(e.target);
          }
        }
      }
    }
    diag.edges.forEach(e => {
      if (!visitedEdges.has(e.id)) orderedEdges.push(e);
    });
  }

  return orderedEdges.map((e, idx) => {
    const src = nodeMap[e.source];
    const tgt = nodeMap[e.target];
    const srcName = src ? cleanText(src.label) || src.kind : 'Source';
    const tgtName = tgt ? cleanText(tgt.label) || tgt.kind : 'Target';
    const edgeLbl = cleanText(e.label);

    let whatHappens = '';
    let inputDesc = srcName;
    let processDesc = edgeLbl || 'Transitions workflow state to target component.';
    let outputDesc = tgtName;

    if (diag.type === 'sequence') {
      whatHappens = `${srcName} sends "${edgeLbl || 'signal'}" to ${tgtName}.`;
      inputDesc = `Request / Trigger from ${srcName}`;
      processDesc = edgeLbl || 'Direct synchronous or asynchronous call';
      outputDesc = `Handled by ${tgtName}`;
    } else if (diag.type === 'er') {
      whatHappens = `Entity "${srcName}" connects to "${tgtName}" via foreign-key / relational link.`;
      inputDesc = `${srcName} primary key / reference`;
      processDesc = 'Relational foreign-key association';
      outputDesc = `Linked records in ${tgtName}`;
    } else if (diag.type === 'usecase') {
      whatHappens = `Actor "${srcName}" interacts with use case "${tgtName}".`;
      inputDesc = `${srcName} initiates action`;
      processDesc = `Authorized execution of ${tgtName}`;
      outputDesc = `Completed ${tgtName}`;
    } else if (diag.type === 'architecture') {
      whatHappens = `${srcName} communicates with ${tgtName}${edgeLbl ? ' (' + edgeLbl + ')' : ''}.`;
      inputDesc = `Payload / request from ${srcName}`;
      processDesc = edgeLbl || 'Encrypted / structured service communication';
      outputDesc = `Processed by ${tgtName}`;
    } else {
      whatHappens = edgeLbl
        ? `From "${srcName}", condition/action "${edgeLbl}" leads to "${tgtName}".`
        : `Flow proceeds from "${srcName}" to "${tgtName}".`;
      inputDesc = `State at ${srcName}`;
      processDesc = edgeLbl || 'Direct workflow transition';
      outputDesc = `Active state: ${tgtName}`;
    }

    return {
      stepNum: idx + 1,
      edgeId: e.id,
      sourceId: e.source,
      targetId: e.target,
      component: srcName,
      whatHappens,
      input: inputDesc,
      process: processDesc,
      output: outputDesc,
      nextDestination: tgtName
    };
  });
}

// Render Top Overview Grid
function renderOverview(filterCat = null) {
  overviewGrid.innerHTML = '';
  DIAGRAMS.forEach((d, idx) => {
    if (filterCat && filterCat !== 'Overview' && d.navGroup !== filterCat) return;
    const card = document.createElement('div');
    card.className = 'overview-card';
    card.innerHTML = `
      <div class="overview-card-meta">
        <span class="diag-num mono">${d.number}</span>
        <span class="badge-cat">${d.navGroup}</span>
      </div>
      <div style="font-size:14px; font-weight:700; color:var(--text-navy); line-height:1.35;">${d.cleanTitle}</div>
      <div style="font-size:12px; color:var(--text-muted); line-height:1.45; flex:1;">${d.shortDesc}</div>
      <div style="display:flex; align-items:center; justify-content:space-between; padding-top:8px; border-top:1px solid var(--border-color); font-size:11px; color:var(--accent-blue); font-weight:600;">
        <span>${d.nodes.length} components • ${d.edges.length} connections</span>
        <span>Open Diagram →</span>
      </div>
    `;
    card.addEventListener('click', () => openDiagram(idx));
    overviewGrid.appendChild(card);
  });
}

// Render Sidebar
function renderSidebar(query = '') {
  sidebarList.innerHTML = '';
  const q = query.trim().toLowerCase();
  const groups = ['Workflows', 'Database', 'User Interactions', 'Architecture'];

  groups.forEach(grp => {
    const items = DIAGRAMS.map((d, idx) => ({ d, idx })).filter(({ d }) => {
      if (d.navGroup !== grp) return false;
      if (!q) return true;
      return d.cleanTitle.toLowerCase().includes(q) ||
             d.shortDesc.toLowerCase().includes(q) ||
             d.number.includes(q);
    });
    if (items.length === 0) return;

    const section = document.createElement('div');
    const hdr = document.createElement('div');
    hdr.className = 'cat-header';
    hdr.textContent = grp;
    section.appendChild(hdr);

    items.forEach(({ d, idx }) => {
      const btn = document.createElement('button');
      const isAct = (state.activeNav !== 'Overview' && state.activeDiagramIdx === idx);
      btn.className = `diag-item ${isAct ? 'active' : ''}`;
      btn.innerHTML = `
        <div class="diag-item-top">
          <span class="diag-num mono">${d.number}</span>
          <span class="diag-item-title">${d.cleanTitle}</span>
        </div>
        <div class="diag-item-desc">${d.shortDesc}</div>
      `;
      btn.addEventListener('click', () => openDiagram(idx));
      section.appendChild(btn);
    });
    sidebarList.appendChild(section);
  });
}

function updateTopNavActive(navName) {
  state.activeNav = navName;
  document.querySelectorAll('.nav-tab').forEach(btn => {
    btn.classList.toggle('active', btn.getAttribute('data-nav') === navName);
  });
}

function showOverview(cat = 'Overview') {
  stopPlayback();
  updateTopNavActive(cat);
  overviewView.style.display = 'block';
  viewerView.style.display = 'none';
  renderOverview(cat);
  renderSidebar(searchInput.value);
}

function openDiagram(idx) {
  stopPlayback();
  state.activeDiagramIdx = idx;
  state.currentStep = -1;
  state.hasStarted = false;
  const diag = DIAGRAMS[idx];

  updateTopNavActive(diag.navGroup);
  overviewView.style.display = 'none';
  viewerView.style.display = 'flex';
  renderSidebar(searchInput.value);

  viewerNumBadge.textContent = diag.number;
  viewerCatBadge.textContent = diag.navGroup;
  viewerTitle.textContent = diag.cleanTitle;
  viewerDesc.textContent = diag.shortDesc;

  renderSVGDiagram(diag);
}

function renderSVGDiagram(diag) {
  layerContainers.innerHTML = '';
  layerFrames.innerHTML = '';
  layerEdges.innerHTML = '';
  layerPackets.innerHTML = '';
  layerNodes.innerHTML = '';
  layerTexts.innerHTML = '';

  const nodeMap = {};
  diag.nodes.forEach(n => nodeMap[n.id] = n);

  // 1. Containers
  (diag.containers || []).forEach(c => {
    const g = svgEl('g');
    g.appendChild(svgEl('rect', {
      x: c.x, y: c.y, width: c.w, height: c.h, rx: 12,
      fill: '#f8fafc', stroke: '#94a3b8', 'stroke-width': 1.5,
      'stroke-dasharray': c.dashed ? '6 4' : null
    }));
    g.appendChild(svgEl('text', {
      x: c.x + 14, y: c.y + 22, fill: '#0f172a',
      'font-size': 12.5, 'font-weight': '700', 'font-family': 'Inter, sans-serif'
    }, c.label));
    layerContainers.appendChild(g);
  });

  // 2. UML Frames (alt/opt)
  (diag.frames || []).forEach(fr => {
    if (fr.kind === 'umlFrame') {
      const g = svgEl('g');
      g.appendChild(svgEl('rect', {
        x: fr.x, y: fr.y, width: fr.w, height: fr.h, rx: 6,
        fill: 'rgba(241, 245, 249, 0.45)', stroke: '#64748b',
        'stroke-width': 1.5, 'stroke-dasharray': '6 4'
      }));
      g.appendChild(svgEl('rect', {
        x: fr.x, y: fr.y, width: 44, height: 21, rx: 4, fill: '#334155'
      }));
      g.appendChild(svgEl('text', {
        x: fr.x + 22, y: fr.y + 14, 'text-anchor': 'middle',
        fill: '#ffffff', 'font-size': 10.5, 'font-weight': '700'
      }, fr.label || 'alt'));
      layerFrames.appendChild(g);
    } else if (fr.kind === 'divider') {
      layerFrames.appendChild(svgEl('line', {
        x1: fr.x, y1: fr.y, x2: fr.x + fr.w, y2: fr.y,
        stroke: '#94a3b8', 'stroke-width': 1.2, 'stroke-dasharray': '5 4'
      }));
    } else if (fr.kind === 'guard') {
      layerFrames.appendChild(svgEl('text', {
        x: fr.x + 6, y: fr.y + 13, fill: '#0284c7',
        'font-size': 10.5, 'font-weight': '600', 'font-family': 'JetBrains Mono, monospace'
      }, fr.label));
    }
  });

  // 3. Edges
  diag.edges.forEach(edge => {
    const geom = computeEdgeGeometry(edge, nodeMap, diag.type);
    if (!geom) return;

    const g = svgEl('g', { class: 'edge-group', 'data-edge-id': edge.id });
    let stroke = '#64748b';
    let marker = 'url(#arrDefault)';
    const stL = (edge.stroke || '').toLowerCase();
    if (stL.includes('16a34a') || stL.includes('15803d')) {
      stroke = '#16a34a';
      marker = 'url(#arrGreen)';
    } else if (stL.includes('dc2626') || stL.includes('ef4444')) {
      stroke = '#dc2626';
      marker = 'url(#arrRed)';
    }

    const basePath = svgEl('path', {
      d: geom.d, fill: 'none', stroke, 'stroke-width': 2,
      'stroke-dasharray': edge.dashed ? '6 4' : null,
      'marker-end': marker, class: 'edge-base'
    });
    g.appendChild(basePath);

    const animPath = svgEl('path', {
      d: geom.d, fill: 'none', stroke: '#0284c7', 'stroke-width': 3.5,
      'stroke-opacity': 0, 'marker-end': 'url(#arrBlue)', class: 'edge-anim'
    });
    g.appendChild(animPath);

    g.appendChild(svgEl('path', { d: geom.d, fill: 'none', stroke: 'transparent', 'stroke-width': 14 }));

    if (edge.label) {
      const clean = cleanText(edge.label);
      const pillW = Math.min(260, Math.max(46, clean.length * 6.1 + 14));
      const lblG = svgEl('g');
      lblG.appendChild(svgEl('rect', {
        x: geom.lx - pillW / 2, y: geom.ly - 11, width: pillW, height: 19, rx: 5,
        fill: '#ffffff', stroke: '#cbd5e1', 'stroke-width': 1
      }));
      const txt = clean.length > 40 ? clean.slice(0, 38) + '…' : clean;
      lblG.appendChild(svgEl('text', {
        x: geom.lx, y: geom.ly + 2, 'text-anchor': 'middle',
        fill: '#334155', 'font-size': 10, 'font-weight': '600', 'font-family': 'Inter, sans-serif'
      }, txt));
      g.appendChild(lblG);
    }

    g.addEventListener('click', (ev) => {
      ev.stopPropagation();
      const stepIdx = state.steps.findIndex(s => s.edgeId === edge.id);
      if (stepIdx >= 0) {
        stopPlayback();
        state.currentStep = stepIdx;
        applyStepHighlight();
      }
    });
    layerEdges.appendChild(g);
  });

  // 4. Nodes
  diag.nodes.forEach(node => {
    const g = svgEl('g', { class: 'node-group', 'data-node-id': node.id });
    const st = getNodeStyle(node);

    if (node.kind === 'table') {
      const headerH = 36;
      g.appendChild(svgEl('rect', {
        x: node.x, y: node.y, width: node.w, height: node.h, rx: 8,
        fill: '#ffffff', stroke: st.border, 'stroke-width': 2
      }));
      g.appendChild(svgEl('path', {
        d: `M ${node.x} ${node.y + 8} a 8 8 0 0 1 8 -8 h ${node.w - 16} a 8 8 0 0 1 8 8 v ${headerH - 8} h -${node.w} z`,
        fill: st.bg
      }));
      g.appendChild(svgEl('line', {
        x1: node.x, y1: node.y + headerH, x2: node.x + node.w, y2: node.y + headerH,
        stroke: st.border, 'stroke-width': 1.5
      }));
      g.appendChild(svgEl('text', {
        x: node.x + node.w / 2, y: node.y + 23, 'text-anchor': 'middle',
        fill: st.text, 'font-size': 12.5, 'font-weight': '700', 'font-family': 'JetBrains Mono, monospace'
      }, node.label));

      const rowH = (node.h - headerH) / Math.max(1, node.rows.length);
      node.rows.forEach((r, ri) => {
        const ry = node.y + headerH + ri * rowH;
        if (ri > 0) {
          g.appendChild(svgEl('line', {
            x1: node.x, y1: ry, x2: node.x + node.w, y2: ry, stroke: '#e2e8f0', 'stroke-width': 1
          }));
        }
        const ty = ry + rowH / 2 + 4;
        g.appendChild(svgEl('text', {
          x: node.x + 10, y: ty, fill: '#64748b', 'font-size': 10, 'font-family': 'JetBrains Mono, monospace'
        }, r.type));
        g.appendChild(svgEl('text', {
          x: node.x + 86, y: ty, fill: '#0f172a',
          'font-size': 11, 'font-weight': r.key.includes('PK') ? '700' : '500', 'font-family': 'JetBrains Mono, monospace'
        }, r.name));
        if (r.key) {
          const kc = r.key.includes('PK') ? '#d97706' : (r.key.includes('FK') ? '#0284c7' : '#7c3aed');
          g.appendChild(svgEl('text', {
            x: node.x + node.w - 10, y: ty, 'text-anchor': 'end',
            fill: kc, 'font-size': 10, 'font-weight': '700', 'font-family': 'JetBrains Mono, monospace'
          }, r.key));
        }
      });
    } else if (node.kind === 'lifeline') {
      const bh = 52;
      g.appendChild(svgEl('rect', {
        x: node.x, y: node.y, width: node.w, height: bh, rx: 8,
        fill: st.bg, stroke: st.border, 'stroke-width': 2
      }));
      appendWrappedText(g, node.label, node.x + node.w / 2, node.y + bh / 2, node.w, 12, st.text, '700');
      const lx = node.x + node.w / 2;
      g.appendChild(svgEl('line', {
        x1: lx, y1: node.y + bh, x2: lx, y2: node.y + node.h,
        stroke: '#94a3b8', 'stroke-width': 1.6, 'stroke-dasharray': '6 5'
      }));
    } else if (node.kind === 'actor') {
      const cx = node.x + node.w / 2;
      const cy = node.y;
      const sc = '#0284c7';
      g.appendChild(svgEl('circle', { cx, cy: cy + 14, r: 10, fill: '#e0f2fe', stroke: sc, 'stroke-width': 2.2 }));
      g.appendChild(svgEl('line', { x1: cx, y1: cy + 24, x2: cx, y2: cy + 52, stroke: sc, 'stroke-width': 2.2 }));
      g.appendChild(svgEl('line', { x1: cx - 18, y1: cy + 34, x2: cx + 18, y2: cy + 34, stroke: sc, 'stroke-width': 2.2 }));
      g.appendChild(svgEl('line', { x1: cx, y1: cy + 52, x2: cx - 14, y2: cy + 74, stroke: sc, 'stroke-width': 2.2 }));
      g.appendChild(svgEl('line', { x1: cx, y1: cy + 52, x2: cx + 14, y2: cy + 74, stroke: sc, 'stroke-width': 2.2 }));
      appendWrappedText(g, node.label, cx, cy + 96, 140, 11.5, '#0f172a', '700');
    } else if (node.kind === 'diamond') {
      const cx = node.x + node.w / 2;
      const cy = node.y + node.h / 2;
      const pts = `${cx},${node.y} ${node.x + node.w},${cy} ${cx},${node.y + node.h} ${node.x},${cy}`;
      g.appendChild(svgEl('polygon', { points: pts, fill: st.bg, stroke: st.border, 'stroke-width': 2 }));
      appendWrappedText(g, node.label, cx, cy, node.w * 0.72, 11, st.text, '600');
    } else if (node.kind === 'ellipse') {
      const cx = node.x + node.w / 2;
      const cy = node.y + node.h / 2;
      g.appendChild(svgEl('ellipse', {
        cx, cy, rx: node.w / 2, ry: node.h / 2, fill: st.bg, stroke: st.border, 'stroke-width': 2
      }));
      appendWrappedText(g, node.label, cx, cy, node.w * 0.85, 11, st.text, '600');
    } else if (node.kind === 'state_dot') {
      const cx = node.x + node.w / 2;
      const cy = node.y + node.h / 2;
      g.appendChild(svgEl('circle', {
        cx, cy, r: node.w / 2, fill: node.w > 16 ? '#ffffff' : '#0284c7',
        stroke: '#0284c7', 'stroke-width': 2.5
      }));
      if (node.w > 16) g.appendChild(svgEl('circle', { cx, cy, r: node.w / 3.2, fill: '#0284c7' }));
    } else if (node.kind === 'cylinder') {
      const cx = node.x + node.w / 2;
      const ry = 14;
      g.appendChild(svgEl('path', {
        d: `M ${node.x} ${node.y + ry} v ${node.h - 2 * ry} a ${node.w / 2} ${ry} 0 0 0 ${node.w} 0 v -${node.h - 2 * ry} z`,
        fill: st.bg, stroke: st.border, 'stroke-width': 2
      }));
      g.appendChild(svgEl('ellipse', {
        cx, cy: node.y + ry, rx: node.w / 2, ry, fill: st.bg, stroke: st.border, 'stroke-width': 2
      }));
      appendWrappedText(g, node.label, cx, node.y + node.h / 2 + 6, node.w, 11.5, st.text, '600');
    } else {
      g.appendChild(svgEl('rect', {
        x: node.x, y: node.y, width: node.w, height: node.h,
        rx: node.kind === 'rounded' ? 11 : 7,
        fill: st.bg, stroke: st.border, 'stroke-width': 2,
        'stroke-dasharray': node.dashed ? '5 4' : null
      }));
      appendWrappedText(g, node.label, node.x + node.w / 2, node.y + node.h / 2, node.w, 11.5, st.text, '600');
    }

    g.addEventListener('click', (ev) => {
      ev.stopPropagation();
      stopPlayback();
      inspectNode(node, diag, nodeMap);
    });
    layerNodes.appendChild(g);
  });

  // 5. Texts
  (diag.texts || []).forEach(t => {
    if (t.label) appendWrappedText(layerTexts, t.label, t.x + t.w / 2, t.y + t.h / 2, t.w, 11, '#475569', '500');
  });

  state.steps = buildSteps(diag, nodeMap);
  renderExplanationOverview(diag);
  updateProgressUI();
  fitToScreen();
}

function renderExplanationOverview(diag) {
  expStepBadge.textContent = `0 / ${state.steps.length}`;
  expBody.innerHTML = `
    <div class="exp-block">
      <div class="exp-label">Diagram Summary</div>
      <div class="exp-value">${diag.shortDesc}</div>
    </div>
    <div class="exp-io-grid">
      <div class="exp-io-card">
        <div class="exp-label">Total Components</div>
        <div class="exp-value">${diag.nodes.length} nodes / entities</div>
      </div>
      <div class="exp-io-card process">
        <div class="exp-label">Total Workflow Steps</div>
        <div class="exp-value">${state.steps.length} animated transitions</div>
      </div>
    </div>
    <p style="font-size:12px; color:var(--text-muted); line-height:1.5; margin:4px 0 0;">
      Click <strong>Play</strong> to start the step-by-step workflow animation, or click any component on the canvas to inspect its role and connections.
    </p>
  `;
}

function inspectNode(node, diag, nodeMap) {
  const connectedEdges = diag.edges.filter(e => e.source === node.id || e.target === node.id);
  const connectedNodes = new Set([node.id]);
  connectedEdges.forEach(e => { connectedNodes.add(e.source); connectedNodes.add(e.target); });

  document.querySelectorAll('.node-group').forEach(el => {
    const nid = el.getAttribute('data-node-id');
    el.classList.toggle('dimmed', !connectedNodes.has(nid));
    el.classList.toggle('node-highlighted', nid === node.id);
  });
  document.querySelectorAll('.edge-group').forEach(el => {
    const eid = el.getAttribute('data-edge-id');
    const isConn = connectedEdges.some(e => e.id === eid);
    el.classList.toggle('dimmed', !isConn);
    const anim = el.querySelector('.edge-anim');
    if (anim) {
      anim.setAttribute('stroke-opacity', isConn ? '0.9' : '0');
      anim.classList.toggle('edge-anim-active', isConn);
    }
  });

  const st = getNodeStyle(node);
  const incoming = connectedEdges.filter(e => e.target === node.id).map(e => nodeMap[e.source]?.label).filter(Boolean);
  const outgoing = connectedEdges.filter(e => e.source === node.id).map(e => nodeMap[e.target]?.label).filter(Boolean);

  expStepBadge.textContent = st.kindLabel;
  let html = `
    <div class="exp-block">
      <div class="exp-label">Selected Component</div>
      <div class="exp-value" style="font-weight:700;">${cleanText(node.label) || node.kind}</div>
    </div>
    <div class="exp-io-grid">
      <div class="exp-io-card">
        <div class="exp-label">Input From (${incoming.length})</div>
        <div class="exp-value">${incoming.length ? incoming.map(cleanText).join(', ') : 'Entry / Initial trigger'}</div>
      </div>
      <div class="exp-io-card next">
        <div class="exp-label">Next Destination (${outgoing.length})</div>
        <div class="exp-value">${outgoing.length ? outgoing.map(cleanText).join(', ') : 'Terminal / End state'}</div>
      </div>
    </div>
  `;

  if (node.kind === 'table' && node.rows && node.rows.length) {
    html += `<div class="exp-block"><div class="exp-label">Schema Columns (${node.rows.length})</div><div style="display:flex; flex-direction:column; gap:4px; margin-top:6px;">`;
    node.rows.forEach(r => {
      html += `<div style="display:flex; justify-content:space-between; font-size:11px; padding:3px 0; border-bottom:1px solid var(--border-color);" class="mono">
        <span style="color:var(--text-muted); width:62px;">${r.type}</span>
        <span style="font-weight:600; flex:1;">${r.name}</span>
        ${r.key ? `<span style="color:var(--accent-blue); font-weight:700;">${r.key}</span>` : ''}
      </div>`;
    });
    html += `</div></div>`;
  }
  expBody.innerHTML = html;
}

function clearHighlight() {
  layerPackets.innerHTML = '';
  if (state.packetAnimId) cancelAnimationFrame(state.packetAnimId);
  document.querySelectorAll('.node-group, .edge-group').forEach(el => {
    el.classList.remove('dimmed', 'node-highlighted');
  });
  document.querySelectorAll('.edge-anim').forEach(el => {
    el.setAttribute('stroke-opacity', '0');
    el.classList.remove('edge-anim-active');
  });
}

function applyStepHighlight() {
  if (state.currentStep < 0 || state.currentStep >= state.steps.length) {
    clearHighlight();
    renderExplanationOverview(DIAGRAMS[state.activeDiagramIdx]);
    updateProgressUI();
    return;
  }

  const st = state.steps[state.currentStep];
  document.querySelectorAll('.node-group').forEach(el => {
    const nid = el.getAttribute('data-node-id');
    const active = (nid === st.sourceId || nid === st.targetId);
    el.classList.toggle('dimmed', !active);
    el.classList.toggle('node-highlighted', nid === st.targetId || nid === st.sourceId);
  });

  let activePathEl = null;
  document.querySelectorAll('.edge-group').forEach(el => {
    const eid = el.getAttribute('data-edge-id');
    const isCurrent = eid === st.edgeId;
    el.classList.toggle('dimmed', !isCurrent);
    const anim = el.querySelector('.edge-anim');
    if (anim) {
      anim.setAttribute('stroke-opacity', isCurrent ? '1' : '0');
      anim.classList.toggle('edge-anim-active', isCurrent);
      if (isCurrent) activePathEl = anim;
    }
  });

  // Animate moving packet dot along activePathEl
  layerPackets.innerHTML = '';
  if (state.packetAnimId) cancelAnimationFrame(state.packetAnimId);
  if (activePathEl) {
    const dot = svgEl('circle', { r: 5.5, fill: '#0284c7', stroke: '#ffffff', 'stroke-width': 2 });
    layerPackets.appendChild(dot);
    state.packetOffset = 0;
    let last = performance.now();
    function animPacket(now) {
      const dt = (now - last) / 1000;
      last = now;
      try {
        const len = activePathEl.getTotalLength();
        if (len > 0) {
          state.packetOffset = (state.packetOffset + dt * 0.75 * state.speed) % 1;
          const pt = activePathEl.getPointAtLength(state.packetOffset * len);
          dot.setAttribute('cx', pt.x);
          dot.setAttribute('cy', pt.y);
        }
      } catch (e) {}
      state.packetAnimId = requestAnimationFrame(animPacket);
    }
    state.packetAnimId = requestAnimationFrame(animPacket);
  }

  // Update Step-by-Step Explanation Panel
  expStepBadge.textContent = `Step ${st.stepNum} of ${state.steps.length}`;
  expBody.innerHTML = `
    <div class="exp-block">
      <div class="exp-label">Current Component</div>
      <div class="exp-value" style="font-weight:700; color:var(--accent-blue);">${st.component}</div>
    </div>
    <div class="exp-block">
      <div class="exp-label">What Happens at This Step</div>
      <div class="exp-value">${st.whatHappens}</div>
    </div>
    <div class="exp-io-grid">
      <div class="exp-io-card">
        <div class="exp-label">Input</div>
        <div class="exp-value">${st.input}</div>
      </div>
      <div class="exp-io-card process">
        <div class="exp-label">Process</div>
        <div class="exp-value">${st.process}</div>
      </div>
      <div class="exp-io-card output">
        <div class="exp-label">Output</div>
        <div class="exp-value">${st.output}</div>
      </div>
      <div class="exp-io-card next">
        <div class="exp-label">Next Destination</div>
        <div class="exp-value">${st.nextDestination}</div>
      </div>
    </div>
  `;
  updateProgressUI();
}

function updateProgressUI() {
  const total = state.steps.length;
  const cur = state.currentStep >= 0 ? state.currentStep + 1 : 0;
  lblStepProgress.textContent = `Step ${cur} / ${total}`;
  progressFill.style.width = total > 0 ? `${(cur / total) * 100}%` : '0%';
}

function nextStep() {
  if (!state.steps.length) return;
  state.currentStep = (state.currentStep + 1) % state.steps.length;
  applyStepHighlight();
}

function prevStep() {
  if (!state.steps.length) return;
  state.currentStep = state.currentStep <= 0 ? state.steps.length - 1 : state.currentStep - 1;
  applyStepHighlight();
}

function togglePlay() {
  if (state.isPlaying) {
    stopPlayback();
  } else {
    state.isPlaying = true;
    state.hasStarted = true;
    iconPlay.style.display = 'none';
    iconPause.style.display = 'inline';
    lblPlayBtn.textContent = 'Pause';
    if (state.currentStep < 0) nextStep();
    scheduleTick();
  }
}

function scheduleTick() {
  if (state.playTimer) clearTimeout(state.playTimer);
  if (!state.isPlaying) return;
  state.playTimer = setTimeout(() => {
    nextStep();
    scheduleTick();
  }, 2200 / state.speed);
}

function stopPlayback() {
  state.isPlaying = false;
  if (state.playTimer) clearTimeout(state.playTimer);
  iconPlay.style.display = 'inline';
  iconPause.style.display = 'none';
  lblPlayBtn.textContent = state.hasStarted && state.currentStep >= 0 ? 'Resume' : 'Play';
}

function restartAnimation() {
  stopPlayback();
  state.currentStep = -1;
  state.hasStarted = false;
  lblPlayBtn.textContent = 'Play';
  applyStepHighlight();
}

// Pan & Zoom
function applyTransform() {
  panZoomLayer.setAttribute('transform', `translate(${state.panX}, ${state.panY}) scale(${state.scale})`);
  lblZoom.textContent = `${Math.round(state.scale * 100)}%`;
}

function fitToScreen() {
  const diag = DIAGRAMS[state.activeDiagramIdx];
  const rect = svgViewport.getBoundingClientRect();
  const pad = 56;
  const aw = Math.max(200, rect.width - pad * 2);
  const ah = Math.max(200, rect.height - pad * 2);
  const sx = aw / Math.max(1, diag.width);
  const sy = ah / Math.max(1, diag.height);
  state.scale = Math.min(1.2, Math.max(0.15, Math.min(sx, sy)));
  state.panX = (rect.width - diag.width * state.scale) / 2;
  state.panY = (rect.height - diag.height * state.scale) / 2 + 12;
  applyTransform();
}

svgViewport.addEventListener('mousedown', (e) => {
  state.isDragging = true;
  state.dragStartX = e.clientX - state.panX;
  state.dragStartY = e.clientY - state.panY;
});
window.addEventListener('mousemove', (e) => {
  if (!state.isDragging) return;
  state.panX = e.clientX - state.dragStartX;
  state.panY = e.clientY - state.dragStartY;
  applyTransform();
});
window.addEventListener('mouseup', () => { state.isDragging = false; });
svgViewport.addEventListener('click', () => {
  if (state.currentStep < 0) {
    clearHighlight();
    renderExplanationOverview(DIAGRAMS[state.activeDiagramIdx]);
  }
});
svgViewport.addEventListener('wheel', (e) => {
  e.preventDefault();
  const rect = svgViewport.getBoundingClientRect();
  const mx = e.clientX - rect.left;
  const my = e.clientY - rect.top;
  const factor = e.deltaY < 0 ? 1.12 : 0.89;
  const nextScale = Math.min(3.0, Math.max(0.12, state.scale * factor));
  state.panX = mx - (mx - state.panX) * (nextScale / state.scale);
  state.panY = my - (my - state.panY) * (nextScale / state.scale);
  state.scale = nextScale;
  applyTransform();
}, { passive: false });

// Event Listeners
document.querySelectorAll('.nav-tab').forEach(tab => {
  tab.addEventListener('click', () => {
    const target = tab.getAttribute('data-nav');
    if (target === 'Overview') {
      showOverview('Overview');
    } else {
      const firstIdx = DIAGRAMS.findIndex(d => d.navGroup === target);
      if (firstIdx >= 0) openDiagram(firstIdx);
      else showOverview(target);
    }
  });
});

document.getElementById('btnStartTour').addEventListener('click', () => openDiagram(0));
document.getElementById('btnToggleSidebar').addEventListener('click', () => {
  sidebar.classList.toggle('collapsed');
  setTimeout(fitToScreen, 220);
});
searchInput.addEventListener('input', (e) => renderSidebar(e.target.value));

btnPlayPause.addEventListener('click', togglePlay);
document.getElementById('btnNextStep').addEventListener('click', () => { stopPlayback(); nextStep(); });
document.getElementById('btnPrevStep').addEventListener('click', () => { stopPlayback(); prevStep(); });
document.getElementById('btnRestart').addEventListener('click', restartAnimation);

btnSpeed.addEventListener('click', () => {
  const speeds = [0.5, 1.0, 1.5, 2.0];
  state.speed = speeds[(speeds.indexOf(state.speed) + 1) % speeds.length];
  btnSpeed.textContent = `${state.speed.toFixed(1)}x`;
  if (state.isPlaying) scheduleTick();
});

document.getElementById('btnZoomIn').addEventListener('click', () => { state.scale = Math.min(3.0, state.scale * 1.2); applyTransform(); });
document.getElementById('btnZoomOut').addEventListener('click', () => { state.scale = Math.max(0.12, state.scale * 0.83); applyTransform(); });
document.getElementById('btnFit').addEventListener('click', fitToScreen);

progressTrack.addEventListener('click', (e) => {
  if (!state.steps.length) return;
  stopPlayback();
  const rect = progressTrack.getBoundingClientRect();
  const pct = Math.max(0, Math.min(1, (e.clientX - rect.left) / rect.width));
  state.currentStep = Math.min(state.steps.length - 1, Math.floor(pct * state.steps.length));
  applyStepHighlight();
});

document.getElementById('btnPresentationMode').addEventListener('click', () => {
  if (overviewView.style.display !== 'none') openDiagram(0);
  document.body.classList.add('presentation-mode');
  setTimeout(fitToScreen, 100);
});
document.getElementById('btnExitPresentation').addEventListener('click', () => {
  document.body.classList.remove('presentation-mode');
  setTimeout(fitToScreen, 100);
});

document.getElementById('btnFullscreen').addEventListener('click', () => {
  try {
    if (!document.fullscreenElement) document.documentElement.requestFullscreen();
    else document.exitFullscreen();
  } catch (e) {}
});

window.addEventListener('keydown', (e) => {
  if (e.target.tagName === 'INPUT') return;
  if (e.code === 'Escape') {
    document.body.classList.remove('presentation-mode');
    setTimeout(fitToScreen, 100);
  }
  if (viewerView.style.display !== 'none') {
    if (e.code === 'Space') { e.preventDefault(); togglePlay(); }
    if (e.code === 'ArrowRight') { stopPlayback(); nextStep(); }
    if (e.code === 'ArrowLeft') { stopPlayback(); prevStep(); }
  }
});

window.addEventListener('resize', () => {
  if (viewerView.style.display !== 'none') fitToScreen();
});

// Initialize
window.addEventListener('load', () => {
  showOverview('Overview');
});
