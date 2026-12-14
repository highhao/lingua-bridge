package local.voice.service.translation;

import local.voice.base.service.BaseService;
import local.voice.controller.translation.dto.SessionDto;
import local.voice.enums.TargetLanguage;
import local.voice.worker.translation.SessionWorker;
import local.voice.worker.translation.LanguageCatalogWorker;
import local.voice.base.exception.BusinessException;
import local.voice.enums.ErrorCodeEnum;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

/** 建立本機示範會話。 */
@Service
@RequiredArgsConstructor
public class CreateSessionService extends BaseService<TargetLanguage, SessionDto> {
    private final SessionWorker sessionWorker;
    private final LanguageCatalogWorker languageCatalogWorker;

    @Override
    protected SessionDto processData(final TargetLanguage language) {
        if (!languageCatalogWorker.supports(language)) {
            throw new BusinessException(ErrorCodeEnum.LANGUAGE_UNAVAILABLE);
        }
        return sessionWorker.create(language);
    }
}
