package local.voice.worker.translation;

import java.io.IOException;
import java.util.UUID;
import java.util.concurrent.Semaphore;

import local.voice.base.exception.BusinessException;
import local.voice.controller.translation.dto.TranslationDto;
import local.voice.enums.ErrorCodeEnum;
import local.voice.enums.TargetLanguage;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Component;
import org.springframework.web.multipart.MultipartFile;

@Component
@RequiredArgsConstructor
public class TranslateAudioWorker {
    private static final long MAX_AUDIO_BYTES = 350_000;
    private final SessionWorker sessionWorker;
    private final SpeechWorker speechWorker;
    private final LanguageCatalogWorker languageCatalogWorker;
    private final SessionEventsWorker eventsWorker;
    private final Semaphore permits = new Semaphore(1);

    public TranslationDto translate(final UUID sessionId, final MultipartFile audio) {
        validateAudio(audio);
        acquirePermit();
        try {
            return translateWithPermit(sessionId, audio);
        } catch (RuntimeException error) {
            eventsWorker.publish("status", "failed");
            throw error;
        } finally {
            permits.release();
        }
    }

    private void validateAudio(final MultipartFile audio) {
        if (audio.isEmpty() || audio.getSize() > MAX_AUDIO_BYTES) {
            throw new BusinessException(ErrorCodeEnum.INVALID_REQUEST);
        }
    }

    private void acquirePermit() {
        if (!permits.tryAcquire()) {
            throw new BusinessException(ErrorCodeEnum.SPEECH_BUSY);
        }
    }

    private TranslationDto translateWithPermit(final UUID sessionId, final MultipartFile audio) {
        final var utterance = sessionWorker.begin(sessionId);
        validateLanguage(utterance.targetLanguage());
        eventsWorker.publish("status", "processing");
        final var result = translateSpeech(audio, utterance.targetLanguage());
        eventsWorker.publish("status", "completed");
        return new TranslationDto(utterance, result.sourceText(), result.translatedText());
    }

    private void validateLanguage(final TargetLanguage language) {
        if (!languageCatalogWorker.supports(language)) {
            throw new BusinessException(ErrorCodeEnum.LANGUAGE_UNAVAILABLE);
        }
    }

    private SpeechWorker.SpeechResult translateSpeech(final MultipartFile audio, final TargetLanguage language) {
        try {
            return speechWorker.translate(audio.getBytes(), language);
        } catch (InterruptedException error) {
            Thread.currentThread().interrupt();
            throw new BusinessException(ErrorCodeEnum.SPEECH_FAILED);
        } catch (IOException error) {
            throw new BusinessException(ErrorCodeEnum.SPEECH_FAILED);
        }
    }
}
