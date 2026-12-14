package local.voice;

import local.voice.enums.TargetLanguage;
import local.voice.worker.translation.LanguageCatalogWorker;
import local.voice.worker.translation.SpeechWorker;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.*;

class LanguageCatalogWorkerTest {
    @Test void onlyConfiguredLanguagesAreAvailable() {
        var speech = mock(SpeechWorker.class);
        when(speech.configuredLanguagePairs()).thenReturn(java.util.Set.of("zh-TW|en"));
        var catalog = new LanguageCatalogWorker(speech);
        assertTrue(catalog.supports(TargetLanguage.EN));
        assertFalse(catalog.supports(TargetLanguage.JA));
        var dto = catalog.catalog();
        assertTrue(dto.targetLanguages().stream().anyMatch(item -> item.id() == TargetLanguage.EN && item.available()));
        assertTrue(dto.targetLanguages().stream().anyMatch(item -> item.id() == TargetLanguage.JA && !item.available()));
    }
    @Test void missingResourcesMakeEnglishUnavailable() {
        var speech = mock(SpeechWorker.class);
        assertFalse(new LanguageCatalogWorker(speech).supports(TargetLanguage.EN));
    }
}
