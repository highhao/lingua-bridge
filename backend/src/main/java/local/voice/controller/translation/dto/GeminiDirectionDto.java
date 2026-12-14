package local.voice.controller.translation.dto;

import local.voice.enums.GeminiDirection;

public record GeminiDirectionDto(GeminiDirection id, String name, String targetCode) {
}
