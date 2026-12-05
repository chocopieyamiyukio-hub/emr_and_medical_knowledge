import 'package:dio/dio.dart';
import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../constants/api_endpoints.dart';
import '../../constants/app_colors.dart';
import '../../constants/app_strings.dart';
import '../../logic/pharmacy/inventory_cubit.dart';
import '../../logic/pharmacy/inventory_state.dart';
import '../../models/medicine_model.dart';
import '../../models/user_model.dart';
import '../../services/dio_client_service.dart';

/// Medicine Catalog, Low-Stock Alerts နှင့် Batch/Expiry Screen (FR-PHARM)။
class PharmacyScreen extends StatefulWidget {
  const PharmacyScreen({
    super.key,
    required this.currentUser,
    required this.lang,
  });

  final UserModel currentUser;
  final String lang;

  @override
  State<PharmacyScreen> createState() => _PharmacyScreenState();
}

class _PharmacyScreenState extends State<PharmacyScreen> {
  bool _lowStockOnly = false;

  @override
  void initState() {
    super.initState();
    context.read<InventoryCubit>().loadMedicines(lowStockOnly: _lowStockOnly);
  }

  Future<void> _createMedicineDialog() async {
    final nameCtrl = TextEditingController();
    final genericCtrl = TextEditingController();
    final strengthCtrl = TextEditingController(text: '500mg');
    final formCtrl = TextEditingController(text: 'Tablet');
    final unitCtrl = TextEditingController(text: 'tablet');
    final priceCtrl = TextEditingController(text: '150.00');
    final reorderCtrl = TextEditingController(text: '10');
    final initQtyCtrl = TextEditingController(text: '0');
    final batchCtrl = TextEditingController();
    final expCtrl = TextEditingController();
    final formKey = GlobalKey<FormState>();

    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Add Medicine to Catalog (Admin)'),
        content: SingleChildScrollView(
          child: Form(
            key: formKey,
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                TextFormField(
                  controller: nameCtrl,
                  decoration: const InputDecoration(labelText: 'Brand / Display Name *'),
                  validator: (v) => (v == null || v.trim().isEmpty) ? 'Required' : null,
                ),
                TextFormField(
                  controller: genericCtrl,
                  decoration: const InputDecoration(labelText: 'Generic Name *'),
                  validator: (v) => (v == null || v.trim().isEmpty) ? 'Required' : null,
                ),
                TextFormField(
                  controller: strengthCtrl,
                  decoration: const InputDecoration(labelText: 'Strength * (e.g. 500mg)'),
                  validator: (v) => (v == null || v.trim().isEmpty) ? 'Required' : null,
                ),
                TextFormField(
                  controller: formCtrl,
                  decoration: const InputDecoration(labelText: 'Formulation * (e.g. Tablet)'),
                  validator: (v) => (v == null || v.trim().isEmpty) ? 'Required' : null,
                ),
                TextFormField(
                  controller: unitCtrl,
                  decoration: const InputDecoration(labelText: 'Dispense Unit *'),
                  validator: (v) => (v == null || v.trim().isEmpty) ? 'Required' : null,
                ),
                TextFormField(
                  controller: priceCtrl,
                  keyboardType: const TextInputType.numberWithOptions(decimal: true),
                  decoration: const InputDecoration(labelText: 'Unit Price (NUMERIC 12,2)'),
                ),
                TextFormField(
                  controller: reorderCtrl,
                  keyboardType: TextInputType.number,
                  decoration: const InputDecoration(labelText: 'Reorder Level'),
                ),
                TextFormField(
                  controller: initQtyCtrl,
                  keyboardType: TextInputType.number,
                  decoration: const InputDecoration(labelText: 'Initial Stock Qty'),
                ),
                TextFormField(
                  controller: batchCtrl,
                  decoration: const InputDecoration(labelText: 'Initial Batch Number (Optional)'),
                ),
                TextFormField(
                  controller: expCtrl,
                  decoration: const InputDecoration(labelText: 'Expiry YYYY-MM-DD (Optional)'),
                  validator: (v) {
                    if (v == null || v.trim().isEmpty) return null;
                    return AppStrings.isValidIsoDate(v) ? null : 'YYYY-MM-DD ပုံစံထည့်ပါ';
                  },
                ),
              ],
            ),
          ),
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx, false), child: const Text('Cancel')),
          FilledButton(
            onPressed: () {
              if (formKey.currentState!.validate()) Navigator.pop(ctx, true);
            },
            child: const Text('Create Medicine'),
          ),
        ],
      ),
    );

    if (ok != true || !mounted) return;

    final dioClient = context.read<DioClientService>();
    final messenger = ScaffoldMessenger.of(context);
    final invCubit = context.read<InventoryCubit>();
    try {
      final batchNum = batchCtrl.text.trim();
      final expDate = expCtrl.text.trim();
      await dioClient.client.post<Map<String, dynamic>>(
        ApiEndpoints.medicines,
        data: {
          'name': nameCtrl.text.trim(),
          'generic_name': genericCtrl.text.trim(),
          'strength': strengthCtrl.text.trim(),
          'formulation': formCtrl.text.trim(),
          'unit': unitCtrl.text.trim().isEmpty ? 'tablet' : unitCtrl.text.trim(),
          'unit_price': priceCtrl.text.trim().isEmpty ? '0.00' : priceCtrl.text.trim(),
          'reorder_level': int.tryParse(reorderCtrl.text.trim()) ?? 10,
          'initial_stock_qty': int.tryParse(initQtyCtrl.text.trim()) ?? 0,
          if (batchNum.isNotEmpty) 'batch_number': batchNum,
          if (expDate.isNotEmpty) 'expiry_date': expDate,
        },
      );
      if (!mounted) return;
      messenger.showSnackBar(const SnackBar(content: Text('ဆေးဝါး Catalog အသစ်ထည့်သွင်းပြီးပါပြီ။')));
      await invCubit.loadMedicines(lowStockOnly: _lowStockOnly);
    } on DioException catch (e) {
      if (!mounted) return;
      messenger.showSnackBar(SnackBar(content: Text(dioClient.parseError(e).message)));
    }
  }

  Future<void> _adjustStockDialog(MedicineModel med) async {
    String? selectedBatchId;
    final deltaCtrl = TextEditingController();
    final reasonCtrl = TextEditingController();

    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setLocal) => AlertDialog(
          title: Text('Adjust Stock: ${med.name}'),
          content: SingleChildScrollView(
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                if (med.batches.isNotEmpty)
                  DropdownButtonFormField<String?>(
                    initialValue: selectedBatchId,
                    isExpanded: true,
                    decoration: const InputDecoration(labelText: 'Batch (Optional)'),
                    items: [
                      const DropdownMenuItem<String?>(
                        value: null,
                        child: Text('General Stock (No Specific Batch)'),
                      ),
                      ...med.batches.map(
                        (b) => DropdownMenuItem<String?>(
                          value: b.id,
                          child: Text('${b.batchNumber} (${b.batchQty}, Exp ${b.expiryDate})'),
                        ),
                      ),
                    ],
                    onChanged: (v) => setLocal(() => selectedBatchId = v),
                  ),
                TextField(
                  controller: deltaCtrl,
                  keyboardType: const TextInputType.numberWithOptions(signed: true),
                  decoration: const InputDecoration(
                    labelText: 'Quantity Delta (e.g. -5 or 10, != 0)',
                  ),
                ),
                TextField(
                  controller: reasonCtrl,
                  decoration: const InputDecoration(
                    labelText: 'Audit Reason (Required, >=3 chars)',
                  ),
                ),
              ],
            ),
          ),
          actions: [
            TextButton(onPressed: () => Navigator.pop(ctx, false), child: const Text('Cancel')),
            FilledButton(onPressed: () => Navigator.pop(ctx, true), child: const Text('Apply Adjust')),
          ],
        ),
      ),
    );

    if (ok != true || !mounted) return;
    final delta = int.tryParse(deltaCtrl.text.trim()) ?? 0;
    final reason = reasonCtrl.text.trim();
    if (delta == 0 || reason.length < 3) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Quantity Delta (သုညမဟုတ်) နှင့် Audit Reason ထည့်ပါ။')),
      );
      return;
    }

    final dioClient = context.read<DioClientService>();
    final messenger = ScaffoldMessenger.of(context);
    final invCubit = context.read<InventoryCubit>();
    try {
      await dioClient.client.post<Map<String, dynamic>>(
        ApiEndpoints.inventoryAdjust,
        data: {
          'medicine_id': med.id,
          'batch_id': ?selectedBatchId,
          'qty_delta': delta,
          'reason': reason,
        },
      );
      if (!mounted) return;
      messenger.showSnackBar(const SnackBar(content: Text('Audited Stock Adjustment ပြီးစီးပါပြီ။')));
      await invCubit.loadMedicines(lowStockOnly: _lowStockOnly);
    } on DioException catch (e) {
      if (!mounted) return;
      messenger.showSnackBar(SnackBar(content: Text(dioClient.parseError(e).message)));
    }
  }

  Future<void> _restockDialog(String medicineId, String medicineName) async {
    final formKey = GlobalKey<FormState>();
    final batchCtrl = TextEditingController(text: 'BATCH-2027');
    final expCtrl = TextEditingController(text: '2027-12-31');
    final qtyCtrl = TextEditingController(text: '50');
    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: Text('Restock: $medicineName'),
        content: Form(
          key: formKey,
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              TextFormField(
                controller: batchCtrl,
                decoration: const InputDecoration(labelText: 'Batch Number'),
                validator: (v) => (v == null || v.trim().isEmpty) ? 'Batch Number ထည့်ပါ' : null,
              ),
              TextFormField(
                controller: expCtrl,
                decoration: const InputDecoration(labelText: 'Expiry (YYYY-MM-DD)'),
                validator: (v) =>
                    !AppStrings.isValidIsoDate(v) ? 'YYYY-MM-DD ပုံစံမှန်ကန်စွာ ထည့်ပါ' : null,
              ),
              TextFormField(
                controller: qtyCtrl,
                keyboardType: TextInputType.number,
                decoration: const InputDecoration(labelText: 'Quantity (>0)'),
                validator: (v) {
                  final q = int.tryParse(v?.trim() ?? '');
                  return (q == null || q <= 0) ? '0 ထက်ကြီးသော အရေအတွက်ထည့်ပါ' : null;
                },
              ),
            ],
          ),
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx, false), child: const Text('Cancel')),
          FilledButton(
            onPressed: () {
              if (formKey.currentState!.validate()) Navigator.pop(ctx, true);
            },
            child: const Text('Restock'),
          ),
        ],
      ),
    );
    if (ok == true && mounted) {
      context.read<InventoryCubit>().restock(
            medicineId: medicineId,
            batchNumber: batchCtrl.text.trim(),
            expiryDate: expCtrl.text.trim(),
            quantity: int.parse(qtyCtrl.text.trim()),
            lowStockOnly: _lowStockOnly,
          );
    }
  }

  @override
  Widget build(BuildContext context) {
    final isAdmin = widget.currentUser.hasRole('ADMIN');
    return Column(
      children: [
        Padding(
          padding: const EdgeInsets.all(12),
          child: Row(
            children: [
              FilterChip(
                label: const Text('Low-Stock Only'),
                selected: _lowStockOnly,
                onSelected: (v) {
                  setState(() => _lowStockOnly = v);
                  context.read<InventoryCubit>().loadMedicines(lowStockOnly: v);
                },
              ),
              const Spacer(),
              if (isAdmin)
                FilledButton.icon(
                  onPressed: _createMedicineDialog,
                  icon: const Icon(Icons.add),
                  label: const Text('Add Medicine'),
                ),
              IconButton(
                icon: const Icon(Icons.refresh),
                onPressed: () => context
                    .read<InventoryCubit>()
                    .loadMedicines(lowStockOnly: _lowStockOnly),
              ),
            ],
          ),
        ),
        Expanded(
          child: BlocBuilder<InventoryCubit, InventoryState>(
            builder: (context, state) {
              if (state is InventoryLoading) {
                return const Center(child: CircularProgressIndicator());
              }
              if (state is InventoryError) {
                return Center(
                  child: Text(state.message, style: const TextStyle(color: AppColors.dangerRed)),
                );
              }
              if (state is InventoryLoaded) {
                return ListView(
                  padding: const EdgeInsets.symmetric(horizontal: 12),
                  children: state.medicines
                      .map(
                        (m) => Card(
                          margin: const EdgeInsets.only(bottom: 10),
                          child: Padding(
                            padding: const EdgeInsets.all(12),
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Row(
                                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                                  children: [
                                    Expanded(
                                      child: Text(
                                        '${m.name} (${m.genericName}) ${m.strength}',
                                        style: Theme.of(context).textTheme.titleMedium,
                                      ),
                                    ),
                                    if (m.lowStockAlert)
                                      const Chip(
                                        avatar: Icon(Icons.warning_amber, size: 16, color: AppColors.dangerRed),
                                        label: Text('LOW STOCK', style: TextStyle(color: AppColors.dangerRed)),
                                      ),
                                  ],
                                ),
                                Text(
                                  '${m.formulation} · Price: ${m.unitPrice} / ${m.unit} · Stock: ${m.stockQty}',
                                ),
                                ...m.batches.map(
                                  (b) => Row(
                                    children: [
                                      Icon(
                                        b.isExpired ? Icons.dangerous : Icons.inventory_2_outlined,
                                        size: 16,
                                        color: b.isExpired ? AppColors.dangerRed : AppColors.clinicalPrimary,
                                      ),
                                      const SizedBox(width: 6),
                                      Text(
                                        'Batch ${b.batchNumber}: ${b.batchQty} (Exp: ${b.expiryDate})'
                                        '${b.isExpired ? " [EXPIRED]" : ""}',
                                        style: TextStyle(
                                          color: b.isExpired ? AppColors.dangerRed : null,
                                          fontSize: 12,
                                        ),
                                      ),
                                    ],
                                  ),
                                ),
                                if (isAdmin)
                                  Align(
                                    alignment: Alignment.centerRight,
                                    child: Wrap(
                                      spacing: 8,
                                      children: [
                                        TextButton.icon(
                                          onPressed: () => _adjustStockDialog(m),
                                          icon: const Icon(Icons.tune),
                                          label: const Text('Adjust Stock'),
                                        ),
                                        TextButton.icon(
                                          onPressed: () => _restockDialog(m.id, m.name),
                                          icon: const Icon(Icons.add_shopping_cart),
                                          label: const Text('Restock Batch'),
                                        ),
                                      ],
                                    ),
                                  ),
                              ],
                            ),
                          ),
                        ),
                      )
                      .toList(),
                );
              }
              return const SizedBox.shrink();
            },
          ),
        ),
      ],
    );
  }
}
