package local.voice.service.translation;

import java.util.UUID;

import local.voice.base.dto.ResponseDto;
import local.voice.base.service.BaseService;
import local.voice.controller.translation.dto.SessionDto;
import local.voice.enums.TargetLanguage;
import local.voice.worker.translation.SessionEventsWorker;
import local.voice.worker.translation.SessionWorker;
import local.voice.worker.translation.LanguageCatalogWorker;
import local.voice.base.exception.BusinessException;
import local.voice.enums.ErrorCodeEnum;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

/**
 * 目標語言從下一段生效。
 */
@Service
@RequiredArgsConstructor
public class ChangeLanguageService extends BaseService<ChangeLanguageService.Input, SessionDto> {
    private final SessionWorker sessionWorker;
    private final SessionEventsWorker eventsWorker;
    private final LanguageCatalogWorker languageCatalogWorker;

    public ResponseDto<SessionDto> request(final UUID id, final TargetLanguage language) {
        return super.request(new Input(id, language));
    }

    @Override
    protected SessionDto processData(final Input input) {
        if (!languageCatalogWorker.supports(input.language())) {
            throw new BusinessException(ErrorCodeEnum.LANGUAGE_UNAVAILABLE);
        }
        final SessionDto result = sessionWorker.change(input.id(), input.language());
        eventsWorker.publish("language", result);
        return result;
    }

    record Input(UUID id, TargetLanguage language) {
    }
}
