package local.voice.controller.translation.dto;

import java.util.UUID;
import local.voice.enums.TargetLanguage;

/** 本機示範會話與目前目標語言。 */
public record SessionDto(UUID id, TargetLanguage targetLanguage) {
}
