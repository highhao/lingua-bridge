package local.voice.controller.translation.dto;

import java.util.List;

import local.voice.enums.TargetLanguage;

public record LanguageCatalogDto(String capabilityStatus, List<SourceDto> sourceLanguages,
                                 List<TargetDto> targetLanguages) {
    public record SourceDto(String code, String name) {
    }

    public record TargetDto(TargetLanguage id, String code, String name, String sourceCode, String sourceName, boolean available,
                            boolean speechOutputAvailable, String reason) {
    }
}
