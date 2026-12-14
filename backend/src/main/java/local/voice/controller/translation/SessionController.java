package local.voice.controller.translation;

import java.util.UUID;

import jakarta.validation.Valid;
import local.voice.base.dto.ResponseDto;
import local.voice.controller.translation.dio.LanguageDio;
import local.voice.controller.translation.dto.SessionDto;
import local.voice.controller.translation.dto.UtteranceDto;
import local.voice.controller.translation.dto.TranslationDto;
import local.voice.service.translation.ChangeLanguageService;
import local.voice.service.translation.CloseSessionService;
import local.voice.service.translation.CreateSessionService;
import local.voice.service.translation.CreateUtteranceService;
import local.voice.service.translation.TranslateAudioService;
import local.voice.service.translation.SubscribeSessionEventsService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.responses.ApiResponse;
import io.swagger.v3.oas.annotations.media.Content;
import io.swagger.v3.oas.annotations.security.SecurityRequirement;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;
import org.springframework.web.bind.annotation.RequestPart;
import org.springframework.web.multipart.MultipartFile;

/**
 * 本機示範會話 API。
 */
@RequiredArgsConstructor
@SecurityRequirement(name = "localToken")
@Tag(name = "Translation Session", description = "翻譯會話與目標語言設定")
@RequestMapping("/api/v1/sessions")
@ApiResponse(responseCode = "403", description = "本機憑證、來源或主機驗證失敗", content = @Content)
@ApiResponse(responseCode = "200", description = "成功", useReturnTypeSchema = true)
@RestController
public class SessionController {
    private final CreateSessionService createSessionService;
    private final ChangeLanguageService changeLanguageService;
    private final CreateUtteranceService createUtteranceService;
    private final CloseSessionService closeSessionService;
    private final TranslateAudioService translateAudioService;
    private final SubscribeSessionEventsService subscribeSessionEventsService;

    @PostMapping
    @Operation(summary = "建立示範會話", description = "建立單一本機會話並指定目標語言。")
    @ApiResponse(responseCode = "400", description = "SYS_002 請求格式、識別碼或音訊不合法")
    @ApiResponse(responseCode = "409", description = "SESSION_002 已有本機會話")
    @ApiResponse(responseCode = "422", description = "LANG_001 語言尚未配置")
    public ResponseDto<SessionDto> create(@Valid @RequestBody final LanguageDio input) {
        return createSessionService.request(input.targetLanguage());
    }

    @PutMapping("/{id}/target-language")
    @Operation(summary = "變更目標語言", description = "新設定由下一段開始生效。")
    @ApiResponse(responseCode = "400", description = "SYS_002 請求格式、識別碼或音訊不合法")
    @ApiResponse(responseCode = "404", description = "SESSION_001 會話不存在或已結束")
    @ApiResponse(responseCode = "422", description = "LANG_001 語言尚未配置")
    public ResponseDto<SessionDto> change(@PathVariable final UUID id, @Valid @RequestBody final LanguageDio input) {
        return changeLanguageService.request(id, input.targetLanguage());
    }

    @GetMapping(value = "/events", produces = MediaType.TEXT_EVENT_STREAM_VALUE)
    @Operation(summary = "訂閱本機會話狀態", description = "透過 SSE 推送已確認的語言變更。")
    public SseEmitter events() {
        return subscribeSessionEventsService.request();
    }

    @PostMapping("/{id}/utterances")
    @Operation(summary = "建立示範段落", description = "段落記錄建立時的目標語言；目前不處理音訊。")
    @ApiResponse(responseCode = "400", description = "SYS_002 請求格式、識別碼或音訊不合法")
    @ApiResponse(responseCode = "404", description = "SESSION_001 會話不存在或已結束")
    public ResponseDto<UtteranceDto> begin(@PathVariable final UUID id) {
        return createUtteranceService.request(id);
    }

    @PostMapping(value = "/{id}/translate", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    @Operation(summary = "辨識及翻譯短音訊", description = "限 16 kHz、單聲道、16-bit PCM WAV，最長 10 秒；依目前可用語言組合處理。")
    @ApiResponse(responseCode = "400", description = "SYS_002 請求格式、識別碼或音訊不合法")
    @ApiResponse(responseCode = "404", description = "SESSION_001 會話不存在或已結束")
    @ApiResponse(responseCode = "409", description = "SPEECH_002 翻譯忙碌，請稍後再試")
    @ApiResponse(responseCode = "413", description = "超過上傳容量限制")
    @ApiResponse(responseCode = "415", description = "請使用 multipart/form-data")
    @ApiResponse(responseCode = "422", description = "LANG_001 語言尚未配置")
    @ApiResponse(responseCode = "503", description = "SPEECH_001 本機語音處理失敗")
    public ResponseDto<TranslationDto> translate(@PathVariable final UUID id,
                                                 @RequestPart("audio") final MultipartFile audio) {
        return translateAudioService.request(id, audio);
    }

    @DeleteMapping("/{id}")
    @Operation(summary = "結束示範會話")
    @ApiResponse(responseCode = "400", description = "SYS_002 請求格式、識別碼或音訊不合法")
    @ApiResponse(responseCode = "404", description = "SESSION_001 會話不存在或已結束")
    public ResponseDto<Void> close(@PathVariable final UUID id) {
        return closeSessionService.request(id);
    }
}
