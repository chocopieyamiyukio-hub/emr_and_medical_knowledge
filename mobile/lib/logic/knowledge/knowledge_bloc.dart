import 'package:flutter_bloc/flutter_bloc.dart';

import '../../repositories/knowledge_repository.dart';
import '../../services/dio_client_service.dart';
import 'knowledge_event.dart';
import 'knowledge_state.dart';

/// Bilingual Medical Knowledge Hub BLoC (Categories, FTS5 Search, Offline Packs & Withdrawal Sync)။
class KnowledgeBloc extends Bloc<KnowledgeEvent, KnowledgeState> {
  KnowledgeBloc({required KnowledgeRepository knowledgeRepository})
      : _repo = knowledgeRepository,
        super(const KnowledgeInitial()) {
    on<KnowledgeHubLoaded>(_onLoad);
    on<KnowledgeSearched>(_onSearch);
    on<KnowledgePackDownloaded>(_onDownloadPack);
    on<KnowledgeArticleSavedOffline>(_onSaveOffline);
    on<KnowledgeBookmarkToggled>(_onToggleBookmark);
    on<KnowledgeDeltaSynced>(_onSyncDelta);
  }

  final KnowledgeRepository _repo;

  Future<void> _onLoad(
    KnowledgeHubLoaded event,
    Emitter<KnowledgeState> emit,
  ) async {
    emit(const KnowledgeLoading());
    try {
      final cats = await _repo.listCategories();
      final articles = await _repo.listArticles(
        categorySlug: event.categorySlug,
        languageCode: event.languageCode,
      );
      final packs = await _repo.listPacks();
      emit(KnowledgeLoaded(categories: cats, articles: articles, packs: packs));
    } on ApiException catch (e) {
      emit(KnowledgeError(e.message));
    } catch (e) {
      emit(KnowledgeError(e.toString()));
    }
  }

  Future<void> _onSearch(
    KnowledgeSearched event,
    Emitter<KnowledgeState> emit,
  ) async {
    final prev = state;
    final cats = prev is KnowledgeLoaded ? prev.categories : await _repo.listCategories();
    final packs = prev is KnowledgeLoaded ? prev.packs : await _repo.listPacks();
    emit(const KnowledgeLoading());
    try {
      final results = await _repo.searchArticles(
        query: event.query,
        languageCode: event.languageCode,
      );
      emit(KnowledgeLoaded(categories: cats, articles: results, packs: packs));
    } catch (e) {
      emit(KnowledgeError(e.toString()));
    }
  }

  Future<void> _onDownloadPack(
    KnowledgePackDownloaded event,
    Emitter<KnowledgeState> emit,
  ) async {
    final prev = state;
    try {
      final count = await _repo.downloadPack(event.packId);
      final cachedIds = await _repo.getCachedVersionIds();
      if (prev is KnowledgeLoaded) {
        final updatedArticles = prev.articles
            .map(
              (a) => cachedIds.contains(a.versionId)
                  ? a.copyWith(isCachedOffline: true)
                  : a,
            )
            .toList();
        emit(KnowledgeLoaded(
          categories: prev.categories,
          articles: updatedArticles,
          packs: prev.packs,
          noticeMessage: 'Offline Pack ($count articles) SHA-256 စစ်ဆေးပြီး ဒေါင်းလုဒ်ဆွဲပြီးပါပြီ။',
        ));
      }
    } on ApiException catch (e) {
      emit(KnowledgeError(e.message));
    } catch (e) {
      emit(KnowledgeError(e.toString()));
    }
  }

  Future<void> _onSaveOffline(
    KnowledgeArticleSavedOffline event,
    Emitter<KnowledgeState> emit,
  ) async {
    final prev = state;
    try {
      await _repo.saveArticleOffline(event.article);
      if (prev is KnowledgeLoaded) {
        final updated = prev.articles
            .map(
              (a) => a.versionId == event.article.versionId
                  ? a.copyWith(isCachedOffline: true)
                  : a,
            )
            .toList();
        emit(KnowledgeLoaded(
          categories: prev.categories,
          articles: updated,
          packs: prev.packs,
          noticeMessage: 'ဆောင်းပါးကို Offline ဖတ်ရှုနိုင်ရန် သိမ်းဆည်းပြီးပါပြီ။',
        ));
      }
    } catch (e) {
      emit(KnowledgeError(e.toString()));
    }
  }

  Future<void> _onToggleBookmark(
    KnowledgeBookmarkToggled event,
    Emitter<KnowledgeState> emit,
  ) async {
    final prev = state;
    try {
      await _repo.toggleBookmark(event.articleId, event.bookmarked);
      if (prev is KnowledgeLoaded) {
        final updated = prev.articles
            .map(
              (a) => a.articleId == event.articleId
                  ? a.copyWith(isBookmarked: event.bookmarked)
                  : a,
            )
            .toList();
        emit(KnowledgeLoaded(
          categories: prev.categories,
          articles: updated,
          packs: prev.packs,
        ));
      }
    } catch (e) {
      emit(KnowledgeError(e.toString()));
    }
  }

  Future<void> _onSyncDelta(
    KnowledgeDeltaSynced event,
    Emitter<KnowledgeState> emit,
  ) async {
    try {
      final count = await _repo.syncKnowledgeDelta();
      final cats = await _repo.listCategories();
      final articles = await _repo.listArticles();
      final packs = await _repo.listPacks();
      emit(KnowledgeLoaded(
        categories: cats,
        articles: articles,
        packs: packs,
        noticeMessage: 'Knowledge Delta Sync ပြီးစီးပါပြီ ($count updates)။',
      ));
    } on ApiException catch (e) {
      emit(KnowledgeError(e.message));
    } catch (e) {
      emit(KnowledgeError(e.toString()));
    }
  }
}
