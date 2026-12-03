import 'package:equatable/equatable.dart';

import '../../models/encounter_model.dart';

/// Clinical Encounter States။
sealed class EncounterState extends Equatable {
  const EncounterState();
  @override
  List<Object?> get props => [];
}

class EncounterInitial extends EncounterState {
  const EncounterInitial();
}

class EncounterLoading extends EncounterState {
  const EncounterLoading();
}

class EncounterLoaded extends EncounterState {
  const EncounterLoaded({
    required this.encounters,
    this.selectedEncounter,
    this.noticeMessage,
  });
  final List<EncounterModel> encounters;
  final EncounterModel? selectedEncounter;
  final String? noticeMessage;
  @override
  List<Object?> get props => [encounters, selectedEncounter, noticeMessage];
}

class EncounterError extends EncounterState {
  const EncounterError(this.message);
  final String message;
  @override
  List<Object?> get props => [message];
}
