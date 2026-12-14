package local.voice.controller.translation.dio;

import jakarta.validation.constraints.NotNull;
import local.voice.enums.TargetLanguage;

/** 會話目標語言設定。 */
public record LanguageDio(@NotNull TargetLanguage targetLanguage) {
}
