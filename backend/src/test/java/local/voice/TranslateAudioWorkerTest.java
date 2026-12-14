package local.voice;

import java.io.IOException;
import java.util.UUID;
import local.voice.base.exception.BusinessException;
import local.voice.controller.translation.dto.UtteranceDto;
import local.voice.enums.TargetLanguage;
import local.voice.worker.translation.LanguageCatalogWorker;
import local.voice.worker.translation.SessionEventsWorker;
import local.voice.worker.translation.SessionWorker;
import local.voice.worker.translation.SpeechWorker;
import local.voice.worker.translation.TranslateAudioWorker;
import org.junit.jupiter.api.Test;
import org.springframework.mock.web.MockMultipartFile;
import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;

class TranslateAudioWorkerTest {
    @Test
    void failedSpeechReleasesPermitAndReportsFailure() throws Exception {
        final var sessions = mock(SessionWorker.class);
        final var speech = mock(SpeechWorker.class);
        final var languages = mock(LanguageCatalogWorker.class);
        final var events = mock(SessionEventsWorker.class);
        final var id = UUID.randomUUID();
        final var audio = new MockMultipartFile("audio", new byte[]{1, 2});
        when(sessions.begin(id)).thenReturn(new UtteranceDto(UUID.randomUUID(), id, TargetLanguage.EN));
        when(languages.supports(TargetLanguage.EN)).thenReturn(true);
        when(speech.translate(any(byte[].class), eq(TargetLanguage.EN)))
                .thenThrow(new IOException()).thenReturn(new SpeechWorker.SpeechResult("你好", "Hello"));
        final var worker = new TranslateAudioWorker(sessions, speech, languages, events);

        assertThrows(BusinessException.class, () -> worker.translate(id, audio));
        assertEquals("Hello", worker.translate(id, audio).translatedText());
        verify(events).publish("status", "failed");
        verify(events).publish("status", "completed");
    }
}
