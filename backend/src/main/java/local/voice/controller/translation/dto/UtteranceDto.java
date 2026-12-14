package local.voice.controller.translation.dto;

import java.util.UUID;
import local.voice.enums.TargetLanguage;

/** 段落建立時綁定的目標語言。 */
public record UtteranceDto(UUID id, UUID sessionId, TargetLanguage targetLanguage) {
}
