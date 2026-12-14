package local.voice.controller.translation;

import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.responses.ApiResponse;
import io.swagger.v3.oas.annotations.media.Content;
import io.swagger.v3.oas.annotations.security.SecurityRequirement;
import io.swagger.v3.oas.annotations.tags.Tag;
import local.voice.base.dto.ResponseDto;
import local.voice.service.translation.GetGeminiDirectionsService;
import local.voice.controller.translation.dto.GeminiDirectionDto;
import java.util.List;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;

import org.springframework.web.bind.annotation.RestController;

@RequiredArgsConstructor
@SecurityRequirement(name = "localToken")
@Tag(name = "Languages", description = "即時通話支援的方向")
@RequestMapping("/api/v1/languages")
@ApiResponse(responseCode = "403", description = "本機憑證、來源或主機驗證失敗", content = @Content)
@ApiResponse(responseCode = "200", description = "成功", useReturnTypeSchema = true)
@RestController
public class LanguageController {
    private final GetGeminiDirectionsService getGeminiDirectionsService;

    @GetMapping("/gemini-directions")
    @Operation(summary = "查詢 Gemini 測試方向", description = "僅列原型配置，不代表模型權限、語音品質或服務可用性。")
    public ResponseDto<List<GeminiDirectionDto>> geminiDirections() {
        return getGeminiDirectionsService.request(null);
    }
}
