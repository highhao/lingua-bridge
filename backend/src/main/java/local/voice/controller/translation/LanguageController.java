package local.voice.controller.translation;

import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.responses.ApiResponse;
import io.swagger.v3.oas.annotations.media.Content;
import io.swagger.v3.oas.annotations.security.SecurityRequirement;
import io.swagger.v3.oas.annotations.tags.Tag;
import local.voice.base.dto.ResponseDto;
import local.voice.controller.translation.dto.LanguageCatalogDto;
import local.voice.service.translation.GetLanguagesService;
import local.voice.service.translation.GetGeminiDirectionsService;
import local.voice.controller.translation.dto.GeminiDirectionDto;
import java.util.List;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;

import org.springframework.web.bind.annotation.RestController;

@RequiredArgsConstructor
@SecurityRequirement(name = "localToken")
@Tag(name = "Languages", description = "語言及本機已設定的模型能力")
@RequestMapping("/api/v1/languages")
@ApiResponse(responseCode = "403", description = "本機憑證、來源或主機驗證失敗", content = @Content)
@ApiResponse(responseCode = "200", description = "成功", useReturnTypeSchema = true)
@RestController
public class LanguageController {
    private final GetLanguagesService getLanguagesService;
    private final GetGeminiDirectionsService getGeminiDirectionsService;

    @GetMapping
    @Operation(summary = "查詢語言與已設定能力", description = "資源存在不代表模型品質或推論成功。")
    public ResponseDto<LanguageCatalogDto> list() {
        return getLanguagesService.request(null);
    }

    @GetMapping("/gemini-directions")
    @Operation(summary = "查詢 Gemini 測試方向", description = "僅列原型配置，不代表模型權限、語音品質或服務可用性。")
    public ResponseDto<List<GeminiDirectionDto>> geminiDirections() {
        return getGeminiDirectionsService.request(null);
    }
}
