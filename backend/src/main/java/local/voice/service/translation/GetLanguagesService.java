package local.voice.service.translation;

import local.voice.base.service.BaseService;
import local.voice.controller.translation.dto.LanguageCatalogDto;
import local.voice.worker.translation.LanguageCatalogWorker;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

@Service
@RequiredArgsConstructor
public class GetLanguagesService extends BaseService<Void, LanguageCatalogDto> {
    private final LanguageCatalogWorker languageCatalogWorker;

    @Override
    protected LanguageCatalogDto processData(final Void input) {
        return languageCatalogWorker.catalog();
    }
}
