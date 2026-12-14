package local.voice.controller.translation.dto;

/** 短音訊處理結果；僅存在會話請求期間。 */
public record TranslationDto(UtteranceDto utterance, String sourceText, String translatedText) {
}
