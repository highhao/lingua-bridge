package local.voice.worker.translation;

import java.util.Arrays;
import java.util.List;

import local.voice.controller.translation.dto.LanguageCatalogDto;
import local.voice.enums.SourceLanguage;
import local.voice.enums.TargetLanguage;
import org.springframework.stereotype.Component;

/**
 * 集中描述已配置的語言組合；資源存在不代表品質或推論已驗證。
 */
@Component
public class LanguageCatalogWorker {
    private final SpeechWorker speechWorker;

    public LanguageCatalogWorker(final SpeechWorker speechWorker) {
        this.speechWorker = speechWorker;
    }

    public boolean supports(final TargetLanguage language) {
        return speechWorker.configuredLanguagePairs().contains(language.getSource().getCode() + "|" + language.getCode());
    }

    public LanguageCatalogDto catalog() {
        final var sources = Arrays.stream(SourceLanguage.values())
                .map(language -> new LanguageCatalogDto.SourceDto(language.getCode(), language.getDisplayName()))
                .toList();
        final var pairs = speechWorker.configuredLanguagePairs();
        final List<LanguageCatalogDto.TargetDto> targets = Arrays.stream(TargetLanguage.values()).map(language -> {
            final boolean available = pairs.contains(language.getSource().getCode() + "|" + language.getCode());
            final String reason = available ? null : "尚未配置或偵測到所需模型與語言包";
            return new LanguageCatalogDto.TargetDto(language, language.getCode(), language.getDisplayName(), language.getSource().getCode(), language.getSource().getDisplayName(), available, false, reason);
        }).toList();
        return new LanguageCatalogDto("資源設定檢查，非推論品質保證", sources, targets);
    }
}
